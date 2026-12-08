import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def verify_artifacts(
    batch_json_path: Path,
    summary_csv_path: Path,
    report_md_path: Path,
) -> list[str]:
    errors: list[str] = []

    for p in (batch_json_path, summary_csv_path, report_md_path):
        if not p.exists():
            errors.append(f"Thiếu file artifact: {p}")

    if errors:
        return errors

    batch = json.loads(batch_json_path.read_text(encoding="utf-8"))
    json_file_count = int(batch.get("file_count", len(batch.get("files", []))))
    json_total_evidences = int(batch.get("total_evidences", 0))
    json_total_calls = int(batch.get("grand_call_summary", {}).get("total_calls", 0))

    # Kiểm tra tổng từng file trong JSON có khớp total_evidences không
    sum_per_file = sum(int(f.get("total_evidences", 0)) for f in batch.get("files", []))
    if sum_per_file != json_total_evidences:
        errors.append(
            f"Lệch tổng evidence trong JSON: tổng từng file={sum_per_file} != total_evidences={json_total_evidences}"
        )

    # Đối chiếu với CSV
    with summary_csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != json_file_count:
        errors.append(
            f"Lệch số file giữa JSON ({json_file_count}) và CSV ({len(rows)})"
        )

    csv_total_evidences = sum(int(r.get("total_evidences", 0)) for r in rows)
    csv_total_calls = sum(int(r.get("total_calls", 0)) for r in rows)

    if csv_total_evidences != json_total_evidences:
        errors.append(
            f"Lệch tổng evidence giữa JSON ({json_total_evidences}) và CSV ({csv_total_evidences})"
        )
    if csv_total_calls != json_total_calls:
        errors.append(
            f"Lệch tổng lời gọi giữa JSON ({json_total_calls}) và CSV ({csv_total_calls})"
        )

    # Đối chiếu số liệu tổng quan trong Markdown
    md_text = report_md_path.read_text(encoding="utf-8")
    m_files = re.search(r"Số file phân tích:\*\*\s*(\d+)", md_text)
    m_ev = re.search(r"Tổng số evidence:\*\*\s*(\d+)", md_text)
    m_calls = re.search(r"Tổng lời gọi hàm \(`Call inventory`\):\*\*\s*(\d+)", md_text)

    if not (m_files and m_ev and m_calls):
        errors.append("Không đọc được đủ các dòng tổng quan trong file Markdown.")
    else:
        md_files = int(m_files.group(1))
        md_ev = int(m_ev.group(1))
        md_calls = int(m_calls.group(1))
        if md_files != json_file_count:
            errors.append(f"Lệch số file giữa JSON ({json_file_count}) và MD ({md_files})")
        if md_ev != json_total_evidences:
            errors.append(f"Lệch tổng evidence giữa JSON ({json_total_evidences}) và MD ({md_ev})")
        if md_calls != json_total_calls:
            errors.append(f"Lệch tổng lời gọi giữa JSON ({json_total_calls}) và MD ({md_calls})")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm tra tính nhất quán giữa JSON, CSV và Markdown SV1")
    parser.add_argument("--json", type=Path, default=Path("logs/sv1_batch_report.json"))
    parser.add_argument("--csv", type=Path, default=Path("logs/sv1_summary.csv"))
    parser.add_argument("--md", type=Path, default=Path("logs/sv1_report.md"))
    args = parser.parse_args()

    errors = verify_artifacts(args.json, args.csv, args.md)
    if not errors:
        print("PASS: Dữ liệu giữa JSON, CSV và Markdown khớp nhau hoàn toàn.")
    else:
        print("FAIL: Phát hiện điểm chưa khớp:")
        for err in errors:
            print(f"- {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()