# API — Hộp góp ý thực tập

Tài liệu tương tác có tại `/docs` khi ứng dụng đang chạy. OpenAPI JSON có tại `/openapi.json`.

## 1. Base URL

- Local: `http://127.0.0.1:8000`
- Render: `https://group-5-bankend.onrender.com`
- Frontend Vercel: `https://group-5-font-end.vercel.app`

Frontend hiện gọi backend Render trực tiếp. Vercel `/api/v1/...` không phải proxy API; request API phải dùng URL backend Render.

## 2. Endpoint hiện có

| Method | Path | Mô tả |
|---|---|---|
| GET | `/health` | Kiểm tra server |
| GET | `/` | Thông báo server đang chạy |
| POST | `/api/v1/feedbacks` | Tạo góp ý chung |
| POST | `/api/v1/feedbacks/intern` | Tạo góp ý thực tập sinh |
| GET | `/api/v1/feedbacks` | Danh sách góp ý |
| GET | `/api/v1/feedbacks/management` | Danh sách cho ban quản lý |
| GET | `/api/v1/feedbacks/by-topic?topic=...` | Lọc góp ý theo chủ đề |
| GET | `/api/v1/feedbacks/owner/by-topic?topic=...` | Owner lọc góp ý theo chủ đề |
| PATCH | `/api/v1/feedbacks/{feedback_id}/topic` | Sửa chủ đề |
| PATCH | `/api/v1/feedbacks/{feedback_id}/priority` | Sửa mức ưu tiên |
| GET | `/api/v1/topics` | Danh sách chủ đề |
| POST | `/api/v1/topics` | Tạo chủ đề |
| DELETE | `/api/v1/topics/{topic_id}` | Xóa chủ đề |
| GET | `/api/feedbacks` | Route tương thích cũ: danh sách |
| POST | `/api/feedbacks` | Route tương thích cũ: tạo góp ý |

## 3. Schema FeedbackRead

Response góp ý phiên bản mới:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Cơ sở vật chất",
  "created_at": "2026-12-30T04:56:06Z",
  "original_topic": null,
  "topic_source": "llm",
  "priority": "medium",
  "updated_at": "2026-12-30T04:56:06Z"
}
```

| Field | Kiểu | Mô tả |
|---|---|---|
| `id` | integer | ID feedback |
| `content` | string | Nội dung đã chuẩn hóa |
| `topic` | string/null | Chủ đề hiện tại |
| `created_at` | datetime | Thời gian tạo UTC |
| `original_topic` | string/null | Chủ đề trước lần sửa thủ công đầu tiên |
| `topic_source` | string/null | `llm`, `keyword`, `manual`, `classified` hoặc null |
| `priority` | string | `high`, `medium`, `low` |
| `updated_at` | datetime/null | Thời gian cập nhật |

`topic_source` mới thường là:

- `llm`: LLM phân loại thành công.
- `keyword`: LLM chưa cấu hình hoặc lỗi; backend fallback từ khóa.
- `manual`: dữ liệu cũ/seed được gán thủ công.
- `classified`: giá trị tương thích cũ.

## 4. Tạo góp ý

### POST `/api/v1/feedbacks/intern`

API dành cho giao diện thực tập sinh.

Request:

```json
{
  "content": "Máy chiếu ở phòng học bị mờ"
}
```

### POST `/api/v1/feedbacks`

API chung, dùng cùng schema tạo góp ý.

Request:

```json
{
  "content": "Mentor trả lời tin nhắn khá chậm"
}
```

Validation:

- `content` bắt buộc.
- Sau khi bỏ khoảng trắng đầu/cuối, độ dài từ 10–1000 ký tự.
- Chuỗi chỉ có khoảng trắng bị từ chối.
- Không được gửi `topic`, `topic_source`, `priority`, `original_topic`.
- Body có trường ngoài hợp đồng bị từ chối với HTTP 422.

Response thành công: HTTP 201, schema `FeedbackRead`.

### Luồng phân loại

1. API nhận `content`.
2. Feedback service đọc danh sách topic từ database.
3. Classification service:
   - Nếu đủ `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`, gọi LLM.
   - Nếu LLM lỗi hoặc phản hồi không hợp lệ, fallback sang keyword.
   - Nếu LLM chưa cấu hình, dùng keyword ngay.
4. LLM chỉ được chọn topic trong danh sách database.
5. Topic LLM ngoài danh sách hợp lệ được chuyển thành `Khác`.
6. Topic `Khác` phải tồn tại trong database để làm fallback.
7. Repository lưu `topic`, `topic_source`, `priority`, `content`.
8. API trả `FeedbackRead`.

```text
POST feedback
  -> Feedback Service
  -> Topic Repository: lấy danh sách topic
  -> Classification Service
       -> LLM thành công: topic_source="llm"
       -> LLM lỗi/chưa cấu hình: keyword: topic_source="keyword"
  -> Feedback Repository
  -> lưu database
  -> trả FeedbackRead
