# API

Tài liệu tương tác có tại `/docs` khi ứng dụng đang chạy.

## Các endpoint

- `GET /health`
- `GET /api/v1/feedbacks`
- `GET /api/v1/feedbacks/by-topic?topic=Mentor`
- `GET /api/v1/feedbacks/management`
- `GET /api/v1/feedbacks/owner/by-topic?topic=Mentor`
- `POST /api/v1/feedbacks`
- `POST /api/v1/feedbacks/intern`
- `PATCH /api/v1/feedbacks/{feedback_id}/topic`
- `PATCH /api/v1/feedbacks/{feedback_id}/priority`
- `GET /api/v1/topics`
- `POST /api/v1/topics`
- `DELETE /api/v1/topics/{topic_id}`

## Gửi góp ý

`POST /api/v1/feedbacks` chấp nhận hợp đồng sau:

- `content` (chuỗi, bắt buộc): 10–1.000 ký tự sau khi bỏ khoảng trắng ở đầu
  và cuối. Nội dung ngắn hơn, dài hơn hoặc chỉ có khoảng trắng bị từ chối với
  HTTP 422.

Server gán chủ đề bằng LLM đã cấu hình khi có thể; nếu không, dùng bộ phân
loại từ khóa trong `app/core/topic_keywords.json`. Cả hai phương pháp chỉ dùng
chủ đề hiện có trong database. Client không được gửi `topic` hoặc
`topic_source`. Trường không hợp đồng bị từ chối với HTTP 422.

```json
{
  "content": "Máy chiếu ở phòng học bị mờ"
}
```

Request thành công trả HTTP 201 và góp ý đã lưu:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Cơ sở vật chất",
  "created_at": "2026-12-24T09:00:00Z",
  "original_topic": null,
  "topic_source": "keyword",
  "priority": "medium",
  "updated_at": "2026-12-24T09:00:00Z"
}
```

`topic` là một trong `Cơ sở vật chất`, `Lịch học`, `Dự án`, `Mentor` hoặc
`Khác`; `Khác` được dùng khi không có từ khóa phù hợp. Góp ý mới có
`topic_source` là `keyword` khi bộ phân loại từ khóa gán chủ đề, hoặc `llm`
khi LLM phân loại thành công. Giá trị cũ `classified` vẫn được giữ để tương
thích. Dữ liệu không hợp lệ trả HTTP 422 với mảng `detail` chuẩn của FastAPI,
bao gồm vị trí trường và thông báo kiểm tra.
`POST /api/v1/feedbacks/intern` chấp nhận và trả cùng payload.

## Kết quả nghiệm thu API

Tích hợp tạo góp ý đã được nghiệm thu ở cấp code và API:

- `POST /api/v1/feedbacks` và `POST /api/v1/feedbacks/intern` cùng gọi feedback
  service.
- Feedback service đọc chủ đề từ database và gọi `classification_service`.
- `classification_service` thử LLM đã cấu hình trước. Nếu LLM chưa cấu hình,
  hoặc phát sinh `LLMError`, service fallback sang phân loại từ khóa.
- Chủ đề và nguồn được chọn được truyền tới `FeedbackRepository.create`.
- Repository lưu `topic` và `topic_source`; response API chứa cả hai giá trị.
- API từ chối client tự gửi `topic` hoặc `topic_source` với HTTP 422.
- Test tạo API, LLM thành công, fallback LLM, phân loại từ khóa và nguồn đã
  lưu đều đạt.

Nghiệm thu LLM live hiện bị giới hạn bởi quota Gemini. Một request
chat-completion live trực tiếp trả HTTP 429, nên kết quả live hiện dùng
fallback từ khóa và trả `topic_source: "keyword"`. Điều này xác nhận luồng
fallback nhưng chưa xác nhận kết quả live `topic_source: "llm"`.

Khi Gemini có quota trở lại:

1. Khởi động lại tiến trình Uvicorn để nạp môi trường hiện tại.
2. Gửi một góp ý mới qua `POST /api/v1/feedbacks/intern`.
3. Xác nhận response chứa `topic_source: "llm"`.
4. Gọi `GET /api/v1/feedbacks/management` và xác nhận `topic_source` đã lưu
   cũng là `"llm"`.

Trước khi lần kiểm tra live này đạt, kết quả được nghiệm thu là:

- Tích hợp API và lưu database: đạt.
- Fallback từ khóa: đạt.
- Phân loại Gemini live: chưa đạt vì quota đã hết.

`GET /api/v1/feedbacks` trả góp ý đã lưu theo thứ tự mới nhất trước;
`GET /api/v1/feedbacks/management` trả cùng danh sách.

`GET /api/v1/feedbacks/by-topic` yêu cầu query `topic` có 1–255 ký tự không
chỉ là khoảng trắng. Endpoint trả các góp ý có chủ đề khớp chính xác với giá trị
được gửi cùng tổng số kết quả:

```json
{
  "items": [],
  "count": 0
}
```

Chủ đề không tồn tại trả HTTP 200 với `items` rỗng và `count` là `0`. Endpoint
góp ý không lọc hiện có vẫn giữ nguyên cấu trúc response.

`GET /api/v1/feedbacks/owner/by-topic` hoạt động cùng cách.

## Cập nhật chủ đề góp ý

`PATCH /api/v1/feedbacks/{feedback_id}/topic` cho phép ban quản lý sửa chủ đề
không đúng:

```json
{
  "topic": "Mentor"
}
```

Endpoint trả HTTP 200 với góp ý đã cập nhật:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Mentor",
  "created_at": "2026-12-24T09:00:00Z",
  "original_topic": "Cơ sở vật chất",
  "topic_source": "keyword",
  "priority": "medium",
  "updated_at": "2026-12-28T03:00:00Z"
}
```

