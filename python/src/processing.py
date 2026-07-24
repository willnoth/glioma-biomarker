"""Data processing and normalization utilities for expression counts."""

import numpy as np
import pandas as pd


class ExpressionProcessor:
  """Handles count matrix normalization and high-variance gene selection."""

  def normalize_counts(self, df_counts: pd.DataFrame) -> pd.DataFrame:
    """Normalizes raw expression count data using log2(CPM + 1)."""
    counts_per_million = (df_counts.T / df_counts.sum(axis=1)).T * 1e6
    return np.log2(counts_per_million + 1)

  def filter_top_variable_genes(
      self, df_counts: pd.DataFrame, top_n: int = 100
  ) -> pd.DataFrame:
    """Filters dataset to retain top N high-variance genes across samples."""
    gene_variances = df_counts.var(axis=0)
    top_genes = gene_variances.nlargest(top_n).index
    return df_counts[top_genes]
