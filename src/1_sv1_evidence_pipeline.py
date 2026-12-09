from __future__ import annotations

import ast
import hashlib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SV1_TARGET_NODES = ("If", "Compare", "Call", "Raise")


@dataclass(frozen=True)
class SourceAnchor:
    file_path: str
    lineno: int
    col_offset: int
    end_lineno: int
    end_col_offset: int
    node_type: str


@dataclass(frozen=True)
class EvidenceRecord:
    candidate_id: str
    source_anchor: SourceAnchor
    evidence: str
    provenance: dict[str, Any]
    review_status: str = "pending_pi_review"
    # Tuyệt đối không tự gán cat khi PI chưa phê duyệt
    mapped_cat: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _extract_source_evidence(source: str, lines: list[str], node: ast.AST) -> str:
    seg = ast.get_source_segment(source, node)
    if seg and seg.strip():
        return seg.strip()
    lineno = getattr(node, "lineno", 1)
    if 1 <= lineno <= len(lines):
        return lines[lineno - 1].strip()
    return type(node).__name__


def _build_candidate_id(file_path: str, node: ast.AST, evidence_text: str) -> str:
    raw = (
        f"{file_path}|{type(node).__name__}|"
        f"{getattr(node, 'lineno', 0)}:{getattr(node, 'col_offset', 0)}|{evidence_text}"
    )
    digest = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]
    return f"sv1_{type(node).__name__.lower()}_{digest}"


class SV1EvidenceVisitor(ast.NodeVisitor):
    def __init__(self, source: str, file_path: str, detector_id: str = "sv1_ast_detector_v1") -> None:
        self.source = source
        self.lines = source.splitlines()
        self.file_path = file_path
        self.detector_id = detector_id
        self.records: list[EvidenceRecord] = []
        self.call_inventory: list[dict[str, Any]] = []
        self._scope_stack: list[str] = ["<module>"]

    def _current_scope(self) -> str:
        return ".".join(self._scope_stack)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._scope_stack.append(node.name)
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._scope_stack.append(node.name)
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._scope_stack.append(node.name)
        self.generic_visit(node)
        self._scope_stack.pop()

    def _record_node(self, node: ast.AST, extra_meta: dict[str, Any] | None = None) -> None:
        node_type = type(node).__name__
        lineno = getattr(node, "lineno", 1)
        col = getattr(node, "col_offset", 0)
        end_lineno = getattr(node, "end_lineno", lineno)
        end_col = getattr(node, "end_col_offset", col)
        source_evidence = _extract_source_evidence(self.source, self.lines, node)

        anchor = SourceAnchor(
            file_path=self.file_path,
            lineno=lineno,
            col_offset=col,
            end_lineno=end_lineno,
            end_col_offset=end_col,
            node_type=node_type,
        )
        provenance: dict[str, Any] = {
            "detector": self.detector_id,
            "track": "SV1",
            "analysis_mode": "static_ast_only",
            "scope": self._current_scope(),
            "cat_mapping_policy": "manual_pi_approval_required",
        }
        if extra_meta:
            provenance.update(extra_meta)

        record = EvidenceRecord(
            candidate_id=_build_candidate_id(self.file_path, node, source_evidence),
            source_anchor=anchor,
            evidence=source_evidence,
            provenance=provenance,
            review_status="pending_pi_review",
            mapped_cat=None,
        )
        self.records.append(record)

    def visit_If(self, node: ast.If) -> None:
        self._record_node(node, {"has_orelse": bool(node.orelse)})
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        ops = [type(op).__name__ for op in node.ops]
        self._record_node(node, {"ops": ops})
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        has_star_args = any(isinstance(arg, ast.Starred) for arg in node.args)
        has_star_kwargs = any(kw.arg is None for kw in node.keywords)
        func_name = ast.unparse(node.func) if hasattr(ast, "unparse") else type(node.func).__name__

        self._record_node(
            node,
            {
                "func_name": func_name,
                "has_star_args": has_star_args,
                "has_star_kwargs": has_star_kwargs,
            },
        )
        self.call_inventory.append(
            {
                "lineno": getattr(node, "lineno", 1),
                "col_offset": getattr(node, "col_offset", 0),
                "scope": self._current_scope(),
                "func_name": func_name,
                "has_star_args": has_star_args,
                "has_star_kwargs": has_star_kwargs,
            }
        )
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        exc_type = type(node.exc).__name__ if node.exc is not None else None
        self._record_node(node, {"exc_node_type": exc_type, "has_cause": node.cause is not None})
        self.generic_visit(node)


def analyze_source(source: str, file_path: str = "<memory>") -> tuple[list[EvidenceRecord], list[dict[str, Any]]]:
    tree = ast.parse(source, filename=file_path)
    visitor = SV1EvidenceVisitor(source=source, file_path=file_path)
    visitor.visit(tree)
    return visitor.records, visitor.call_inventory


def analyze_path(path: Path) -> tuple[list[EvidenceRecord], list[dict[str, Any]]]:
    source = path.read_text(encoding="utf-8")
    return analyze_source(source=source, file_path=str(path))

if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("Cách dùng: python src/1_sv1_evidence_pipeline.py <đường_dẫn_file.py>")
        sys.exit(1)

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"Không tìm thấy file: {target}")
        sys.exit(1)

    records, _ = analyze_path(target)
    print(json.dumps([r.to_dict() for r in records], ensure_ascii=False, indent=2))