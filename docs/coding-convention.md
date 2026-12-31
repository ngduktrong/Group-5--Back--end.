# Coding Convention — Nhóm 5: Hộp góp ý thực tập

Dự án: Hộp góp ý thực tập (CodeGym InternHub x Phenikaa University)  
Repository hiện tại: backend FastAPI của Group 5  
Công nghệ hiện có: Python, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL/Neon hoặc SQLite local, LLM API, pytest  
Phiên bản tài liệu: 1.1

## 1. Mục đích và phạm vi

Tài liệu này thống nhất cách viết code, đặt tên, tổ chức thư mục và quy trình làm việc của nhóm để code dễ đọc, dễ review và ít xung đột.

Repository hiện tại chỉ chứa backend. Quy tắc backend áp dụng trực tiếp cho repo này. Quy tắc React/TypeScript ở phần 7 áp dụng khi frontend được phát triển trong repository riêng hoặc được thêm vào dự án; không được hiểu là frontend hiện đã có trong repo backend.

Nguyên tắc chung:

- Code viết cho người đọc: rõ ràng quan trọng hơn ngắn gọn.
- Mỗi hàm/component làm một việc.
- Tên biến, hàm, file viết bằng tiếng Anh; comment và tài liệu có thể viết tiếng Việt.
- Không commit secret, API key, mật khẩu database hoặc connection string thực.
- Mọi thay đổi vào `main`/`develop` đều qua Pull Request và có ít nhất một người review.
- Khi thay đổi API, schema hoặc migration, thông báo người phụ trách frontend/database và cập nhật tài liệu liên quan.

## 2. Cấu trúc repository hiện tại

```text
Group-5---Bankend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── feedbacks.py
│   │       └── topics.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── topic_keywords.json
│   ├── db/
│   │   ├── base.py
│   │   ├── seed.py
│   │   └── session.py
│   ├── llm/
│   │   ├── classification.py
│   │   ├── client.py
│   │   ├── parser.py
│   │   └── prompt.py
│   ├── models/
│   │   ├── feedback.py
│   │   └── topic.py
│   ├── repositories/
│   │   ├── feedback_repository.py
│   │   └── topic_repository.py
│   ├── routers/
│   │   └── feedback.py
│   ├── schemas/
│   │   ├── feedback.py
│   │   └── topic.py
│   ├── services/
│   │   ├── classification_service.py
│   │   ├── feedback_service.py
│   │   ├── keyword_classifier.py
│   │   ├── priority_classifier.py
│   │   ├── topic_classifier.py
│   │   └── topic_service.py
│   └── main.py
├── docs/
│   ├── api.md
│   ├── coding-convention.md
│   ├── huong-dan-gan-nhan.md
│   ├── priority-design.md
│   ├── quy-uoc-lam-viec-nhom.md
│   └── tieu-chi-danh-gia-danh-sach-chu-de.md
├── migrations/
│   ├── env.py
│   └── versions/
├── tests/
│   ├── data/
│   │   └── eval_200.csv
│   ├── test_api.py
│   ├── test_feedback_list.py
│   ├── test_llm_classification.py
│   └── các test nghiệp vụ khác
├── .env.example
├── alembic.ini
├── requirements.txt
└── README.md
```

`app/api/v1` là đường dẫn API phiên bản mới. `app/routers/feedback.py` là route tương thích cũ `/api/feedbacks`; chỉ giữ khi vẫn cần cho tích hợp hiện tại.

Frontend React hiện chưa nằm trong repository này. Nếu frontend được tách repo, cấu trúc mục tiêu có thể dùng:

```text
frontend/
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   ├── styles/
│   └── main.tsx
├── tests/
├── package.json
├── vite.config.ts
└── tsconfig.json
```

## 3. Git workflow

### 3.1 Nhánh

- `main`: bản ổn định, dùng để demo/phát hành. Không push trực tiếp.
- `develop`: nhánh tích hợp của sprint hiện tại.
- Nhánh làm việc tách từ `develop`.
- Tên nhánh theo mẫu `feature/<mã>-<mô-tả-ngắn>`, `fix/<mã>-<mô-tả-ngắn>`, `docs/<mã>-<mô-tả-ngắn>` hoặc `chore/<mã>-<mô-tả-ngắn>`.
- Nếu không có mã issue/task, bỏ phần mã và dùng `feature/<mô-tả-ngắn>`.
- Ví dụ hiện có: `feature/N5-23-gui-gop-y`, `feature/NCL-02-CN-002/llm-classification-service`.

