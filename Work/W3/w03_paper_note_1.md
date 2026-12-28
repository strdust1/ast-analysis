# Paper Note #1 — PyTATG W03 (SV1)

## 1. Kiến trúc 4 tầng và luồng input/output
- **Representation:** Nhận source/repo Python -> xuất AST/CST/type evidence kèm `source_anchor` (`lineno`, `col_offset`, `end_lineno`, `end_col_offset`).
- **Synthesis:** Nhận evidence tĩnh + spec -> xuất objective candidates (`E`, `S`, `A`, `Q`, `alpha`, `key`) giữ nguyên guardrail chưa gán nhãn tự động.
- **Tracking / Orchestration:** Nhận objective candidates + lịch sử chạy -> xuất state (`open`/`blocked`/`satisfied`), de-dup key và event log v1.
- **Testing Effectiveness:** Nhận test/config/targets -> xuất pytest log, branch coverage (`coverage.py`), mutation/baseline signals.

## 2. Đối chiếu kiến trúc
- **PANTA:** Kết hợp phân tích tĩnh và động; PyTATG tách rõ bằng chứng tĩnh, synthesis và trạng thái theo dõi để dễ tái lập.
- **CodaMOSA:** Kết hợp LLM với tìm kiếm/coverage; PyTATG ràng buộc schema và provenance trước khi mở rộng sinh test.
- **LSPRAG:** Truy xuất ngữ cảnh hỗ trợ tổng hợp; PyTATG khóa guardrail (`pending_pi_review`, cấm tự gán `cat`) khi thiếu bằng chứng.

## 3. Lineage memo & nguồn bằng chứng
- Kế thừa `EvidenceRecord` từ W1–W2 (`pending_pi_review`, chưa tự suy diễn category).
- AST là mặc định zero-dependency cho anchor; LibCST chỉ dùng khi cần bảo toàn trivia/layout; Pyright/mypy chỉ bổ sung suy luận kiểu, không thay thế kiểm chứng runtime.

## 4. Câu hỏi gửi PI cho W04
1. Bảng taxonomy 6 category và quy tắc ánh xạ từ evidence sang `cat` (khi nào được rời `pending_pi_review`).
2. Quy tắc chuẩn hóa `key`, `alpha` và danh sách giá trị hợp lệ của `status`.
3. Xác nhận nguồn `toy_input.py` và `toy.json` chính thức (hiện ghi `missing_input` ở W03).