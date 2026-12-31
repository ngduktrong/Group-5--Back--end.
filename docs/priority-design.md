# Thiết kế Database và cấu trúc dữ liệu `priority` (SCRUM-77 / 16.2)

Tài liệu này mô tả thiết kế trường `priority` cho bảng `feedbacks` trong khuôn khổ Story **SCRUM-16 (`NCL-02-CN-003`)** — *Gắn và sắp xếp mức ưu tiên*, để thống nhất với **Phong** (tránh xung đột migration với **SCRUM-12**) và **Trọng** (**SCRUM-15**) trước khi triển khai migration ở `16.3`.

## 1. Thay đổi bảng `feedbacks`

| Cột | Kiểu dữ liệu | Nullable | Default | Ràng buộc / Index | Ghi chú |
|---|---|---|---|---|---|
| `priority` | `VARCHAR(16)` | `NOT NULL` | `'medium'` | `CHECK (priority IN ('high', 'medium', 'low'))`, Index `ix_feedbacks_priority` | Lưu mức ưu tiên: `high` (Cao), `medium` (Trung bình), `low` (Thấp). |

**Lý do chọn `VARCHAR(16)` + `CHECK` thay vì native DB ENUM:**
- Tương thích đồng nhất giữa cả **PostgreSQL/Neon** và **SQLite** (local/pytest).
- Dễ mở rộng hoặc rollback migration bằng `op.batch_alter_table(...)` của Alembic.

## 2. Xử lý tương thích dữ liệu cũ

- Khi chạy migration `upgrade()`:
  - Thêm cột `priority` với `server_default='medium'`, `nullable=False`.
  - Mọi góp ý đã tồn tại trước đó tự động nhận giá trị `'medium'`.
- Khi chạy `downgrade()`:
  - Xóa index `ix_feedbacks_priority` và constraint `ck_feedbacks_priority`, sau đó xóa cột `priority`.

## 3. Hợp đồng dữ liệu API dự kiến (`16.4` & `16.5`)

- **Kiểu Enum/Literal trong Pydantic:** `Literal["high", "medium", "low"]` (mặc định `"medium"`).
- **Trường trả về trong `FeedbackRead`:** thêm `priority: Literal["high", "medium", "low"]`.
- **Cập nhật mức ưu tiên:** `PATCH /api/v1/feedbacks/{feedback_id}/priority` với body:
  ```json
  { "priority": "high" }
  ```
  - Hợp lệ → `200 OK`, trả về `FeedbackRead` đã cập nhật (kèm `updated_at`).
  - Không tìm thấy góp ý → `404 Not Found`.
  - Giá trị ngoài `high` / `medium` / `low` → `422 Unprocessable Entity`.
- **Sắp xếp danh sách:** query parameter `sort` trên `GET /api/v1/feedbacks` và `GET /api/v1/feedbacks/management`:
  - `sort=newest` (mặc định): `created_at DESC, id DESC` (giữ nguyên hành vi Sprint 1).
  - `sort=priority`: `high (1) → medium (2) → low (3)`, cùng mức thì `created_at DESC, id DESC`.

## 4. Phối hợp để tránh xung đột Migration

- **Với Phong (`SCRUM-12`):** xác nhận revision head Alembic hiện tại (`27f463189b6d`) trước khi tạo migration mới ở `16.3`; nếu `SCRUM-12` merge trước thì đặt `down_revision` nối tiếp sau revision của `SCRUM-12`.
- **Với Trọng (`SCRUM-15`):** hàm gắn ưu tiên sẽ tách riêng (ví dụ `assign_priority(content)`), không thay đổi đầu ra của `classify(content)`.
