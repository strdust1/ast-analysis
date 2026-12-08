import argparse
import csv
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.ex05_sv1_batch_compare import build_batch_report


def load_or_build_batch(report_path: Path) -> dict:
    if report_path.exists():
        return json.loads(report_path.read_text(encoding="utf-8"))
    return build_batch_report([Path("samplefiles"), Path("src")])


def export_csv(batch: dict, csv_path: Path) -> None:
    rows: list[list[object]] = []
    for rep in batch.get("files", []):
        summary = rep.get("summary", {})
        call_sum = rep.get("call_summary", {})
        rows.append(
            [
                rep.get("source_file", ""),
                rep.get("total_evidences", 0),
                summary.get("If", 0),
                summary.get("Compare", 0),
                summary.get("Call", 0),
                summary.get("Raise", 0),
                call_sum.get("total_calls", 0),
                call_sum.get("star_args_calls", 0),
                call_sum.get("star_kwargs_calls", 0),
            ]
        )

    csv_path.parent.mkdir(exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "source_file",
                "total_evidences",
                "If",
                "Compare",
                "Call",
                "Raise",
                "total_calls",
                "star_args_calls",
                "star_kwargs_calls",
            ]
        )
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Truy vấn và tổng hợp dữ liệu SV1")
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("logs/sv1_batch_report.json"),
        help="Đường dẫn file batch report JSON",
    )
    parser.add_argument(
        "--node-type",
        type=str,
        default="",
        help="Lọc evidence theo node_type (ví dụ: Raise, If, Compare, Call, VarArgDef, StarArgsCall)",
    )
    parser.add_argument(
        "--variadic-only",
        action="store_true",
        help="Chỉ liệt kê các lời gọi hàm có *args hoặc **kwargs",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("logs/sv1_summary.csv"),
        help="File CSV xuất bảng tổng hợp theo file",
    )
    args = parser.parse_args()

    batch = load_or_build_batch(args.report)
    export_csv(batch, args.csv)
    print(f"Đã xuất bảng tóm tắt CSV: {args.csv}")

    if args.node_type:
        target_type = args.node_type.strip()
        matches = []
        for rep in batch.get("files", []):
            src = rep.get("source_file", "")
            for ev in rep.get("evidences", []):
                if ev.get("node_type") == target_type:
                    matches.append((src, ev))
        print(f"\n=== EVIDENCE LỌC THEO node_type='{target_type}' ({len(matches)} mục) ===")
        for src, ev in matches:
            print(f"- {src} [line {ev.get('lineno')}]: {ev.get('evidence')}")

    if args.variadic_only:
        var_calls = []
        for rep in batch.get("files", []):
            src = rep.get("source_file", "")
            for c in rep.get("call_inventory", []):
                if c.get("has_star_args") or c.get("has_star_kwargs"):
                    var_calls.append((src, c))
        print(f"\n=== CALL CÓ *args / **kwargs ({len(var_calls)} lời gọi) ===")
        for src, c in var_calls:
            print(
                f"- {src} [line {c.get('lineno')}]: {c.get('func_name')} "
                f"(*args={c.get('has_star_args')}, **kwargs={c.get('has_star_kwargs')})"
            )


if __name__ == "__main__":
    main()