1. Cây cú pháp trừu tượng (AST) bắt đầu từ node gốc Module, đại diện cho toàn bộ file mã nguồn và chứa danh sách các câu lệnh cấp cao nhất trong trường body.

2. Hàm one_plus_one được biểu diễn bằng node FunctionDef, lưu tên hàm, danh sách tham số (arguments), kiểu trả về (returns) và các câu lệnh bên trong thân hàm.

3. Câu lệnh gán a = 1 + 1 là node Assign với đích gán Name(id='a', ctx=Store()) và giá trị là BinOp gồm hai toán hạng Constant(value=1) nối qua toán tử Add().

4. Câu lệnh return a được biểu diễn bằng node Return trỏ tới Name(id='a', ctx=Load()).

5. Khối if __name__ == "__main__": tương ứng với node If, trong đó điều kiện test là node Compare so sánh biến __name__ với hằng chuỗi '__main__' qua toán tử Eq().

6. Phần thân của khối If chứa lời gọi hàm Expr(value=Call(...)) thực thi print(one_plus_one()).

7. ast.dump() hiển thị cấu trúc phân cấp của các node và thuộc tính cú pháp mà không giữ nguyên định dạng khoảng trắng hay chú thích gốc.

8. Đây là biểu diễn cấu trúc tĩnh ở mức cú pháp, chưa chứng minh đoạn mã có chạy thành công hay giá trị trả về lúc runtime.

9. Khi phân tích kiểm thử hoặc suy luận hành vi, cần kết hợp thêm ngữ cảnh thực thi/đặc tả thay vì chỉ dựa vào hình dạng cây AST.