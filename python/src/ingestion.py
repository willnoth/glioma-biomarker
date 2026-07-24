"""Data ingestion module for synthetic and raw RNA-Seq data."""

from typing import Tuple
import numpy as np
import pandas as pd


def load_raw_data(
    n_lgg: int = 150, n_gbm: int = 100, seed: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame]:
  """Generates synthetic RNA-Seq count matrix and clinical metadata."""
  np.random.seed(seed)
  sample_ids = [f"LGG_{i:03d}" for i in range(n_lgg)] + [
      f"GBM_{i:03d}" for i in range(n_gbm)
  ]
  subtypes = ["LGG"] * n_lgg + ["GBM"] * n_gbm

  os_months = np.concatenate([
      np.random.weibull(a=1.5, size=n_lgg) * 45 + 12,
      np.random.weibull(a=1.2, size=n_gbm) * 14 + 3,
  ])
  os_status = np.random.binomial(n=1, p=0.75, size=n_lgg + n_gbm)

  df_meta = pd.DataFrame(
      {"subtype": subtypes, "OS_MONTHS": os_months, "OS_STATUS": os_status},
      index=sample_ids,
  )

  genes = [f"GENE_{i:03d}" for i in range(98)] + ["EGFR", "IDH1"]
  data = np.random.negative_binomial(n=10, p=0.3, size=(len(sample_ids), 100))
  df_counts = pd.DataFrame(data, index=sample_ids, columns=genes)

  return df_counts, df_meta
