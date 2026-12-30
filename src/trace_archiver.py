import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


def archive_diagnostic_bundle(output_dir: Path, run_label: str, findings: List[str], eth_metrics: Dict[str, float]) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = output_dir / f"diag_{run_label}.json"
    bundle = {
        "run_label": run_label,
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "finding_count": len(findings),
        "findings": findings,
        "eth_metrics": eth_metrics,
    }
    bundle_path.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    return bundle_path
