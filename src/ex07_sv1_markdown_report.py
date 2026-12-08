import argparse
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


def render_markdown(batch: dict) -> str:
    grand = batch.get("grand_summary", {})
    call_grand = batch.get("grand_call_summary", {})
    files = batch.get("files", [])

    lines: list[str] = [
        "# Báo cáo tổng hợp phân tích AST tĩnh (SV1)",
        "",
        "## 1. Tổng quan toàn bộ batch",
        f"- **Số file phân tích:** {batch.get('file_count', len(files))}",
        f"- **Tổng số evidence:** {batch.get('total_evidences', 0)}",
        f"- **Phân bổ node chính:** `If={grand.get('If', 0)}`, `Compare={grand.get('Compare', 0)}`, `Call={grand.get('Call', 0)}`, `Raise={grand.get('Raise', 0)}`",
        f"- **Tổng lời gọi hàm (`Call inventory`):** {call_grand.get('total_calls', 0)} (có `*args`: {call_grand.get('star_args_calls', 0)}, có `**kwargs`: {call_grand.get('star_kwargs_calls', 0)})",
        "",
        "## 2. Bảng thống kê theo từng file",
        "| File | Total Evidences | If | Compare | Call | Raise | *args Calls | **kwargs Calls |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for rep in files:
        s = rep.get("summary", {})
        cs = rep.get("call_summary", {})
        lines.append(
            f"| `{rep.get('source_file', '')}` | {rep.get('total_evidences', 0)} | "
            f"{s.get('If', 0)} | {s.get('Compare', 0)} | {s.get('Call', 0)} | {s.get('Raise', 0)} | "
            f"{cs.get('star_args_calls', 0)} | {cs.get('star_kwargs_calls', 0)} |"
        )

    raises: list[str] = []
    variadics: list[str] = []
    for rep in files:
        src = rep.get("source_file", "")
        for ev in rep.get("evidences", []):
            if ev.get("node_type") == "Raise":
                raises.append(f"- `{src}` (dòng {ev.get('lineno')}): {ev.get('evidence')}")
        for c in rep.get("call_inventory", []):
            if c.get("has_star_args") or c.get("has_star_kwargs"):
                variadics.append(
                    f"- `{src}` (dòng {c.get('lineno')}): `{c.get('func_name')}` "
                    f"(*args={c.get('has_star_args')}, **kwargs={c.get('has_star_kwargs')})"
                )

    lines.extend(["", "## 3. Các điểm `Raise` ghi nhận được"])
    lines.extend(raises if raises else ["- Không có câu lệnh `raise` nào."])

    lines.extend(["", "## 4. Các lời gọi hàm có `*args` / `**kwargs`"])
    lines.extend(variadics if variadics else ["- Không có lời gọi nào dùng `*args` hoặc `**kwargs`."])

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinh báo cáo Markdown tổng hợp SV1")
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("logs/sv1_batch_report.json"),
        help="File JSON đầu vào từ Bài 5",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("logs/sv1_report.md"),
        help="File Markdown đầu ra",
    )
    args = parser.parse_args()

    batch = load_or_build_batch(args.report)
    md_text = render_markdown(batch)

    args.out.parent.mkdir(exist_ok=True)
    args.out.write_text(md_text, encoding="utf-8")
    print(f"Đã xuất báo cáo Markdown: {args.out}")


if __name__ == "__main__":
    main()