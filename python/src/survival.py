"""Kaplan-Meier survival analysis module for clinical outcome modeling."""

from typing import Any, Dict, List
from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test
import numpy as np
import pandas as pd


def compute_kaplan_meier_by_subtype(
    df_meta: pd.DataFrame,
    duration_col: str = "OS_MONTHS",
    event_col: str = "OS_STATUS",
    group_col: str = "subtype",
) -> Dict[str, Any]:
  """Fits Kaplan-Meier survival curves for LGG vs.

  GBM subtypes and calculates log-rank test.
  """
  kmf = KaplanMeierFitter()
  groups = df_meta[group_col].unique()
  curves_data: Dict[str, List[Dict[str, float]]] = {}

  for group in groups:
    mask = df_meta[group_col] == group
    durations = df_meta.loc[mask, duration_col]
    events = df_meta.loc[mask, event_col]

    kmf.fit(durations, event_observed=events, label=group)

    timeline = kmf.survival_function_.index.values
    survival_prob = kmf.survival_function_[group].values

    ci_lower = kmf.confidence_interval_[f"{group}_lower_0.95"].values
    ci_upper = kmf.confidence_interval_[f"{group}_upper_0.95"].values

    curves_data[group] = [
        {
            "month": round(float(t), 2),
            "survival_probability": round(float(s), 4),
            "ci_lower": round(float(l), 4),
            "ci_upper": round(float(u), 4),
        }
        for t, s, l, u in zip(timeline, survival_prob, ci_lower, ci_upper)
    ]

  # Calculate log-rank test
  lgg_mask = df_meta[group_col] == "LGG"
  gbm_mask = df_meta[group_col] == "GBM"

  results_logrank = logrank_test(
      df_meta.loc[lgg_mask, duration_col],
      df_meta.loc[gbm_mask, duration_col],
      event_observed_A=df_meta.loc[lgg_mask, event_col],
      event_observed_B=df_meta.loc[gbm_mask, event_col],
  )

  median_survival = {}
  for group in groups:
    mask = df_meta[group_col] == group
    kmf.fit(
        df_meta.loc[mask, duration_col],
        event_observed=df_meta.loc[mask, event_col],
    )
    median_val = kmf.median_survival_time_
    median_survival[group] = (
        round(float(median_val), 2) if not np.isnan(median_val) else None
    )

  return {
      "logrank_test": {
          "test_statistic": round(
              float(results_logrank.test_statistic), 4
          ),
          "p_value": float(results_logrank.p_value),
          "is_significant": bool(results_logrank.p_value < 0.05),
      },
      "median_survival_months": median_survival,
      "survival_curves": curves_data,
  }


def compute_kaplan_meier_by_gene_expression(
    df_counts: pd.DataFrame,
    df_meta: pd.DataFrame,
    gene_symbol: str,
    duration_col: str = "OS_MONTHS",
    event_col: str = "OS_STATUS",
) -> Dict[str, Any]:
  """Stratifies samples into High vs.

  Low gene expression and calculates survival curves.
  """
  if gene_symbol not in df_counts.columns:
    raise ValueError(f"Gene '{gene_symbol}' not found in expression matrix.")

  gene_vals = df_counts[gene_symbol]
  median_expr = gene_vals.median()

  high_mask = gene_vals >= median_expr
  low_mask = gene_vals < median_expr

  durations_high = df_meta.loc[high_mask, duration_col]
  events_high = df_meta.loc[high_mask, event_col]

  durations_low = df_meta.loc[low_mask, duration_col]
  events_low = df_meta.loc[low_mask, event_col]

  kmf = KaplanMeierFitter()

  kmf.fit(durations_high, event_observed=events_high, label="High Expression")
  high_curve = [
      {
          "month": round(float(t), 2),
          "survival_probability": round(float(s), 4),
      }
      for t, s in zip(
          kmf.survival_function_.index.values,
          kmf.survival_function_["High Expression"].values,
      )
  ]

  kmf.fit(durations_low, event_observed=events_low, label="Low Expression")
  low_curve = [
      {
          "month": round(float(t), 2),
          "survival_probability": round(float(s), 4),
      }
      for t, s in zip(
          kmf.survival_function_.index.values,
          kmf.survival_function_["Low Expression"].values,
      )
  ]

  lr_test = logrank_test(
      durations_high,
      durations_low,
      event_observed_A=events_high,
      event_observed_B=events_low,
  )

  return {
      "target_gene": gene_symbol,
      "expression_median_threshold": round(float(median_expr), 4),
      "logrank_p_value": float(lr_test.p_value),
      "is_significant": bool(lr_test.p_value < 0.05),
      "curves": {"high_expression": high_curve, "low_expression": low_curve},
  }