### 3.2 Commit message

Dùng Conventional Commits, viết ở thì mệnh lệnh, tối đa khoảng 72 ký tự ở dòng đầu:

```text
<type>(<scope>): <mô tả ngắn>
```

Ví dụ:

```text
feat(feedback): add anonymous feedback submit endpoint
fix(llm): handle timeout when calling LLM API
docs: update API usage in README
```

Các type: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`.

### 3.3 Pull Request

- Một PR giải quyết một việc, nên nhỏ gọn.
- Tiêu đề theo commit convention; mô tả nêu làm gì, vì sao và cách kiểm tra.
- Với thay đổi API/database, mô tả thêm ảnh hưởng tới frontend, migration và dữ liệu hiện có.
- Phải qua review và CI/lệnh kiểm tra cần thiết xanh trước khi merge.
- Merge bằng Squash and merge; xóa nhánh sau khi merge.

## 4. Backend — Python / FastAPI

### 4.1 Phong cách code

- Tuân theo PEP 8; dùng 4 spaces, không dùng tab.
- Dùng Ruff/Black nếu nhóm đã cấu hình trong repo; nếu chưa, giữ style hiện có và không tự thêm công cụ lớn vào task nhỏ.
- Độ dài dòng mục tiêu tối đa 100 ký tự.
- Bắt buộc type hints cho tham số và giá trị trả về của hàm mới.
- Import theo thứ tự: thư viện chuẩn, thư viện bên thứ ba, module nội bộ.
- Dùng f-string; không dùng `print` để debug, dùng `logging`.
- Không catch exception rộng hoặc im lặng. Lỗi phải được ném/ghi log/xử lý rõ ràng.

### 4.2 Quy tắc đặt tên

| Đối tượng | Quy tắc | Ví dụ |
|---|---|---|
| Biến, hàm | `snake_case` | `create_feedback`, `topic_id` |
| Class, Pydantic schema | `PascalCase` | `FeedbackCreate`, `TopicRead` |
| Hằng số | `UPPER_SNAKE_CASE` | `MAX_FEEDBACK_LENGTH` |
| File, module | `snake_case` | `feedback_service.py` |
| Biến private | tiền tố `_` | `_build_prompt` |
| Schema dữ liệu vào | hậu tố `Create`/`Update` | `FeedbackCreate`, `FeedbackTopicUpdate` |
| Schema dữ liệu ra | hậu tố `Read`/`Out` | `FeedbackRead`, `TopicRead` |

### 4.3 Phân tầng

- `app/api/v1`: router phiên bản mới; nhận request, validate Pydantic, gọi service và trả response.
- `app/routers`: route tương thích cũ; không thêm nghiệp vụ mới tại đây.
- `app/services`: nghiệp vụ, phân loại chủ đề, tính ưu tiên và điều phối repository.
- `app/repositories`: truy vấn/cập nhật dữ liệu bằng SQLAlchemy.
- `app/models`: model SQLAlchemy.
- `app/schemas`: Pydantic request/response.
- `app/llm`: client, prompt, parser và logic gọi LLM.
- Router không viết SQL hoặc nghiệp vụ phức tạp.
- Dùng dependency injection `Depends(get_db)` cho session database.

### 4.4 Thiết kế API

- API phiên bản mới dùng tiền tố `/api/v1`; route tương thích cũ chỉ giữ khi còn cần.
- Tài nguyên là danh từ số nhiều, chữ thường: `/api/v1/feedbacks`, `/api/v1/topics`.
- Dùng đúng HTTP method và mã trạng thái:
  - `200`: đọc/cập nhật thành công.
  - `201`: tạo thành công.
  - `204`: xóa thành công không response body.
  - `404`: không tồn tại.
  - `409`: xung đột dữ liệu.
  - `422`: dữ liệu request không hợp lệ.
- Endpoint danh sách hiện có trả toàn bộ theo thời gian mới nhất hoặc theo mức ưu tiên; nếu thêm phân trang, dùng `page`/`page_size` và cập nhật contract.
- FastAPI validation errors giữ cấu trúc `detail` chuẩn. Với lỗi nghiệp vụ có thể dùng `HTTPException(detail=...)`.
- Thời gian dùng ISO 8601, lưu UTC. SQLAlchemy model hiện dùng `DateTime(timezone=True)`.

### 4.5 Cấu hình và bảo mật

- Cấu hình đọc từ biến môi trường qua `pydantic-settings`.
- `.env.example` cung cấp tên biến, không chứa secret thật.
- Không commit `.env`, API key, password hoặc connection string thực.
- Database local mặc định là SQLite `sqlite:///./feedback.db`; PostgreSQL/Neon dùng `DATABASE_URL` với driver `postgresql+psycopg`.
- Góp ý ẩn danh: không lưu IP, tên, email hoặc thông tin định danh người gửi.
- Không ghi nội dung góp ý kèm thông tin định danh vào log.
- Làm sạch dữ liệu đầu vào; dùng ORM/parameterization, tuyệt đối không nối chuỗi SQL.

