import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.ex03_sv1_visitor import SV1_TARGET_NODES
from src.ex04_sv1_report import build_report


def collect_py_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()

    for p in paths:
        if not p.exists():
            raise FileNotFoundError(f"Không tìm thấy đường dẫn: {p}")
        if p.is_file() and p.suffix == ".py":
            resolved = p.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*.py")):
                resolved = child.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    files.append(child)

    return files


def build_batch_report(paths: list[Path]) -> dict:
    py_files = collect_py_files(paths)
    per_file_reports = [build_report(f) for f in py_files]

    grand_summary = {node_type: 0 for node_type in SV1_TARGET_NODES}
    grand_call_summary = {
        "total_calls": 0,
        "star_args_calls": 0,
        "star_kwargs_calls": 0,
    }

    for rep in per_file_reports:
        for node_type in SV1_TARGET_NODES:
            grand_summary[node_type] += rep.get("summary", {}).get(node_type, 0)

        call_sum = rep.get("call_summary", {})
        grand_call_summary["total_calls"] += call_sum.get("total_calls", 0)
        grand_call_summary["star_args_calls"] += call_sum.get("star_args_calls", 0)
        grand_call_summary["star_kwargs_calls"] += call_sum.get("star_kwargs_calls", 0)

    return {
        "file_count": len(per_file_reports),
        "total_evidences": sum(rep["total_evidences"] for rep in per_file_reports),
        "grand_summary": grand_summary,
        "grand_call_summary": grand_call_summary,
        "files": per_file_reports,
    }


def main() -> None:
    raw_args = [Path(p) for p in sys.argv[1:]]
    targets = raw_args if raw_args else [Path("samplefiles"), Path("src")]

    batch = build_batch_report(targets)

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    out_path = log_dir / "sv1_batch_report.json"
    out_path.write_text(
        json.dumps(batch, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"=== SV1 BATCH REPORT ({batch['file_count']} files) ===")
    print("Grand summary:", batch["grand_summary"])
    print("Grand call summary:", batch["grand_call_summary"])
    print("Total evidences:", batch["total_evidences"])
    for rep in batch["files"]:
        call_sum = rep.get("call_summary", {})
        print(
            f"- {rep['source_file']}: total={rep['total_evidences']} | "
            f"{rep['summary']} | calls={call_sum.get('total_calls', 0)} "
            f"(*args={call_sum.get('star_args_calls', 0)}, "
            f"**kwargs={call_sum.get('star_kwargs_calls', 0)})"
        )
    print("Saved batch JSON to:", out_path)


if __name__ == "__main__":
    main()