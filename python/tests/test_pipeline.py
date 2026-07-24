"""Unit and integration tests for the Glioma RNA-Seq Pipeline."""

from pathlib import Path
import pytest
from src.ingestion import load_raw_data
from src.processing import ExpressionProcessor
from src.analysis import GliomaAnalyzer
from src.ml_classifier import train_and_evaluate_classifier
from src.survival import (
    compute_kaplan_meier_by_subtype,
    compute_kaplan_meier_by_gene_expression,
)
from src.export import PipelineExporter


@pytest.fixture
def sample_data():
    """Generates mock expression and clinical metadata DataFrames for testing."""
    df_counts, df_meta = load_raw_data(n_lgg=20, n_gbm=20, seed=42)
    return df_counts, df_meta


def test_ingestion(sample_data):
    df_counts, df_meta = sample_data
    assert len(df_counts) == 40
    assert len(df_meta) == 40
    assert "subtype" in df_meta.columns
    assert "EGFR" in df_counts.columns


def test_expression_processor(sample_data):
    df_counts, _ = sample_data
    processor = ExpressionProcessor()

    df_norm = processor.normalize_counts(df_counts)
    assert df_norm.shape == df_counts.shape
    assert not df_norm.isnull().values.any()

    df_filtered = processor.filter_top_variable_genes(df_norm, top_n=10)
    assert df_filtered.shape[1] == 10


def test_glioma_analyzer(sample_data):
    df_counts, df_meta = sample_data
    processor = ExpressionProcessor()
    df_norm = processor.normalize_counts(df_counts)

    analyzer = GliomaAnalyzer()
    pca_results = analyzer.run_pca_analysis(df_norm, df_meta)

    assert "explained_variance" in pca_results
    assert "coordinates" in pca_results
    assert len(pca_results["coordinates"]) == 40


def test_ml_classifier(sample_data, tmp_path):
    df_counts, df_meta = sample_data
    model_path = tmp_path / "test_model.joblib"

    results = train_and_evaluate_classifier(
        df_counts, df_meta, model_export_path=model_path
    )

    assert "accuracy" in results
    assert "roc_auc" in results
    assert model_path.exists()


def test_survival_analysis(sample_data):
    df_counts, df_meta = sample_data

    subtype_survival = compute_kaplan_meier_by_subtype(df_meta)
    assert "logrank_test" in subtype_survival
    assert "median_survival_months" in subtype_survival

    gene_survival = compute_kaplan_meier_by_gene_expression(
        df_counts, df_meta, gene_symbol="EGFR"
    )
    assert gene_survival["target_gene"] == "EGFR"
    assert "curves" in gene_survival


def test_pipeline_exporter(tmp_path):
    exporter = PipelineExporter()
    test_payload = {"status": "success", "value": 42}
    output_file = tmp_path / "test_out.json"

    exporter.export_to_json(test_payload, output_file)
    assert output_file.exists()