```

### LLM

- Endpoint tương thích OpenAI: `{LLM_BASE_URL}/chat/completions`.
- `temperature=0`.
- Prompt yêu cầu JSON `{ "topic": "...", "confidence": ... }`.
- `topic_prompt_v1` là mã prompt hiện tại.
- Email và số điện thoại được che trước khi gửi LLM.
- Không gửi tên, email, account ID hoặc dữ liệu định danh khác trong request feedback.
- LLM trả topic ngoài danh sách → `Khác`.
- LLM trả JSON sai → `LLMError` → fallback keyword.
- Timeout mặc định hiện tại: 45 giây.
- `max_retries=1` → tối đa 2 lần gọi.
- 429/500/502/503/504 được retry.
- 401/403/404 không retry.

Nếu Render trả `"keyword"` rất nhanh:

- Có thể Render thiếu `LLM_API_KEY`, `LLM_MODEL` hoặc `LLM_BASE_URL`.
- Nếu thiếu env, backend dùng keyword ngay, không có warning LLM.
- Nếu có env nhưng provider lỗi, Render Logs sẽ có:

```text
LLM classification failed; using keyword fallback:
```

Các lỗi thường gặp:

- `LLM request failed`: timeout/network/request error.
- `LLM request failed with status 401/403`: key/permission.
- `status 404`: model/base URL.
- `status 429`: quota/rate limit.
- `LLM response JSON is malformed`: response LLM không đúng JSON/schema.

## 5. Danh sách góp ý

### GET `/api/v1/feedbacks`

Trả `list[FeedbackRead]`.

Query:

```text
sort=newest
sort=priority
```

- `newest`: `created_at` giảm dần, rồi `id` giảm dần.
- `priority`: `high → medium → low`, trong cùng mức ưu tiên lấy mới nhất trước.
- Giá trị sort khác trả HTTP 422.

### GET `/api/v1/feedbacks/management`

Trả cùng cấu trúc danh sách như `/api/v1/feedbacks`, dành cho ban quản lý.

### GET `/api/v1/feedbacks/by-topic`

Query:

```text
topic=Mentor
sort=newest
```

Response:

```json
{
  "items": [],
  "count": 0
}
```

- `topic` 1–255 ký tự, không chỉ khoảng trắng.
- So khớp chính xác với `feedback.topic`.
- Chủ đề không tồn tại vẫn trả HTTP 200 với `items=[]`, `count=0`.
- `sort` giống endpoint danh sách.

### GET `/api/v1/feedbacks/owner/by-topic`

Hoạt động giống `/api/v1/feedbacks/by-topic`, dành cho owner.

## 6. Cập nhật feedback

### PATCH `/api/v1/feedbacks/{feedback_id}/topic`

Request:

```json
{
  "topic": "Mentor"
}
```

- Topic phải tồn tại trong bảng `topics`.
- Nếu feedback không tồn tại: HTTP 404, `detail="Feedback not found"`.
- Topic không tồn tại: HTTP 422, `detail="Topic does not exist"`.
- Nếu topic mới khác topic hiện tại:
  - lần sửa đầu tiên lưu topic cũ vào `original_topic`;
  - lần sửa sau không ghi đè `original_topic`.
- Gửi lại topic hiện tại không thay đổi gì.
- `topic_source` vẫn mô tả cách topic ban đầu được gán.

### PATCH `/api/v1/feedbacks/{feedback_id}/priority`

Request:

```json
{
  "priority": "high"
}
```

- `priority` chỉ nhận `high`, `medium`, `low`.
- Feedback không tồn tại: HTTP 404.
- Priority không hợp lệ: HTTP 422.
- Góp ý mới nhận priority tự động bằng `assign_priority(content)`.

## 7. Chủ đề

Schema TopicRead:

```json
{
  "id": 1,
  "name": "Cơ sở vật chất",
  "created_at": "2026-12-30T04:00:00Z"
}
```

### GET `/api/v1/topics`

Trả danh sách topic theo tên A–Z.

### POST `/api/v1/topics`

Request:

```json
{
  "name": "Mentor"
}
```

- Tên bỏ khoảng trắng đầu/cuối.
- 1–255 ký tự.
- Không được rỗng.
- Tên trùng: HTTP 409.
- Tạo thành công: HTTP 201.

### DELETE `/api/v1/topics/{topic_id}`

- Xóa thành công: HTTP 204, không có body.
- Không tồn tại: HTTP 404, `detail="Topic not found"`.

## 8. Route tương thích cũ

### GET `/api/feedbacks`

Trả `list[FeedbackRead]`, theo thời gian mới nhất trước.

### POST `/api/feedbacks`

Nhận cùng `FeedbackCreate`, tạo feedback bằng cùng service.

Response `FeedbackResponse` chỉ có:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Cơ sở vật chất",
  "created_at": "2026-12-30T04:56:06Z"
}
```