## 5. Tích hợp LLM API

- Logic LLM nằm trong `app/llm/`; service gọi qua interface/service rõ ràng để dễ thay provider.
- Prompt lưu riêng trong `app/llm/prompt.py` hoặc file prompt riêng, có phiên bản khi thay đổi đáng kể.
- Danh sách chủ đề lấy từ database; chủ đề `Khác` phải tồn tại để làm fallback.
- LLM trả JSON theo schema; parse và validate bằng Pydantic hoặc parser rõ ràng.
- Chủ đề LLM ngoài danh sách hợp lệ được ánh xạ về `Khác`.
- Khi LLM chưa cấu hình hoặc lỗi, fallback sang phân loại từ khóa để góp ý vẫn được lưu.
- `topic_source` lưu nguồn gán chủ đề: `llm`, `keyword`, `manual` hoặc giá trị tương thích cũ `classified`.
- API key chỉ lấy từ biến môi trường; không gửi thông tin định danh sang LLM.
- Nội dung gửi LLM phải che email/số điện thoại theo logic hiện có trong `app/llm/classification.py`.
- Dữ liệu đánh giá `tests/data/eval_200.csv` được dùng để đo kết quả phân loại; khi thay đổi prompt/classifier, chạy lại đánh giá phù hợp.
- Unit test mock LLM client; không gọi API thật.

## 6. Cơ sở dữ liệu — SQLite local / PostgreSQL

- Tên bảng, cột dùng `snake_case`; bảng số nhiều (`feedbacks`, `topics`).
- Khóa chính `id`; khóa ngoại `<bảng_số_ít>_id`.
- Mỗi bảng có `created_at`, `updated_at` khi nghiệp vụ cần theo dõi thay đổi.
- SQLite dùng cho local development nhanh; PostgreSQL/Neon là cấu hình chung khi nhóm cần database dùng chung.
- Mọi thay đổi schema thực hiện bằng migration Alembic, không sửa tay DB.
- Migration có `upgrade` và `downgrade`, message rõ ràng.
- Seed tách riêng trong `app/db/seed.py`, không trộn vào migration.
- Index thêm cho cột thường lọc/sắp xếp (`topic`, `priority`, `created_at`).
- Không sửa migration đã áp dụng vào shared database; tạo migration mới để thay đổi.

## 7. Frontend — React / TypeScript

Phần này là quy tắc mục tiêu cho frontend; repository hiện tại chưa chứa frontend React.

### 7.1 Phong cách code

- Dùng TypeScript, function component và hooks; không dùng class component.
- Dùng ESLint và Prettier; cấu hình chung trong repo frontend.
- Không dùng `any`; khai báo type/interface cho props và dữ liệu API.
- Dùng 2 spaces, dấu nháy đơn và dấu chấm phẩy theo cấu hình đã chốt.

### 7.2 Quy tắc đặt tên

