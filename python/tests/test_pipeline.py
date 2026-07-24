"""test_pipeline.py

Unit and integration tests for the TCGA Glioma Python data pipeline.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import pytest

from src.ingestion import GliomaDataIngestor
from src.processing import ExpressionProcessor
from src.analysis import GliomaAnalyzer
from src.export import PipelineExporter


@pytest.fixture
def sample_dataset():
    """Generates a reproducible, small dataset for rapid test assertions."""
    ingestor = GliomaDataIngestor()
    df_counts, df_meta = ingestor.generate_synthetic_fallback(n_lgg=10, n_gbm=10)
    return df_counts, df_meta


def test_ingestion_dimensions(sample_dataset):
    """Verify generated dataset contains expected sample count and gene columns."""
    df_counts, df_meta = sample_dataset
    
    assert len(df_counts) == 20
    assert len(df_meta) == 20
    assert "EGFR" in df_counts.columns
    assert "IDH1" in df_counts.columns


def test_expression_normalization(sample_dataset):
    """Ensure log2(x + 1) transformation converts counts safely without NaN/Inf."""
    df_counts, _ = sample_dataset
    processor = ExpressionProcessor(log_base=2)
    
    df_norm = processor.normalize_counts(df_counts)
    
    # Mathematical validation
    assert not df_norm.isnull().values.any()
    assert not np.isinf(df_norm.values).any()
    
    # Check log2 scaling math on first cell
    first_val = df_counts.iloc[0, 0]
    expected_log_val = np.log2(first_val + 1)
    assert np.isclose(df_norm.iloc[0, 0], expected_log_val)


def test_feature_filtering(sample_dataset):
    """Verify variance filtering picks the requested number of top variable genes."""
    df_counts, _ = sample_dataset
    processor = ExpressionProcessor()
    df_norm = processor.normalize_counts(df_counts)
    
    target_gene_count = 15
    df_filtered = processor.filter_top_variable_genes(df_norm, top_n=target_gene_count)
    
    assert df_filtered.shape[1] == target_gene_count
    assert df_filtered.shape[0] == len(df_counts)


def test_pca_analysis(sample_dataset):
    """Verify standard scaling and 3-component PCA generation."""
    df_counts, df_meta = sample_dataset
    processor = ExpressionProcessor()
    df_norm = processor.normalize_counts(df_counts)
    df_filtered = processor.filter_top_variable_genes(df_norm, top_n=20)
    
    analyzer = GliomaAnalyzer(n_components=3)
    df_pca = analyzer.run_pca(df_filtered, df_meta)
    variance_dict = analyzer.get_explained_variance()
    
    # Assert coordinates and columns
    assert "pc1" in df_pca.columns
    assert "pc2" in df_pca.columns
    assert "pc3" in df_pca.columns
    assert "subtype" in df_pca.columns
    
    # Assert variance values are normalized ratios between 0 and 1
    assert "pc1" in variance_dict
    assert 0.0 <= variance_dict["pc1"] <= 1.0


def test_export_json_schema(tmp_path, sample_dataset):
    """Verify output JSON file conforms to expected keys for the Laravel contract."""
    df_counts, df_meta = sample_dataset
    processor = ExpressionProcessor()
    df_norm = processor.normalize_counts(df_counts)
    df_filtered = processor.filter_top_variable_genes(df_norm, top_n=20)
    
    analyzer = GliomaAnalyzer(n_components=3)
    df_pca = analyzer.run_pca(df_filtered, df_meta)
    var_dict = analyzer.get_explained_variance()
    df_biomarkers = analyzer.train_biomarker_classifier(df_filtered, df_meta["subtype"])
    
    exporter = PipelineExporter(output_dir=tmp_path)
    output_path = exporter.export_summary(df_pca, var_dict, df_biomarkers)
    
    assert output_path.exists()
    
    # Validate payload JSON structure
    with open(output_path, "r") as f:
        payload = json.load(f)
        
    assert payload["status"] == "success"
    assert "metadata" in payload
    assert "top_biomarkers" in payload
    assert "pca_results" in payload
    assert len(payload["pca_results"]) == len(df_counts)
