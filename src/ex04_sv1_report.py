import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.ex03_sv1_visitor import SV1_TARGET_NODES, analyze_file


def build_report(file_path: Path) -> dict:
    items, call_inventory = analyze_file(file_path)
    summary = {
        node_type: sum(1 for item in items if item.node_type == node_type)
        for node_type in SV1_TARGET_NODES
    }
    call_summary = {
        "total_calls": len(call_inventory),
        "star_args_calls": sum(1 for c in call_inventory if c.has_star_args),
        "star_kwargs_calls": sum(1 for c in call_inventory if c.has_star_kwargs),
    }
    return {
        "source_file": str(file_path),
        "total_evidences": len(items),
        "summary": summary,
        "call_summary": call_summary,
        "evidences": [asdict(item) for item in items],
        "call_inventory": [asdict(c) for c in call_inventory],
    }


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("samplefiles/sample_sv1.py")
    if not target.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {target}")

    report = build_report(target)

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    json_path = log_dir / "sv1_evidence.json"
    json_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"=== SV1 REPORT: {report['source_file']} ===")
    print("Summary:", report["summary"])
    print("Call summary:", report["call_summary"])
    print("Total evidences:", report["total_evidences"])
    print("Saved JSON to:", json_path)


if __name__ == "__main__":
    main()