Route cũ không trả `original_topic`, `topic_source`, `priority`, `updated_at`. Frontend mới nên dùng `/api/v1`.

## 9. HTTP error

### 422 Validation Error

FastAPI trả mảng `detail`:

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "content"],
      "msg": "String should have at least 10 characters",
      "input": ""
    }
  ]
}
```

Frontend nên đọc `detail[].loc` và `detail[].msg`.

### 404

```json
{
  "detail": "Feedback not found"
}
```

hoặc:

```json
{
  "detail": "Topic not found"
}
```

### 409

```json
{
  "detail": "A topic with this name already exists"
}
```

## 10. Database

Backend hiện dùng:

- SQLite local mặc định.
- PostgreSQL/Neon qua `DATABASE_URL`.
- PostgreSQL driver chuẩn: `postgresql+psycopg`.

Bảng chính:

- `feedbacks`: feedback, topic, topic_source, priority, created_at, updated_at.
- `topics`: danh sách chủ đề.

Kiểm tra feedback mới nhất:

```sql
SELECT id, content, topic, topic_source, priority, created_at
FROM feedbacks
ORDER BY id DESC
LIMIT 10;
```

Kiểm tra topic hợp lệ:

```sql
SELECT f.id, f.topic, f.topic_source, t.name AS topic_in_topics
FROM feedbacks f
LEFT JOIN topics t ON t.name = f.topic
WHERE f.id = <ID_FEEDBACK>;
```

Kết quả mong đợi: `topic_in_topics` bằng `topic`.

## 11. Cấu hình môi trường

Backend:

```env
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://group-5-font-end.vercel.app
LLM_API_KEY=<API_KEY>
LLM_MODEL=<MODEL_NAME>
LLM_BASE_URL=<OPENAI_COMPATIBLE_BASE_URL>
```

Frontend Vercel:

```env
VITE_API_URL=https://group-5-bankend.onrender.com
```

Không commit `.env`, API key, password hoặc connection string thật.

## 12. Kiểm thử API

### Swagger

Mở:

```text
http://127.0.0.1:8000/docs
```

hoặc:

```text
https://group-5-bankend.onrender.com/docs
```

### PowerShell

```powershell
$body = @{
  content = "Máy chiếu ở phòng học bị mờ"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "https://group-5-bankend.onrender.com/api/v1/feedbacks/intern" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Kết quả mong đợi:

- HTTP 201.
- `topic` đúng chủ đề.
- `topic_source` là `llm` hoặc `keyword`.
- Database lưu cùng `topic` và `topic_source`.

Nếu response `keyword`:

1. Kiểm tra Render Environment có đủ 3 biến LLM.
2. Kiểm tra Render Logs có warning fallback.
3. Kiểm tra 401/403/404/429 hoặc timeout/network.
4. Restart/redeploy sau khi sửa environment.

## 13. Checklist tích hợp frontend

- Chỉ gửi `content`.
- Dùng URL backend Render, không gọi `/api/v1/...` trên domain Vercel.
- Coi HTTP 201 là thành công.
- Chỉ xóa form sau khi nhận response thành công.
- HTTP 422: đọc `detail[].loc` và `detail[].msg`.
- Lỗi mạng/server: giữ form và hiển thị nút thử lại.
- Không gửi tên, email, account ID hoặc dữ liệu định danh.
- Hiển thị `topic_source` chỉ để debug/admin; người dùng cuối không cần phụ thuộc vào source.
- Không giả định mọi request đều `topic_source="llm"`; `keyword` là fallback hợp lệ.
