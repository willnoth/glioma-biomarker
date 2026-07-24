"""Pipeline results export module."""

import json
from pathlib import Path
from typing import Any, Dict, Union


class PipelineExporter:
  """Handles serialization of analysis payloads to JSON artifacts."""

  def export_to_json(
      self, payload: Dict[str, Any], output_path: Union[str, Path]
  ) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
      json.dump(payload, f, indent=2)

    print(f"[Export] Successfully saved JSON artifact to: {path}")
