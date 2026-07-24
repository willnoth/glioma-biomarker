"""Machine Learning Biomarker Classifier module."""

from pathlib import Path
from typing import Any, Dict, Union
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split


def train_and_evaluate_classifier(
    df_counts: pd.DataFrame,
    df_meta: pd.DataFrame,
    model_export_path: Union[str, Path] = "/app/shared/output/glioma_model.joblib",
) -> Dict[str, Any]:
  """Trains Random Forest classifier and outputs metrics + serialized model."""
  model_path = Path(model_export_path)
  model_path.parent.mkdir(parents=True, exist_ok=True)

  common_samples = df_counts.index.intersection(df_meta.index)
  X = df_counts.loc[common_samples]
  y = df_meta.loc[common_samples, "subtype"]

  X_train, X_test, y_train, y_test = train_test_split(
      X, y, test_size=0.3, random_state=42, stratify=y
  )

  model = RandomForestClassifier(n_estimators=100, random_state=42)
  model.fit(X_train, y_train)

  y_pred = model.predict(X_test)
  y_proba = model.predict_proba(X_test)

  accuracy = float(accuracy_score(y_test, y_pred))
  classes = list(model.classes_)

  if len(classes) == 2:
    auc = float(roc_auc_score(y_test == classes[1], y_proba[:, 1]))
  else:
    auc = float(roc_auc_score(y_test, y_proba, multi_class="ovr"))

  cm = confusion_matrix(y_test, y_pred, labels=classes)

  importances = model.feature_importances_
  indices = np.argsort(importances)[::-1][:15]

  top_features = [
      {
          "gene": str(X.columns[idx]),
          "importance": round(float(importances[idx]), 4),
      }
      for idx in indices
  ]

  joblib.dump(model, model_path)

  return {
      "accuracy": round(accuracy, 4),
      "roc_auc": round(auc, 4),
      "confusion_matrix": {
          "labels": classes,
          "matrix": cm.tolist(),
      },
      "top_features": top_features,
      "model_saved_path": str(model_path),
  }
