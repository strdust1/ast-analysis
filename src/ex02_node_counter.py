import ast
import sys
from collections import Counter
from pathlib import Path

TARGET_NODES = (
    ast.For,
    ast.While,
    ast.BoolOp,
    ast.Assign,
    ast.AnnAssign,
    ast.Import,
    ast.Attribute,
)
def count_nodes_in_file(file_path: Path) -> Counter[str]:
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(file_path))
    counts: Counter[str] = Counter({cls.__name__: 0 for cls in TARGET_NODES})

    for node in ast.walk(tree):
        if isinstance(node, TARGET_NODES):
            counts[type(node).__name__] += 1

    return counts


def render_table(results: dict[str, Counter[str]]) -> str:
    node_names = [cls.__name__ for cls in TARGET_NODES]
    file_names = list(results.keys())
    headers = ["Node Type", *file_names, "Total"]

    rows: list[list[str]] = []
    for name in node_names:
        per_file = [results[f][name] for f in file_names]
        rows.append([name, *(str(v) for v in per_file), str(sum(per_file))])

    widths = [
        max(len(headers[i]), *(len(r[i]) for r in rows))
        for i in range(len(headers))
    ]

    def fmt(cells: list[str]) -> str:
        return "| " + " | ".join(cells[i].ljust(widths[i]) for i in range(len(cells))) + " |"

    line = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    out = [line, fmt(headers), line]
    for r in rows:
        out.append(fmt(r))
    out.append(line)
    return "\n".join(out)


def main() -> None:
    args = [Path(p) for p in sys.argv[1:]]
    files = args if len(args) >= 3 else [
        Path("samplefiles/sample_1.py"),
        Path("samplefiles/sample_2.py"),
        Path("samplefiles/sample_3.py"),
    ]

    results: dict[str, Counter[str]] = {}
    for path in files:
        if not path.exists():
            raise FileNotFoundError(f"Không tìm thấy file: {path}")
        results[path.name] = count_nodes_in_file(path)

    print(render_table(results))


if __name__ == "__main__":
    main()