| Đối tượng | Quy tắc | Ví dụ |
|---|---|---|
| Component, file component | `PascalCase` | `FeedbackForm.tsx` |
| Hook | camelCase, bắt đầu `use` | `useFeedbacks.ts` |
| Biến, hàm | camelCase | `handleSubmit`, `topicList` |
| Hằng số | `UPPER_SNAKE_CASE` | `API_BASE_URL` |
| Hàm xử lý sự kiện | tiền tố `handle` | `handleTopicChange` |
| Prop callback | tiền tố `on` | `onSubmit` |
| File CSS module | cùng tên component | `FeedbackForm.module.css` |

### 7.3 Tổ chức và nguyên tắc

- Mỗi component một file; tách nhỏ khi phức tạp.
- Gọi API qua `services/`; component không gọi `fetch` trực tiếp.
- Base URL và xử lý lỗi API cấu hình tại một nơi.
- Quản lý state ở mức thấp nhất cần thiết; dùng Context chỉ khi nhiều nơi dùng chung.
- Luôn xử lý trạng thái đang tải, lỗi và dữ liệu rỗng.
- Danh sách render phải có `key` ổn định, dùng `id`; không dùng index.
- Form validate phía client nhưng không thay thế validate server.
- Không để API key/secret trong frontend.
- Biến môi trường công khai dùng tiền tố `VITE_` hoặc `REACT_APP_` theo framework đã chốt.
- Dùng thẻ ngữ nghĩa, label cho input, alt cho ảnh.

## 8. Comment và tài liệu

- Comment giải thích “vì sao”, không lặp lại “làm gì” mà code đã nói rõ.
- Hàm public có docstring Python hoặc JSDoc TypeScript khi logic không hiển nhiên.
- Dùng `TODO(tên): nội dung` cho việc cần làm sau, kèm issue nếu có.
- FastAPI tự sinh tài liệu tại `/docs`; mô tả endpoint bằng `summary`, `description`, `response_model`.
- `README.md` có giới thiệu, cách cài đặt/chạy backend, biến môi trường và cách chạy test.
- `docs/api.md` phải khớp route/schema/validation/response hiện tại.

## 9. Kiểm thử

- Backend dùng pytest/PostMan.
- Test endpoint chính: gửi góp ý, danh sách, lọc chủ đề, cập nhật chủ đề/ưu tiên, CRUD topic và xử lý lỗi LLM.
- Test service/repository cho logic nghiệp vụ và DB.
- Unit test LLM mock client; không gọi API thật.
- Tên test mô tả hành vi: `test_submit_feedback_returns_201`, `test_llm_error_falls_back_to_keyword`.
- Mục tiêu độ phủ tham khảo: từ 60% cho nghiệp vụ cốt lõi.
- Bug sửa xong phải kèm test tái hiện nếu khả thi.
- Frontend khi có repo: dùng Vitest/Jest và React Testing Library cho form, danh sách và service API.

## 10. Checklist review Pull Request

- ☐ Code chạy được; test/lint cần thiết xanh.
- ☐ Tuân theo quy tắc đặt tên và cấu trúc trong tài liệu này.
- ☐ Không có secret, print debug hoặc code bị comment thừa.
- ☐ Có xử lý lỗi và trường hợp biên.
- ☐ Không làm lộ thông tin định danh người gửi góp ý ẩn danh.
- ☐ Có test cho logic mới.
- ☐ Migration có `upgrade`/`downgrade` và không sửa migration đã áp dụng.
- ☐ Cập nhật README/docs/API nếu thay đổi cách chạy, API hoặc schema.
- ☐ Với thay đổi LLM, kiểm tra fallback từ khóa và dữ liệu đánh giá phù hợp.

## 11. Definition of Done

1. Đáp ứng tiêu chí chấp nhận của task.
2. Đã tự test và có test tự động cần thiết.
3. Đã qua review và merge vào `develop`.
4. Chạy được trên môi trường dev/staging chung nếu task cần môi trường chung.
5. Tài liệu liên quan đã cập nhật.

## 12. Ngoài phạm vi đợt 1

Theo định hướng dự án, đợt 1 chưa làm:

- Đăng nhập/authentication.
- Gửi email/thông báo.
- Trả lời góp ý.
- Tự huấn luyện mô hình.

Không thêm code chuẩn bị sẵn cho các phần này; tránh over-engineering.
