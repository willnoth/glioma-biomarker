"""Export.py

Exports structured pipeline outputs to the shared volume directory.
"""

import json
from pathlib import Path
import typing
import pandas as pd


class PipelineExporter:

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_summary(
        self,
        df_pca: pd.DataFrame,
        variance_dict: typing.Dict[str, float],
        df_biomarkers: pd.DataFrame,
        filename: str = "glioma_analysis.json",
    ) -> Path:
        """Assembles pipeline metrics into a JSON file for the Laravel frontend."""
        pca_list = []
        for sample_id, row in df_pca.iterrows():
            pca_list.append(
                {
                    "sample_id": sample_id,
                    "subtype": row["subtype"],
                    "pc1": round(float(row["pc1"]), 4),
                    "pc2": round(float(row["pc2"]), 4),
                    "pc3": round(float(row["pc3"]), 4),
                }
            )

        payload = {
            "status": "success",
            "metadata": {
                "pipeline_name": "TCGA Glioma Biomarker Engine",
                "total_samples": len(df_pca),
                "lgg_count": int((df_pca["subtype"] == "LGG").sum()),
                "gbm_count": int((df_pca["subtype"] == "GBM").sum()),
                "explained_variance": variance_dict,
            },
            "top_biomarkers": df_biomarkers.to_dict(orient="records"),
            "pca_results": pca_list,
        }

        target_file = self.output_dir / filename
        with open(target_file, "w") as f:
            json.dump(payload, f, indent=2)

        return target_file
