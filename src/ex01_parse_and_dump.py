import ast
import sys
from pathlib import Path


def parse_and_dump(source_path: Path, indent: int | None = 2) -> str:
    source_text = source_path.read_text(encoding="utf-8")
    tree = ast.parse(source_text, filename=str(source_path))
    return ast.dump(tree, indent=indent)


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("src/hello.py")
    if not target.exists():
        raise FileNotFoundError(f"Không tìm thấy file nguồn: {target}")

    dump_output = parse_and_dump(target)
    print(f"=== AST DUMP FOR: {target} ===")
    print(dump_output)


if __name__ == "__main__":
    main()
