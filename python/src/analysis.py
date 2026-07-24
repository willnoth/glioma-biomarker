"""Analysis.py

Performs PCA for spatial visualization and trains classification models
to extract biomarker feature importances.
"""

import typing
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler


class GliomaAnalyzer:

    def __init__(self, n_components: int = 3):
        self.n_components = n_components
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=n_components)
        self.clf = RandomForestClassifier(n_estimators=100, random_state=42)

    def run_pca(
        self, df_expression: pd.DataFrame, df_meta: pd.DataFrame
    ) -> pd.DataFrame:
        """Scales gene features and projects samples onto 3 principal

        components.
        """
        scaled_data = self.scaler.fit_transform(df_expression)
        pca_coords = self.pca.fit_transform(scaled_data)

        df_pca = pd.DataFrame(
            pca_coords,
            columns=[f"pc{i+1}" for i in range(self.n_components)],
            index=df_expression.index,
        )
        df_pca["subtype"] = df_meta.loc[df_pca.index, "subtype"]
        return df_pca

    def get_explained_variance(self) -> typing.Dict[str, float]:
        """Returns the variance ratio captured by each principal component."""
        return {
            f"pc{i+1}": float(round(var, 4))
            for i, var in enumerate(self.pca.explained_variance_ratio_)
        }

    def train_biomarker_classifier(
        self, df_expression: pd.DataFrame, labels: pd.Series
    ) -> pd.DataFrame:
        """Trains a Random Forest classifier and returns top biomarker feature

        weights.
        """
        self.clf.fit(df_expression, labels)
        importances = pd.Series(
            self.clf.feature_importances_, index=df_expression.columns
        )
        top_biomarkers = importances.nlargest(10).reset_index()
        top_biomarkers.columns = ["gene", "importance_weight"]
        top_biomarkers["importance_weight"] = top_biomarkers[
            "importance_weight"
        ].round(4)
        return top_biomarkers
