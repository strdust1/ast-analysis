from __future__ import annotations

import importlib.util
import pathlib
import sys


def load_sv1_module(path_str: str = "src/1_sv1_evidence_pipeline.py"):
    p = pathlib.Path(path_str)
    mod_name = "sv1_evidence_pipeline"
    spec = importlib.util.spec_from_file_location(mod_name, p)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Không nạp được module từ {p}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _assert_guardrail(records: list) -> None:
    for r in records:
        d = r.to_dict()
        assert d["review_status"] == "pending_pi_review", (
            f"Sai review_status trên {d['candidate_id']}: {d['review_status']}"
        )
        assert d["mapped_cat"] is None, (
            f"Vi phạm guardrail: mapped_cat bị gán tự động trên {d['candidate_id']}: {d['mapped_cat']}"
        )
        assert d["provenance"].get("cat_mapping_policy") == "manual_pi_approval_required", (
            f"Thiếu chính sách manual_pi_approval_required trên {d['candidate_id']}"
        )
        assert d["provenance"].get("track") == "SV1"
        assert d["provenance"].get("analysis_mode") == "static_ast_only"


def test_positive_fixtures(mod) -> int:
    positive_code = """
class Validator:
    def check(self, value):
        if value < 0:
            raise ValueError("negative")
        elif value == 0:
            return log("zero")
        return value
"""
    records, call_inventory = mod.analyze_source(positive_code, "positive_fixture.py")
    _assert_guardrail(records)

    node_types = [r.source_anchor.node_type for r in records]
    scopes = {r.source_anchor.node_type: r.provenance.get("scope") for r in records}

    for expected_type in ("If", "Compare", "Call", "Raise"):
        assert expected_type in node_types, f"Thiếu node dương tính loại {expected_type}"

    assert scopes["Raise"] == "<module>.Validator.check"
    assert scopes["Call"] == "<module>.Validator.check"
    assert len(call_inventory) >= 1

    # Kiểm tra tính xác định (deterministic candidate_id) khi chạy lại cùng input
    records_again, _ = mod.analyze_source(positive_code, "positive_fixture.py")
    ids_first = [r.candidate_id for r in records]
    ids_again = [r.candidate_id for r in records_again]
    assert ids_first == ids_again, "candidate_id không ổn định giữa 2 lần chạy"

    return len(records)


def test_negative_fixtures(mod) -> int:
    negative_code = """
\"\"\"Module chỉ chứa khai báo, phép gán và trả về giá trị thuần túy.\"\"\"

BASE_OFFSET = 10
TITLE = "static-only"


def pure_math(a, b):
    total = a + b
    offset_total = total + BASE_OFFSET
    return offset_total
"""
    records, call_inventory = mod.analyze_source(negative_code, "negative_fixture.py")
    _assert_guardrail(records)

    assert len(records) == 0, (
        f"Negative fixture bị bắt nhầm node: {[r.to_dict() for r in records]}"
    )
    assert len(call_inventory) == 0, (
        f"Negative fixture bị bắt nhầm call: {call_inventory}"
    )
    return 0


def test_sample_files_guardrail(mod) -> int:
    sample_dir = pathlib.Path("samplefiles")
    if not sample_dir.exists():
        return 0

    total_checked = 0
    for py_file in sorted(sample_dir.glob("*.py")):
        records, _ = mod.analyze_path(py_file)
        _assert_guardrail(records)
        total_checked += len(records)
    return total_checked


def verify_req3() -> None:
    mod = load_sv1_module()

    pos_count = test_positive_fixtures(mod)
    neg_count = test_negative_fixtures(mod)
    sample_count = test_sample_files_guardrail(mod)

    print("PASS Yêu cầu 3 - Positive/Negative fixtures & Guardrail PI approval đều đạt!")
    print(f"- Positive fixture records : {pos_count}")
    print(f"- Negative fixture records : {neg_count} (0 false positive)")
    print(f"- Samplefiles records checked: {sample_count} (tất cả pending_pi_review & mapped_cat=None)")


if __name__ == "__main__":
    verify_req3()