import numpy as np
import pandas as pd
from scipy import stats


def run_differential_expression(
    df_norm: pd.DataFrame,
    df_meta: pd.DataFrame,
    lgg_label: str = "LGG",
    gbm_label: str = "GBM",
    fdr_threshold: float = 0.05,
    lfc_threshold: float = 1.0,
) -> pd.DataFrame:
    """Computes Welch's t-test, log2 fold-change, and Benjamini-Hochberg FDR

    across all genes between LGG and GBM cohorts.
    """
    lgg_samples = df_meta[df_meta["subtype"] == lgg_label].index
    gbm_samples = df_meta[df_meta["subtype"] == gbm_label].index

    lgg_counts = df_norm.loc[lgg_samples]
    gbm_counts = df_norm.loc[gbm_samples]

    # Calculate group means (counts are already log2 transformed)
    mean_lgg = lgg_counts.mean(axis=0)
    mean_gbm = gbm_counts.mean(axis=0)
    log2_fc = mean_gbm - mean_lgg

    # Perform Welch's t-test across all genes
    t_stats, p_vals = stats.ttest_ind(
        gbm_counts, lgg_counts, axis=0, equal_var=False
    )

    # Handle potential NaNs from zero-variance genes
    p_vals = np.nan_to_num(p_vals, nan=1.0)

    # Benjamini-Hochberg FDR correction
    n_genes = len(p_vals)
    sorted_indices = np.argsort(p_vals)
    sorted_p_vals = p_vals[sorted_indices]

    adjusted_p_vals = np.zeros(n_genes)
    cum_min = 1.0
    for i in range(n_genes - 1, -1, -1):
        q_val = (sorted_p_vals[i] * n_genes) / (i + 1)
        cum_min = min(cum_min, q_val)
        adjusted_p_vals[i] = cum_min

    # Re-order FDR adjusted values back to original gene index
    fdr_vals = np.zeros(n_genes)
    fdr_vals[sorted_indices] = adjusted_p_vals
    fdr_vals = np.clip(fdr_vals, 0, 1.0)

    # Build results dataframe
    df_dea = pd.DataFrame(
        {
            "gene": df_norm.columns,
            "mean_lgg": mean_lgg.values.round(4),
            "mean_gbm": mean_gbm.values.round(4),
            "log2_fold_change": log2_fc.values.round(4),
            "p_value": p_vals,
            "p_adjusted": fdr_vals,
        }
    )

    # Transform p_adj to -log10 for volcano plot coordinates
    # Avoid log10(0) by clipping minimum p-value
    p_adj_clipped = np.clip(df_dea["p_adjusted"], 1e-300, 1.0)
    df_dea["neg_log10_padj"] = (-np.log10(p_adj_clipped)).round(4)

    # Tag significance status for quick downstream filtering
    df_dea["is_upregulated_gbm"] = (df_dea["log2_fold_change"] >= lfc_threshold) & (
        df_dea["p_adjusted"] <= fdr_threshold
    )
    df_dea["is_downregulated_gbm"] = (
        df_dea["log2_fold_change"] <= -lfc_threshold
    ) & (df_dea["p_adjusted"] <= fdr_threshold)

    return df_dea
