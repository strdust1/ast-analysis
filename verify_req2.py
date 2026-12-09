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


def verify_req2() -> None:
    mod = load_sv1_module()

    sample = """
def check(x):
    if x != 0:
        raise RuntimeError("bad")
    return abs(x)
"""

    records, _ = mod.analyze_source(sample, "check_req2.py")
    assert len(records) > 0, "Không có record nào được tạo"

    required_fields = ("candidate_id", "source_anchor", "evidence", "provenance", "review_status")
    anchor_fields = ("file_path", "lineno", "col_offset", "end_lineno", "end_col_offset", "node_type")

    for r in records:
        d = r.to_dict()
        for field in required_fields:
            assert field in d and d[field] is not None, f"Thiếu trường {field}"
        for a_field in anchor_fields:
            assert a_field in d["source_anchor"], f"Thiếu trường anchor {a_field}"
        assert isinstance(d["provenance"], dict) and len(d["provenance"]) > 0
        assert d["review_status"] == "pending_pi_review"
        assert d["mapped_cat"] is None

    first = records[0].to_dict()
    print("PASS Yêu cầu 2 - Số record kiểm tra:", len(records))
    print("candidate_id :", first["candidate_id"])
    print("source_anchor:", first["source_anchor"])
    print("evidence     :", repr(first["evidence"]))
    print("provenance   :", first["provenance"])
    print("review_status:", first["review_status"], "| mapped_cat:", first["mapped_cat"])


if __name__ == "__main__":
    verify_req2()