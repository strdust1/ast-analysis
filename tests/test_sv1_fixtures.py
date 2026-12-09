from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def _load_pipeline_module():
    module_path = ROOT_DIR / "src" / "1_sv1_evidence_pipeline.py"
    if not module_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file pipeline: {module_path}")

    spec = importlib.util.spec_from_file_location("sv1_evidence_pipeline", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Không tạo được spec cho: {module_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules["sv1_evidence_pipeline"] = module
    spec.loader.exec_module(module)
    return module


_pipeline = _load_pipeline_module()
EvidenceRecord = _pipeline.EvidenceRecord
analyze_source = _pipeline.analyze_source

POSITIVE_FIXTURE = '''
def evaluate_input(value, *args, **kwargs):
    if value < 0:
        raise ValueError("value must be non-negative")
    if value == 10:
        return dispatch_item(value, *args, **kwargs)
    return value
'''.strip()

NEGATIVE_FIXTURE = '''
"""Module chỉ chứa hằng số, gán biến và định nghĩa hàm rỗng."""

BASE_LIMIT = 100
OFFSET = 8


def pure_placeholder():
    x = BASE_LIMIT + OFFSET
    y = x
'''.strip()


def assert_record_contract(rec: EvidenceRecord) -> None:
    assert isinstance(rec.candidate_id, str) and rec.candidate_id.startswith("sv1_")
    assert rec.source_anchor.file_path
    assert rec.source_anchor.lineno >= 1
    assert rec.source_anchor.node_type in {"If", "Compare", "Call", "Raise"}
    assert isinstance(rec.evidence, str) and len(rec.evidence.strip()) > 0
    assert isinstance(rec.provenance, dict) and rec.provenance.get("track") == "SV1"
    # Ràng buộc bắt buộc: chưa có phê duyệt PI thì không tự mapping sang cat
    assert rec.review_status == "pending_pi_review"
    assert rec.mapped_cat is None


def run_all_checks() -> None:
    pos_records, pos_calls = analyze_source(POSITIVE_FIXTURE, file_path="fixtures/pos_case.py")
    assert len(pos_records) > 0, "Positive fixture phải trích xuất được evidence"
    node_types_found = {r.source_anchor.node_type for r in pos_records}
    assert {"If", "Compare", "Call", "Raise"}.issubset(node_types_found)

    for rec in pos_records:
        assert_record_contract(rec)

    assert any(c["has_star_args"] and c["has_star_kwargs"] for c in pos_calls)

    neg_records, neg_calls = analyze_source(NEGATIVE_FIXTURE, file_path="fixtures/neg_case.py")
    assert neg_records == [], f"Negative fixture không được sinh evidence, nhận được: {neg_records}"
    assert neg_calls == []

    print("PASS: Positive/Negative fixtures và guardrail chưa tự mapping cat đều đạt.")


if __name__ == "__main__":
    run_all_checks()
