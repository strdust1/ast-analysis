# Ambiguity Log #1 & Biên bản Gate A (W04)

- **Schema version:** `w04-scaffold-v1` (zero-dependency, stdlib only)
- **Trạng thái đầu vào:** `missing_input` cho `toy.json` — dùng fixture tổng hợp trong `verify_w04_gate_a.py` để kiểm chứng cấu trúc.

## 1. Mục còn mơ hồ / chờ PI duyệt
- **Taxonomy 6 category & mapping:** Chưa có bảng ánh xạ chính thức từ PI -> giữ `cat = null` khi `status = "pending_pi_review"`.
- **Chuẩn hóa `alpha` & `key`:** Chưa chốt thang điểm/ngưỡng và quy tắc canonical key -> giữ `alpha = null` ở scaffold.
- **Từ vựng `status`:** Đã dựng tập tạm (`pending_pi_review`, `approved`, `rejected`, `provisional`, `unknown`), chờ đối chiếu bản v1 của PI.

## 2. Gate A Checklist
- [x] Schema đủ 10 trường bắt buộc + `provenance` tách riêng ở root.
- [x] Validator bắt được record thiếu `source_anchor`, `provenance` đặt sai vị trí và vi phạm guardrail `cat`.
- [x] Chạy sạch từ môi trường Python hiện tại (không phụ thuộc gói ngoài).
- [ ] Nhận xác nhận chính thức của PI về taxonomy/mapping/normalization để khóa contract.