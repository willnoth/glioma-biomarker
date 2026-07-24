"""Processing.py

Transforms raw expression count matrices, applies logarithmic normalization,
and filters low-variance features.
"""

import numpy as np
import pandas as pd


class ExpressionProcessor:

    def __init__(self, log_base: int = 2):
        self.log_base = log_base

    def normalize_counts(self, df_counts: pd.DataFrame) -> pd.DataFrame:
        """Applies log2(TPM + 1) transformation to stabilize variance across

        expression ranges.
        """
        if self.log_base == 2:
            return np.log2(df_counts + 1)
        return np.log1p(df_counts)

    def filter_top_variable_genes(
        self, df_normalized: pd.DataFrame, top_n: int = 100
    ) -> pd.DataFrame:
        """Selects the top N most variable genes across samples to improve

        downstream dimensionality reduction.
        """
        variances = df_normalized.var(axis=0)
        top_genes = variances.nlargest(top_n).index
        return df_normalized[top_genes]
