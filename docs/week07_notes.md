# CourseHub Week 07 - Release Candidate

## Spec / Implementation
- **Branch / PR / Reviewer / Commit:** Nhánh `week07-release-candidate` (tạo từ `main` chứa đầy đủ Buổi 6).
- **Feature & Acceptance Criteria (`AC1..AC6`):**
  - **AC1 (Mặc định):** `GET /api/sections` trả đủ 5 lớp đúng thứ tự cũ → **PASS**
  - **AC2 (`available_only=true`):** Loại `DM-01` (`remaining=0`), trả 4 lớp còn chỗ → **PASS**
  - **AC3 (`course_code=INT2204` / ` int2204 `):** Lọc đúng 3 lớp `INT2204` (`RACE-01`, `WEB-01`, `WEB-02`), không phân biệt hoa/thường và trim khoảng trắng → **PASS**
  - **AC4 (Kết quả rỗng `INT9999`):** Trả `[]` và HTTP `200`, không đổi sang `404` → **PASS**
  - **AC5 (Bất biến CSDL & nghiệp vụ):** Không sửa schema/view/seed, giữ nguyên `POST/DELETE /enrollments` và row-lock `FOR UPDATE` → **PASS**
  - **AC6 (Frontend React):** Checkbox *"Chỉ hiện lớp còn chỗ"* trong `frontend/src/App.jsx` gửi `available_only=true` qua HTTP và không lọc mảng local → **PASS**
- **Diff quan trọng:**
  - Thêm `backend/app/section_filters.py` (hàm lọc thuần Python, bất biến dữ liệu nguồn).
  - Cập nhật `backend/app/main.py` (gọi `filter_sections(...)` ở `list_sections` và gắn `demo_read_only_guard`).
  - Thêm `backend/tests/test_section_filters.py` (6 unit test) và `scripts/smoke_release.py` (smoke test read-only).

## Testing
- `python -m pytest backend/tests -q`: **8 passed** (6 test mới trong `test_section_filters.py` + 2 OpenAPI contract test).
- `npm test` (Frontend): **8/8 passed**.
- `npm run build` (Frontend): Build production bundle thành công.
- **Compose / Smoke script (`python scripts/smoke_release.py`):**
  - `PASS GET /api/health (HTTP 200 + JSON object)`
  - `PASS GET /api/sections?available_only=true (4 lớp)`
- **Regression `201 / 204 / 404 / 409` qua Nginx (`http://127.0.0.1:8080`) & SQL:**
  - `POST /api/enrollments` (`22000004` + `WEB-02`) → `HTTP 201`
  - `DELETE /api/enrollments/22000004/WEB-02` → `HTTP 204`
  - `POST /api/enrollments` (`99999999` + `WEB-01`) → `HTTP 404` (`Khong tim thay sinh vien`)
  - `POST /api/enrollments` (`22000004` + `DM-01`) → `HTTP 409` (`Lop hoc phan da het cho`)
  - SQL kiểm chứng: `v_section_summary` trở về `WEB-02 (enrolled=0, remaining=2)`; `enrollment_events` ghi đủ `id=100014 (CREATED)` và `id=100015 (CANCELLED)`.

## AI / Security
- **1 đề xuất AI đã sử dụng và test xác minh:** Tách logic lọc `filter_sections` sang module thuần Python (`section_filters.py`) nhận `Mapping[str, Any]` để kiểm thử 6 case (kể cả `[]` và bất biến `ROWS`) mà không cần mở kết nối PostgreSQL; xác minh bằng `pytest` (6 passed) và kiểm tra qua Nginx cổng `8080`.
- **1 đề xuất AI không dùng nguyên xi / bác bỏ:** Không thay thế toàn bộ câu SQL hoặc bỏ `WHERE` + phân trang `OFFSET/LIMIT` đang có ở `GET /sections` để giữ tương thích hoàn toàn với Bài 4 Buổi 5.
- **Bảo mật demo:** Chưa có authentication/authorization; dữ liệu là dữ liệu giả lập thực hành. Đã bổ sung `backend/app/demo_guard.py` (`DEMO_READ_ONLY=1` chặn mọi method ghi với `HTTP 403 {"detail": "Public demo: read-only mode"}`, mặc định `0` cho lab local).

## Bài tập tự luyện (Mục XV.2)
- **Bài 1 (bắt buộc):** Đã hỗ trợ `course_code` trong `filter_sections` và `GET /sections`, có đủ test cho `INT2204`, ` int2204 `, `INT9999` (`[]`) và kết hợp `course_code + available_only`.
- **Bài 2 (bắt buộc):** Đã thử sửa `> 0` thành `>= 0` trong `section_filters.py`: `pytest` báo đỏ đúng 2 test (`test_available_only_excludes_full_sections` và `test_combined_filters` vì lọt `WEB-01` có `remaining=0`), sau đó đã khôi phục lại `> 0` và xác nhận `8 passed`.
- **Bài 3 (bắt buộc):** Báo cáo này ghi nhận đầy đủ luồng HTTP → Nginx → FastAPI → PostgreSQL SQL.
- **Bài 4 (mở rộng CSDL):** `GET /sections` trong `main.py` đã dùng `WHERE` + parameterized query (`:course_code`, `:q`) và `ORDER BY v.class_id ASC OFFSET :skip LIMIT :limit` ngay tại PostgreSQL để tránh tải toàn bộ bảng lớn về RAM Python.

## Release Notes (`CourseHub v0.7.0-rc1`)
- **URL local:** `http://127.0.0.1:8080` (qua Nginx reverse proxy) và `http://127.0.0.1:8000/docs` (FastAPI Swagger).
- **Lệnh dựng lại:**
  1. Tạo `backend/.env.docker` từ `backend/.env.docker.example`
  2. Chạy `docker compose up -d --build`
  3. Chạy `python scripts/smoke_release.py`
- **Known issues / Giới hạn:** PostgreSQL chạy trên máy host; chưa có đăng nhập/phân quyền nên không đưa dữ liệu thật ra Internet.
