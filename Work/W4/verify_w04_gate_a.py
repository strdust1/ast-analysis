from __future__ import annotations

import json
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from objective_schema_w04 import validate_objective_payload


def main() -> None:
    valid_record = {
        "id": "obj_sv1_001",
        "src": {
            "file_path": "samplefiles/sample_sv1.py",
            "lineno": 10,
            "col_offset": 4,
            "end_lineno": 10,
            "end_col_offset": 28,
            "node_type": "If",
        },
        "cat": None,
        "E": "if x != 0: raise ValueError()",
        "S": "<module>.check",
        "A": {"policy": "manual_pi_approval_required"},
        "Q": {"confidence": "static_ast_only"},
        "alpha": None,
        "status": "pending_pi_review",
        "key": "sv1:if:sample_sv1.py:10:4",
        "provenance": {
            "repo": "ast-analysis",
            "commit": "HEAD",
            "file": "samplefiles/sample_sv1.py",
            "tool": "1_sv1_evidence_pipeline.py",
            "config": "scaffold_w04",
            "input": "missing_toy_json_scaffold",
            "output": "Work/W4/artifacts/toy_validated.json",
            "log": "Work/W4/artifacts/gate_a.log",
        },
    }

    missing_anchor = dict(
        valid_record,
        id="neg_missing_anchor",
        src={"file_path": "a.py"},
    )
    misplaced_prov = dict(valid_record, id="neg_misplaced_prov")
    misplaced_prov["src"] = dict(
        valid_record["src"],
        provenance=valid_record["provenance"],
    )
    misplaced_prov.pop("provenance")

    guardrail_cat = dict(
        valid_record,
        id="neg_guardrail_cat",
        cat="boundary",
    )

    assert validate_objective_payload(valid_record) == [], "Positive fixture bị lỗi"
    assert any(
        "src.lineno" in e for e in validate_objective_payload(missing_anchor)
    ), "Không bắt được case thiếu source_anchor"
    assert any(
        "provenance đặt sai vị trí" in e
        for e in validate_objective_payload(misplaced_prov)
    ), "Không bắt được case provenance đặt sai vị trí"
    assert any(
        "guardrail" in e for e in validate_objective_payload(guardrail_cat)
    ), "Không bắt được case vi phạm guardrail cat"

    out_dir = BASE_DIR / "artifacts"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "toy_validated.json"
    out_file.write_text(
        json.dumps([valid_record], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"PASS Gate A W04 - Đã xuất {out_file}")


if __name__ == "__main__":
    main()