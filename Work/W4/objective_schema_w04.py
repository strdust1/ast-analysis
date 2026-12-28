from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

REQUIRED_TOP_LEVEL_FIELDS = (
    "id",
    "src",
    "cat",
    "E",
    "S",
    "A",
    "Q",
    "alpha",
    "status",
    "key",
)

REQUIRED_PROVENANCE_FIELDS = (
    "repo",
    "commit",
    "file",
    "tool",
    "config",
    "input",
    "output",
    "log",
)

ALLOWED_STATUSES = {
    "pending_pi_review",
    "approved",
    "rejected",
    "provisional",
    "unknown",
}


@dataclass(frozen=True)
class SourceAnchorW04:
    file_path: str
    lineno: int
    col_offset: int
    end_lineno: int
    end_col_offset: int
    node_type: str


@dataclass(frozen=True)
class ProvenanceW04:
    repo: str
    commit: str
    file: str
    tool: str
    config: str
    input: str
    output: str
    log: str


@dataclass
class ObjectiveRecordW04:
    id: str
    src: SourceAnchorW04
    cat: str | None
    E: str
    S: str
    A: dict[str, Any]
    Q: dict[str, Any]
    alpha: float | None
    status: str
    key: str
    provenance: ProvenanceW04
    extra_meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "src": {
                "file_path": self.src.file_path,
                "lineno": self.src.lineno,
                "col_offset": self.src.col_offset,
                "end_lineno": self.src.end_lineno,
                "end_col_offset": self.src.end_col_offset,
                "node_type": self.src.node_type,
            },
            "cat": self.cat,
            "E": self.E,
            "S": self.S,
            "A": self.A,
            "Q": self.Q,
            "alpha": self.alpha,
            "status": self.status,
            "key": self.key,
            "provenance": {
                "repo": self.provenance.repo,
                "commit": self.provenance.commit,
                "file": self.provenance.file,
                "tool": self.provenance.tool,
                "config": self.provenance.config,
                "input": self.provenance.input,
                "output": self.provenance.output,
                "log": self.provenance.log,
            },
        }


def validate_objective_payload(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    src_raw = payload.get("src")
    if isinstance(src_raw, dict) and "provenance" in src_raw:
        errors.append(
            "provenance đặt sai vị trí: nằm bên trong src thay vì tách riêng ở root"
        )

    for field_name in REQUIRED_TOP_LEVEL_FIELDS:
        if field_name not in payload:
            errors.append(f"Thiếu trường bắt buộc: {field_name}")

    if not isinstance(src_raw, dict):
        errors.append("src phải là object/dict chứa source anchor")
    else:
        for req in ("file_path", "lineno", "col_offset", "node_type"):
            val = src_raw.get(req)
            if val is None or val == "":
                errors.append(f"Thiếu hoặc rỗng source anchor: src.{req}")
        if "lineno" in src_raw and isinstance(src_raw["lineno"], bool):
            errors.append("src.lineno không được là bool")
        elif "lineno" in src_raw and not isinstance(src_raw["lineno"], int):
            errors.append("src.lineno phải là int")

    prov = payload.get("provenance")
    if not isinstance(prov, dict):
        errors.append("provenance phải là object tách riêng ở root")
    else:
        for req in REQUIRED_PROVENANCE_FIELDS:
            val = prov.get(req)
            if val is None or val == "":
                errors.append(f"Thiếu provenance.{req}")

    status = payload.get("status")
    if status not in ALLOWED_STATUSES:
        errors.append(f"status không hợp lệ: {status}")

    if status == "pending_pi_review" and payload.get("cat") is not None:
        errors.append("Vi phạm guardrail: pending_pi_review không được tự gán cat")

    alpha = payload.get("alpha")
    if alpha is not None and (
        isinstance(alpha, bool) or not isinstance(alpha, (int, float))
    ):
        errors.append("alpha phải là số hoặc null")

    key = payload.get("key")
    if not isinstance(key, str) or not key.strip():
        errors.append("key phải là chuỗi không rỗng")

    return errors