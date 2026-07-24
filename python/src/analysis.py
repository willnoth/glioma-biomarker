"""Dimensionality reduction and feature analysis module."""

from typing import Any, Dict
import pandas as pd
from sklearn.decomposition import PCA


class GliomaAnalyzer:
  """Executes Principal Component Analysis on RNA-Seq expression matrices."""

  def run_pca_analysis(
      self, df_filtered: pd.DataFrame, df_meta: pd.DataFrame
  ) -> Dict[str, Any]:
    """Fits 2D PCA and formats coordinates and variance for JSON output."""
    pca = PCA(n_components=2)
    components = pca.fit_transform(df_filtered)

    explained_var = [
        round(float(v), 4) for v in pca.explained_variance_ratio_
    ]

    coordinates = []
    for idx, (x, y) in enumerate(components):
      sample_id = df_filtered.index[idx]
      subtype = df_meta.loc[sample_id, "subtype"]
      coordinates.append({
          "sample_id": str(sample_id),
          "pc1": round(float(x), 4),
          "pc2": round(float(y), 4),
          "subtype": str(subtype),
      })

    return {
        "explained_variance": explained_var,
        "coordinates": coordinates,
    }
