# W03 Tool Selection — PyTATG (SV1)

| Nguồn bằng chứng | Câu hỏi kỹ thuật phù hợp | Lý do chọn | Giới hạn kiểm tra được |
| :--- | :--- | :--- | :--- |
| AST (`ast`) | Có node `If`/`Compare`/`Call`/`Raise` nào, tọa độ anchor ra sao? | Có sẵn trong stdlib, khớp pipeline SV1 hiện tại | Mất comment/formatting, không xác nhận kiểu/nhánh runtime |
| CST (`LibCST`) | Segment/định dạng gốc có giữ nguyên khi sửa hoặc sinh code không? | Giữ layout, comment và dấu ngoặc | Nặng hơn AST, không tự chứng minh hành vi runtime |
| Type Checker (`Pyright`/`mypy`) | Tham số/biến có annotation hay `Any`/ambiguous? | Hỗ trợ suy luận kiểu tĩnh cho boundary/dispatch | Phụ thuộc cấu hình/stub, không thay thế thực thi thật |


* Sử dụng tổ hợp phím Ctrl + Shift + V để xem ở trạng thái review