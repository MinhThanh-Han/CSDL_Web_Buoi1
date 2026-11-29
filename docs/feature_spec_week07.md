# Đặc tả tính năng Buổi 7: Bộ lọc tùy chọn cho `GET /sections`

## 1. Yêu cầu nghiệp vụ
Người dùng giao diện CourseHub muốn chọn **“Chỉ hiện lớp còn chỗ”** qua API thay vì chỉ lọc mảng đã tải về React. Về phía API, lớp còn chỗ là lớp có `remaining > 0` trong kết quả hiện tại của `GET /sections`.

Bổ sung hai query parameter tùy chọn (`available_only` và `course_code`). Khi không truyền tham số, API phải giữ nguyên hành vi cũ để Frontend và các test của Buổi 5–6 tiếp tục chạy bình thường.

| Request | Mong đợi |
| :--- | :--- |
| `GET /sections` | Danh sách và thứ tự như trước khi sửa; trả HTTP `200`. |
| `GET /sections?available_only=true` | Chỉ các dòng `remaining > 0`; HTTP `200`, có thể trả `[]`. |
| `GET /sections?course_code=INT2204` | Chỉ lớp của học phần `INT2204`; chấp nhận chữ thường/khoảng trắng. |
| `GET /sections?course_code=INT2204&available_only=true` | Cả hai điều kiện cùng thỏa; không thay tên trường trả về. |
| `GET /sections?course_code=INT9999` | Không có lớp phù hợp: HTTP `200` và `[]`, không tự đổi thành `404`. |

---

## 2. Acceptance Criteria (Tiêu chí nghiệm thu)
- **AC1 – Không tham số:** Kết quả cũ và thứ tự hiển thị phải được giữ nguyên.
- **AC2 – `available_only=true`:** Không còn lớp có `remaining = 0` hoặc âm.
- **AC3 – `course_code`:** Lọc đúng, không phân biệt chữ hoa/thường, loại khoảng trắng ở đầu/cuối.
- **AC4 – Kết quả rỗng:** Trả về `[]` và HTTP `200`; không biến thành lỗi không tìm thấy sinh viên (`404`).
- **AC5 – Bất biến CSDL & nghiệp vụ:** Không thay bảng, view, dữ liệu, `POST /enrollments`, `DELETE /enrollments` hay HTTP `409`.
- **AC6 – Kết nối Frontend:** Bấm checkbox *"Chỉ hiện lớp còn chỗ"* ở React tạo request có query parameter (`?available_only=true`), nhận dữ liệu mới từ server; không chỉ lọc state tại client.

---

## 3. Ví dụ Input → Expected Output cho Unit Test (không phải SQL seed)

```text
INPUT:
  WEB-01 (INT2204, remaining=0)
  WEB-02 (INT2204, remaining=2)
  DM-01  (INT2205, remaining=1)

1. Mặc định (không tham số)      -> [WEB-01, WEB-02, DM-01]
2. available_only=true           -> [WEB-02, DM-01]
3. course_code=" int2204 "       -> [WEB-01, WEB-02]
4. Kết hợp course_code & avail   -> [WEB-02]
5. course_code="INT9999"         -> []
```

---

## 4. Lưu ý nền tảng CSDL
Lọc bằng Python ở Backend trong bài này giúp luyện đặc tả và unit test độc lập, nhưng vẫn tải toàn bộ `rows` từ PostgreSQL. Đây **không phải** tối ưu truy vấn. Với bảng dữ liệu lớn trong thực tế, cần đẩy `WHERE` và phân trang (`OFFSET`/`LIMIT` hoặc keyset) xuống SQL và dùng parameterized query, không nối trực tiếp tham số vào chuỗi SQL.
