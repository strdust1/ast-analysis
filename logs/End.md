### Hoàn tất nhánh phân tích tĩnh AST — SV1 (`ex03`–`ex08`)

- **Mục tiêu & phạm vi:** Xây dựng bộ công cụ phân tích tĩnh mã nguồn Python dựa trên AST (`ast.NodeVisitor`, `dataclasses`) cho nhánh SV1, trích xuất bằng chứng cú pháp (`If`, `Compare`, `Call`, `Raise`), lập `call_inventory` và phát hiện `*args` / `**kwargs` ở cả định nghĩa lẫn lời gọi hàm. Phạm vi dừng ở phân tích cú pháp tĩnh, không suy diễn trạng thái runtime.
- **Các module đã triển khai (`src/`):**
  - `ex03_sv1_visitor.py`: Duyệt AST, thu thập `evidence` kèm vị trí dòng/cột, xây dựng `call_inventory` và phát hiện `*args` / `**kwargs`.
  - `ex04_sv1_report.py`: Xuất báo cáo JSON chi tiết cho từng file (`summary`, `call_summary`, `evidences`, `call_inventory`).
  - `ex05_sv1_batch_compare.py`: Chạy hàng loạt trên nhiều file/thư mục và tổng hợp `grand_summary` / `grand_call_summary` (`logs/sv1_batch_report.json`).
  - `ex06_sv1_query_filter.py`: Lọc dữ liệu theo `node_type` hoặc lời gọi variadic (`*args`/`**kwargs`) và xuất bảng tổng hợp `logs/sv1_summary.csv`.
  - `ex07_sv1_markdown_report.py`: Tự động dựng báo cáo tổng hợp `logs/sv1_report.md` gồm tổng quan, bảng theo file, các điểm `Raise` và các lời gọi `*args`/`**kwargs`.
  - `ex08_sv1_verify_artifacts.py`: Kiểm tra tính nhất quán số lượng file, tổng `evidence` và tổng lời gọi giữa JSON, CSV và Markdown.
- **Trạng thái xác thực:** Đã chạy kiểm chứng và xác nhận dữ liệu khớp nhau giữa các định dạng đầu ra trong `logs/`.