"""Ingestion.py

Handles downloading and parsing RNA-seq expression data and clinical
annotations for TCGA Glioma datasets.
"""

from pathlib import Path
import typing
import numpy as np
import pandas as pd
import requests


class GliomaDataIngestor:

    def __init__(self, data_dir: typing.Optional[Path] = None):
        self.data_dir = (
            data_dir
            or Path(__file__).resolve().parent.parent / "data" / "raw"
        )
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.base_url = "https://www.cbioportal.org/api"

    def fetch_cbioportal_samples(self, study_id: str) -> pd.DataFrame:
        """Fetch sample metadata for a study (e.g., 'lgg_tcga' or

        'gbm_tcga').
        """
        url = f"{self.base_url}/studies/{study_id}/samples"
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        samples = response.json()
        df = pd.DataFrame(samples)
        df["subtype"] = "LGG" if "lgg" in study_id.lower() else "GBM"
        return df.set_index("sampleId")

    def generate_synthetic_fallback(
        self, n_lgg: int = 120, n_gbm: int = 80
    ) -> typing.Tuple[pd.DataFrame, pd.DataFrame]:
        """Generates realistic RNA-seq count matrices as an immediate fallback

        or for fast local testing without network requests.
        """
        np.random.seed(42)

        sample_ids = [f"TCGA-LGG-{i:03d}" for i in range(1, n_lgg + 1)] + [
            f"TCGA-GBM-{i:03d}" for i in range(1, n_gbm + 1)
        ]
        subtypes = ["LGG"] * n_lgg + ["GBM"] * n_gbm

        # 20 key biomarker genes + 480 background genes
        key_genes = [
            "EGFR",
            "IDH1",
            "TP53",
            "ATRX",
            "PTEN",
            "MGMT",
            "CIC",
            "FUBP1",
            "RB1",
            "PIK3CA",
        ]
        other_genes = [f"GENE_{i:04d}" for i in range(1, 491)]
        gene_list = key_genes + other_genes

        # Generate negative binomial count distribution
        counts = np.random.negative_binomial(
            n=12, p=0.015, size=(len(sample_ids), len(gene_list))
        )

        # Inject biological signal: EGFR amplification in GBM, IDH1 elevation in LGG
        idh1_idx = gene_list.index("IDH1")
        egfr_idx = gene_list.index("EGFR")

        counts[:n_lgg, idh1_idx] = (
            counts[:n_lgg, idh1_idx] * 6
        )  # IDH1 elevation
        counts[n_lgg:, egfr_idx] = (
            counts[n_lgg:, egfr_idx] * 15
        )  # EGFR amplification

        df_counts = pd.DataFrame(counts, index=sample_ids, columns=gene_list)
        df_meta = pd.DataFrame(
            {"subtype": subtypes}, index=sample_ids
        )

        return df_counts, df_meta
