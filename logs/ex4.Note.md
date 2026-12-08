-- Đầu ra: Sinh file JSON có cấu trúc (summary + danh sách evidences gồm loại node, dòng, cột, ngữ cảnh).

-- Tác dụng: Dễ đọc lại, đối chiếu hoặc đưa làm dữ liệu đầu vào cho các bước phân tích/báo cáo tiếp theo thay vì chỉ nhìn log text rời rạc.

-- Giới hạn: Vẫn phản ánh dấu hiệu cú pháp tĩnh từ AST, chưa suy luận ngữ nghĩa hay trạng thái khi chạy thực tế.