import ast
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SV1_TARGET_NODES = ("If", "Compare", "Call", "Raise")


@dataclass
class EvidenceItem:
    node_type: str
    lineno: int
    col_offset: int
    evidence: str


@dataclass
class CallEntry:
    func_name: str
    lineno: int
    col_offset: int
    positional_count: int
    keyword_count: int
    has_star_args: bool
    has_star_kwargs: bool
    snippet: str


class SV1NodeVisitor(ast.NodeVisitor):
    def __init__(self, source: str) -> None:
        self.lines = source.splitlines()
        self.evidences: list[EvidenceItem] = []
        self.call_inventory: list[CallEntry] = []

    def _line_snippet(self, lineno: int) -> str:
        if 1 <= lineno <= len(self.lines):
            return self.lines[lineno - 1].strip()
        return ""

    def _record(self, node: ast.AST, node_type: str, detail: str) -> None:
        lineno = getattr(node, "lineno", 0)
        col_offset = getattr(node, "col_offset", 0)
        snippet = self._line_snippet(lineno)
        evidence_str = f"{detail} | line: {snippet}" if snippet else detail
        self.evidences.append(
            EvidenceItem(
                node_type=node_type,
                lineno=lineno,
                col_offset=col_offset,
                evidence=evidence_str,
            )
        )

    def _inspect_func_def(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if node.args.vararg is not None:
            arg_name = node.args.vararg.arg
            self._record(
                node.args.vararg,
                "VarArgDef",
                f"func={node.name} | *{arg_name}",
            )
        if node.args.kwarg is not None:
            kwarg_name = node.args.kwarg.arg
            self._record(
                node.args.kwarg,
                "KwArgDef",
                f"func={node.name} | **{kwarg_name}",
            )
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._inspect_func_def(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._inspect_func_def(node)

    def visit_If(self, node: ast.If) -> None:
        self._record(node, "If", "branch condition")
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        ops = [type(op).__name__ for op in node.ops]
        self._record(node, "Compare", f"ops={','.join(ops)}")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        func_name = ast.unparse(node.func)
        positional_count = sum(1 for a in node.args if not isinstance(a, ast.Starred))
        star_args = [a for a in node.args if isinstance(a, ast.Starred)]
        keyword_count = sum(1 for kw in node.keywords if kw.arg is not None)
        star_kwargs = [kw for kw in node.keywords if kw.arg is None]

        has_star_args = len(star_args) > 0
        has_star_kwargs = len(star_kwargs) > 0

        self._record(
            node,
            "Call",
            f"func={func_name}, *args={has_star_args}, **kwargs={has_star_kwargs}",
        )

        if has_star_args:
            starred_exprs = ", ".join(f"*{ast.unparse(a.value)}" for a in star_args)
            self._record(
                node,
                "StarArgsCall",
                f"func={func_name} | {starred_exprs}",
            )

        if has_star_kwargs:
            kw_exprs = ", ".join(
                f"**{ast.unparse(kw.value)}" for kw in star_kwargs if kw.value is not None
            )
            self._record(
                node,
                "StarKwargsCall",
                f"func={func_name} | {kw_exprs}",
            )

        self.call_inventory.append(
            CallEntry(
                func_name=func_name,
                lineno=getattr(node, "lineno", 0),
                col_offset=getattr(node, "col_offset", 0),
                positional_count=positional_count,
                keyword_count=keyword_count,
                has_star_args=has_star_args,
                has_star_kwargs=has_star_kwargs,
                snippet=self._line_snippet(getattr(node, "lineno", 0)),
            )
        )
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        exc_name = ast.unparse(node.exc) if node.exc is not None else "<bare raise>"
        self._record(node, "Raise", f"exc={exc_name}")
        self.generic_visit(node)


def analyze_file(file_path: Path) -> tuple[list[EvidenceItem], list[CallEntry]]:
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(file_path))
    visitor = SV1NodeVisitor(source)
    visitor.visit(tree)
    return visitor.evidences, visitor.call_inventory


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("samplefiles/sample_sv1.py")
    if not target.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {target}")

    evidences, call_inventory = analyze_file(target)

    output_lines: list[str] = [f"=== SV1 VISITOR EVIDENCE: {target} ==="]
    for idx, item in enumerate(evidences, start=1):
        output_lines.append(
            f"[{idx}] {item.node_type:<14} | line {item.lineno} (col {item.col_offset}) | {item.evidence}"
        )

    output_lines.append("\n=== CALL INVENTORY ===")
    for idx, entry in enumerate(call_inventory, start=1):
        output_lines.append(
            f"[{idx}] line {entry.lineno} | {entry.func_name} | "
            f"pos={entry.positional_count}, kw={entry.keyword_count}, "
            f"*args={entry.has_star_args}, **kwargs={entry.has_star_kwargs}"
        )

    output_text = "\n".join(output_lines)
    print(output_text)

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    (log_dir / "ex03_sv1.log").write_text(output_text, encoding="utf-8")

    inv_path = log_dir / "sv1_call_inventory.json"
    inv_path.write_text(
        json.dumps([asdict(c) for c in call_inventory], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()