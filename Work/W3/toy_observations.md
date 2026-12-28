# Quan sát toy_input.py (W03)

- **Trạng thái đầu vào:** `missing_input` — không tìm thấy `toy_input.py` trong cây thư mục dự án hiện tại.
- **Comparison #1:** Chưa có `lineno:col_offset -> end_lineno:end_col_offset` gốc | Cú pháp: chưa đối chiếu | Nguồn bổ sung: `BoundaryInput` spec + type/domain evidence | Chưa xác nhận: miền hợp lệ runtime.
- **Comparison #2:** Chưa có `lineno:col_offset -> end_lineno:end_col_offset` gốc | Cú pháp: chưa đối chiếu | Nguồn bổ sung: quy tắc chained/operator từ PI | Chưa xác nhận: ngắn mạch/type narrowing.
- **Call `getattr`:** Chưa có `lineno:col_offset -> end_lineno:end_col_offset` gốc | Cú pháp: `getattr(...)` | Nguồn bổ sung: type/runtime evidence của object và tên thuộc tính | Chưa xác nhận: thuộc tính tồn tại động lúc chạy.
- **Fallback tạm cho W03:** Dùng `tests/test_sv1_fixtures.py` và kết quả `verify_req3.py` để minh họa anchor/guardrail cho đến khi PI cấp `toy_input.py`.