- `original_topic` là chủ đề trước lần sửa đầu tiên. Giá trị là `null` cho đến
  khi chủ đề thay đổi; các lần sửa sau không ghi đè giá trị này.
- `topic_source` vẫn mô tả cách chủ đề ban đầu được gán.
- Gửi lại chủ đề hiện tại không làm thay đổi gì.
- Khi góp ý được đổi về chủ đề cũ, `original_topic` bằng `topic`. Chỉ xem là
  đã sửa khi `original_topic` không phải `null` và khác `topic`.
- HTTP 404: góp ý không tồn tại (`detail` là `"Feedback not found"`).
- HTTP 422: `detail` là `"Topic does not exist"` khi chủ đề không có trong
  `GET /api/v1/topics`, hoặc mảng `detail` chuẩn của FastAPI khi `topic` bị
  thiếu, rỗng hoặc body có trường không hợp lệ.

## Cập nhật mức ưu tiên góp ý

`PATCH /api/v1/feedbacks/{feedback_id}/priority` cho phép ban quản lý cập nhật
mức ưu tiên (`high`, `medium` hoặc `low`):

```json
{
  "priority": "high"
}
```

- Trả HTTP 200 với góp ý đã cập nhật (`priority` được thay đổi).
- HTTP 404: góp ý không tồn tại (`detail` là `"Feedback not found"`).
- HTTP 422: `priority` không hợp lệ hoặc body có trường không hợp lệ.

Lưu ý: ở các endpoint danh sách (`GET /api/v1/feedbacks`,
`GET /api/v1/feedbacks/management`, `GET /api/v1/feedbacks/by-topic`,
`GET /api/v1/feedbacks/owner/by-topic`), dùng query `sort=priority` để sắp xếp
`high → medium → low`, trong cùng mức ưu tiên lấy mới nhất trước. Mặc định là
`sort=newest`. Dùng `sort=priority_asc` để sắp xếp `low → medium → high`;
cùng mức vẫn theo `created_at DESC, id DESC` (không đảo thời gian).
Cả hai chiều đều kết hợp được với bộ lọc chủ đề. Giá trị không hợp lệ trả HTTP 422.

Góp ý mới nhận `priority` tự động qua `assign_priority(content)` (`high`, `low`
hoặc mặc định `medium`).

## Chủ đề

- `GET /api/v1/topics` trả chủ đề đã lưu theo thứ tự tên A–Z.
- `POST /api/v1/topics` nhận `{"name": "Mentor"}` và trả HTTP 201 cùng chủ đề
  mới tạo. Tên được bỏ khoảng trắng đầu/cuối, phải có 1–255 ký tự và không
  trùng. Tên rỗng hoặc quá dài trả HTTP 422; tên trùng trả HTTP 409.
- `DELETE /api/v1/topics/{topic_id}` trả HTTP 204 hoặc HTTP 404 khi chủ đề
  không tồn tại.

Các endpoint tương thích `GET /api/feedbacks` và `POST /api/feedbacks` cung cấp
cùng danh sách mới nhất trước và payload tạo góp ý như `/api/v1/feedbacks`.
Response `POST /api/feedbacks` bỏ `original_topic`, `topic_source` và
`updated_at`.

## Danh sách kiểm tra tích hợp frontend

1. Chỉ gửi `content`. API gán `topic` và `topic_source`.
2. Coi HTTP 201 là thành công và chỉ xóa form sau khi nhận response.
3. Với HTTP 422, đọc `detail`; mỗi phần tử cung cấp `loc` và `msg` để hiển thị
   lỗi theo trường. Giữ nội dung đã nhập để người dùng sửa hoặc thử lại.
4. Với lỗi mạng hoặc server, hiển thị thông báo thử lại và giữ nguyên form.
5. Không gửi tên, email, account ID hoặc trường định danh khác trong request.
   Bảng feedback hiện không lưu định danh người gửi.

API tạo góp ý → Feedback Service → Classification Service
                                  ├─ LLM thành công → source="llm"
                                  └─ LLM lỗi/chưa cấu hình → Keyword → source="keyword"
                → Feedback Repository lưu topic + topic_source
                → trả FeedbackRead về frontend
