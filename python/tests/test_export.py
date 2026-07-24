import json
from pathlib import Path
import pytest


def export_json_payload(data: dict, output_path: Path) -> Path:
    """Helper function ensuring the target directory exists before saving JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return output_path


def test_export_path_resolution_and_dir_creation(tmp_path: Path):
    """Test that path resolution creates nested directories if missing

    and writes valid JSON content.
    """
    # Define a deeply nested target path in a temporary pytest directory
    nested_dir = tmp_path / "app" / "shared" / "output"
    target_file = nested_dir / "glioma_analysis.json"

    # Verify directory doesn't exist yet
    assert not nested_dir.exists()

    # Sample payload
    sample_payload = {
        "status": "success",
        "genes_analyzed": 50,
        "results": [{"gene": "EGFR", "log2_fold_change": 2.5}],
    }

    # Execute export function
    result_path = export_json_payload(sample_payload, target_file)

    # Assertions
    assert result_path.exists()
    assert result_path.is_file()

    # Verify written JSON structure matches input
    with open(result_path, "r", encoding="utf-8") as f:
        loaded_data = json.load(f)

    assert loaded_data["status"] == "success"
    assert loaded_data["genes_analyzed"] == 50
    assert len(loaded_data["results"]) == 1
    assert loaded_data["results"][0]["gene"] == "EGFR"
