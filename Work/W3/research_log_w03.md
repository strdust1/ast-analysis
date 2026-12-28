# Research Log — W03 (SV1)

- **Tuần / Track:** W03 · SV1 (Python Adapter Objective Synthesis & Tracking)
- **Thư mục:** `Work/W3/`
- **Trạng thái:** Ready for W03 review / Pending PI input for W04 Gate A

## 1. Lệnh đã chạy
- `python verify_req2.py`
- `python verify_req3.py`
- `python tests\test_sv1_fixtures.py`

## 2. Raw evidence & artifacts
- Pipeline lõi: `src/1_sv1_evidence_pipeline.py`
- Kiểm chứng: `verify_req2.py`, `verify_req3.py`, `tests/test_sv1_fixtures.py`
- Hồ sơ W03: `Work/W3/w03_paper_note_1.md`, `Work/W3/w03_tool_selection.md`, `Work/W3/toy_observations.md`, `Work/W3/research_log_w03.md`

## 3. Blockers & Ambiguities
- `missing_input`: Không tìm thấy `toy_input.py` trong bản tải về; đã ghi nhận blocker và dùng fixture/sample hiện có làm scaffold tạm.
- Chưa có taxonomy 6 category, quy tắc chuẩn hóa `key`/`alpha` và `status` vocabulary chính thức từ PI.

## 4. Checklist bàn giao W03
- [v] Sơ đồ 4 tầng kèm input/output giữa các tầng.
- [v] Bảng chọn nguồn bằng chứng (AST, CST, Type Checker) có lý do và giới hạn kiểm tra được.
- [v] Ghi nhận trạng thái `missing_input` cho `toy_input.py` thay vì để trống placeholder.
- [ ] Gửi câu hỏi PI và chốt commit/PR trước khi khóa Gate A ở `Work/W4/`.