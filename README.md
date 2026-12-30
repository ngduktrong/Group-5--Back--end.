# Group 5 Backend

FastAPI backend for feedback and topic management.

## API theo giao diện vai trò

- **Thực tập sinh:** `POST /api/v1/feedbacks/intern` với body
  `{"content":"Nội dung góp ý"}`. Backend tự phân loại chủ đề bằng LLM nếu
  được cấu hình, nếu không thì dùng từ khóa; nguồn được lưu là `llm` hoặc
  `keyword`.
- **Ban quản lý:** `GET /api/v1/feedbacks/management` trả tất cả góp ý theo
  thời gian mới nhất trước, kèm chủ đề và thời gian tạo/cập nhật.
- **Owner:** `GET /api/v1/feedbacks/owner/by-topic?topic=<chủ đề>` trả góp ý
  thuộc chủ đề người dùng chọn.

Các route chung `POST /api/v1/feedbacks`, `GET /api/v1/feedbacks` và
`GET /api/v1/feedbacks/by-topic` vẫn dùng được. Các route tương thích cũ
`POST /api/feedbacks` và `GET /api/feedbacks` cũng được giữ lại. Frontend nên
đặt `VITE_API_URL` là origin backend và gọi đúng role route ở trên.

## Luồng hoạt động backend

### Gửi và phân loại góp ý

1. FastAPI nhận request tại `POST /api/v1/feedbacks/intern` hoặc
   `POST /api/v1/feedbacks`. Dependency `get_db` mở một SQLAlchemy session
   cho request và đóng session sau khi xử lý.
2. Schema `InternFeedbackCreate` hoặc `FeedbackCreate` chuẩn hóa nội dung,
   loại bỏ khoảng trắng ở đầu/cuối, yêu cầu 10–1000 ký tự và từ chối các
   trường ngoài hợp đồng. Client chỉ gửi `content`; không được tự gán `topic`
   hoặc `topic_source`.
3. Service lấy danh sách chủ đề từ database. Chủ đề `Khác` phải tồn tại để
   làm phương án dự phòng; nếu thiếu, service từ chối tạo góp ý.
4. Nếu `LLM_API_KEY`, `LLM_MODEL` và `LLM_BASE_URL` đều được cấu hình, backend
   gửi nội dung cùng danh sách chủ đề đến LLM. Prompt yêu cầu chọn đúng một
   chủ đề trong danh sách. Chủ đề không hợp lệ được đổi thành `Khác`.
5. Nếu LLM chưa cấu hình hoặc phát sinh lỗi gọi/đọc kết quả, backend phân loại
   bằng từ khóa. Bộ phân loại chuẩn hóa Unicode, so khớp từ khóa của các chủ
   đề; khi không tìm thấy kết quả phù hợp, chủ đề là `Khác`.
6. Repository lưu nội dung, chủ đề, nguồn (`llm` hoặc `keyword`) và thời gian
   vào bảng `feedbacks`, sau đó commit và trả bản ghi mới. Mức ưu tiên mặc
   định là `medium`.

<!-- mermaid-checked: every participant uses `participant Id as "Label"`, no \n in aliases/messages/notes, every alt/opt/loop closed by end, no `:` inside any alias -->
```mermaid
sequenceDiagram
    participant Intern as "Thuc tap sinh"
    participant API as "FastAPI"
    participant Service as "Feedback Service"
    participant TopicRepo as "Topic Repository"
    participant LLM as "LLM Provider"
    participant Keyword as "Keyword Classifier"
    participant FeedbackRepo as "Feedback Repository"
    participant DB as "Database"

    Intern->>API: Gui noi dung gop y
    API->>Service: Validate va tao feedback
    Service->>TopicRepo: Lay danh sach chu de
    TopicRepo->>DB: Doc chu de
    DB-->>TopicRepo: Danh sach chu de
    TopicRepo-->>Service: Danh sach co Khac
    alt LLM duoc cau hinh
        Service->>LLM: Phan loai theo danh sach chu de
        alt LLM tra ket qua hop le
            LLM-->>Service: Chu de va confidence
        else LLM loi hoac ket qua khong hop le
            LLM-->>Service: Loi phan loai
            Service->>Keyword: Phan loai du phong
            Keyword-->>Service: Chu de hoac Khac
        end
    else LLM chua duoc cau hinh
        Service->>Keyword: Phan loai bang tu khoa
        Keyword-->>Service: Chu de hoac Khac
    end
    Service->>FeedbackRepo: Luu noi dung va chu de
    FeedbackRepo->>DB: Insert feedback va commit
    DB-->>FeedbackRepo: Ban ghi da luu
    FeedbackRepo-->>Service: Feedback da tao
    Service-->>API: Du lieu response
    API-->>Intern: Tra feedback da phan loai
```

### Đọc và quản lý góp ý

- Ban quản lý lấy danh sách qua `GET /api/v1/feedbacks/management`. Owner lọc
  qua `GET /api/v1/feedbacks/owner/by-topic?topic=...`. Các truy vấn danh sách
  hiện sắp xếp theo `created_at` giảm dần, rồi `id` giảm dần.
- Quản lý sửa chủ đề qua `PATCH /api/v1/feedbacks/{feedback_id}/topic`.
  Chủ đề mới phải tồn tại. Lần sửa đầu tiên lưu chủ đề trước đó vào
  `original_topic`; các lần sửa tiếp theo không ghi đè giá trị ban đầu.
- Quản lý sửa mức ưu tiên qua `PATCH /api/v1/feedbacks/{feedback_id}/priority`;
  giá trị hợp lệ là `high`, `medium` hoặc `low`.
- Chủ đề được tạo/liệt kê/xóa qua `POST`, `GET`, `DELETE /api/v1/topics`.
  Tên chủ đề trùng bị từ chối.
- Với ID feedback không tồn tại, các API cập nhật trả `404`. Dữ liệu request
  không hợp lệ hoặc chủ đề không tồn tại khi sửa trả `422`.

## Requirements

- Python 3.11+
- SQLite (mặc định, không cần cài database server)
- PostgreSQL (tùy chọn khi nhóm đã có database server dùng chung)
- Git

## 1. Clone and switch to the target branch

```powershell
git clone https://github.com/ngduktrong/Group-5---Bankend.git
cd Group-5---Bankend
git fetch --all --prune
git switch develop
git pull --ff-only origin develop
```

To work on an existing remote feature branch:

```powershell
git switch -c <feature-branch> --track origin/<feature-branch>
```

List available remote branches:

```powershell
git branch -r
```

## 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Configure environment variables

Create the local `.env` file:

```powershell
Copy-Item .env.example .env
```

For local development with a shared Neon database, set `DATABASE_URL` in the
backend `.env` to the Neon connection string supplied by the team. The URL
should use the `postgresql+psycopg` SQLAlchemy driver:

```env
DATABASE_URL=postgresql+psycopg://<USER>:<PASSWORD>@<HOST>/<DATABASE>?sslmode=require
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174
LLM_API_KEY=
LLM_MODEL=
```

Do not commit `.env` or real credentials. Neon connection strings from chat or
screenshots should be considered exposed and the database password should be
rotated.

For fully local PostgreSQL instead:

```env
DATABASE_URL=postgresql+psycopg://postgres:<POSTGRES_PASSWORD>@localhost:5432/feedback
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174
LLM_API_KEY=
LLM_MODEL=
```

`VITE_API_URL` is a frontend environment variable, not a backend variable. In the React repository, set:

```env
VITE_API_URL=http://127.0.0.1:8000
```

If the URL contains a password with reserved characters, percent-encode them (`@` -> `%40`, `#` -> `%23`, `/` -> `%2F`, `:` -> `%3A`, `%` -> `%25`).

## 4. Database

The standard team configuration uses PostgreSQL/Neon or local PostgreSQL.
When using local PostgreSQL, create the `feedback` database:

```powershell
psql -U postgres -c "CREATE DATABASE feedback;"
```

If the database already exists, ignore the duplicate-database error.

Verify the effective database driver:

```powershell
python -c "from app.core.config import settings; from sqlalchemy.engine import make_url; print(make_url(settings.DATABASE_URL).drivername)"
```

For PostgreSQL/Neon the expected result is:

```text
postgresql+psycopg
```

SQLite is not the standard shared configuration for this PostgreSQL-oriented
project; use PostgreSQL/Neon for consistent migrations and data.

Nếu biến môi trường của phiên PowerShell đang ghi đè `.env`, xóa biến đó:

PowerShell:

```powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
```

CMD:

```bat
set DATABASE_URL=
```

## 5. Run migrations

```powershell
python -m alembic upgrade head
python -m alembic current
```

Với SQLite, migration tạo file `feedback.db` tự động. Với PostgreSQL, server
phải chạy và database phải được tạo trước.

Expected `alembic current` output includes the current head, for example:

```text
20261228_0001 (head)
```

## 6. Start the API

```powershell
python -m uvicorn app.main:app --reload
```

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI: `http://127.0.0.1:8000/openapi.json`
- Health: `http://127.0.0.1:8000/health`

## 7. Verify

```powershell
curl.exe http://127.0.0.1:8000/health
python -m pytest -q
```

Run these commands from the backend repository root after activating `.venv`.
The backend `.env` configures the database and CORS; put `VITE_API_URL` in the
frontend repository's `.env`, not here.

From Swagger, create feedback with only request fields:

```json
{
  "content": "API check feedback"
}
```

Do not send `id`, `created_at`, or `updated_at` in the request body; those fields belong to the response.

## CORS

The backend allows the local React development origins and
`https://feedback-frontend.vercel.app` by default. Set `CORS_ORIGINS` in the
backend deployment environment to a comma-separated list of the exact frontend
origins, for example:

```env
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://feedback-frontend.vercel.app
```

Use the frontend URL as an origin (scheme and host, with a port only when
needed). Do not put the backend Render URL in `allow_origins`.

## Quy tắc phân loại mức độ ưu tiên (SCRUM-16 / NCL-02-CN-003)

> **Trạng thái triển khai:** Các quy tắc dưới đây là yêu cầu nghiệp vụ mục tiêu.
> Hiện backend chưa tự phân loại mức ưu tiên từ nội dung: góp ý mới mặc định là
> `medium`, quản lý có thể đổi mức qua API. Danh sách hiện sắp xếp theo thời gian
> mới nhất trước, chưa ưu tiên `high` trước `medium` và `low`.

Mức ưu tiên là luồng nghiệp vụ riêng, không dùng hàm phân loại chủ đề
`classify(text)`.

### 1. Định nghĩa 3 mức ưu tiên

| Giá trị kỹ thuật (`priority`) | Nhãn hiển thị | Trọng số sắp xếp | Định nghĩa | Ví dụ |
|---|---|---|---|---|
| `high` | Cao | 1 (trước nhất) | Vấn đề khẩn cấp, ảnh hưởng trực tiếp đến an toàn, hạ tầng thiết yếu hỏng hoàn toàn, lỗi nghiêm trọng chặn tiến độ hoặc vi phạm thời hạn cần xử lý ngay. | "Mất điện/mạng toàn phòng lab từ sáng, cả nhóm không làm việc được."; "Phòng thực tập bị rò nước gần ổ điện rất nguy hiểm."; "API nộp báo cáo bị lỗi 500 liên tục, sắp đến hạn demo." |
| `medium` | Trung bình | 2 | Bất tiện ảnh hưởng một phần hiệu suất, lịch học, quy trình phối hợp hoặc tài liệu dự án nhưng vẫn có cách xử lý tạm; cần giải quyết trong sprint. | "Điều hòa phòng buổi chiều hơi nóng."; "Lịch họp đồng bộ buổi sáng đôi khi trùng giờ học trên trường."; "Tài liệu API cần ghi rõ hơn mã lỗi trả về." |
| `low` | Thấp | 3 (cuối cùng) | Đề xuất cải tiến, góp ý mang tính bổ sung, hoạt động giao lưu hoặc nhận xét tích cực không gây gián đoạn. | "Đề xuất mở thêm kênh chia sẻ tài liệu tự học."; "Mong có thêm buổi giao lưu giữa các nhóm thực tập."; "Mentor giải thích quy trình làm việc rất dễ hiểu." |

### 2. Quy tắc xác định mặc định

- Từ khóa/tín hiệu khẩn cấp (`khẩn`, `gấp`, `mất điện`, `mất mạng`, `rò nước`, `nguy hiểm`, `cháy`, `sập`, `lỗi 500`, `không thể`, `chặn tiến độ`, `hỏng hoàn toàn`, ...) → `high`.
- Từ khóa/tín hiệu đề xuất hoặc khen ngợi (`đề xuất`, `nên có thêm`, `giao lưu`, `tốt`, `rất dễ hiểu`, `cảm ơn`, `khen`, `hữu ích`, ...) → `low`.
- Các trường hợp còn lại (hoặc không rõ ràng) → mặc định `medium`.
- Quy tắc sắp xếp danh sách: ưu tiên từ `high` → `medium` → `low`; cùng mức ưu tiên thì sắp xếp góp ý mới nhất trước (`created_at DESC`, `id DESC`).
- Quy tắc hiển thị giao diện: luôn hiển thị **chữ hoặc biểu tượng** kèm màu sắc (ví dụ: Cao / Trung bình / Thấp), không chỉ dùng màu.
- Lưu ý phối hợp: giá trị `high` | `medium` | `low` sẽ được dùng thống nhất cho thiết kế Database/Migration (`16.2`, `16.3`) và API (`16.4`, `16.5`).


# Quy ước làm việc nhóm 

> Tài liệu dùng để thống nhất cách phối hợp và phát triển dự án . 

## 1. Thành viên và phân công công việc

| Thành viên | Vai trò phụ trách | Công việc chính | Backup/Phối hợp |
|---|---|---|---|
| `[Nguyễn Đức Trọng]` | Điều phối / Backend | Theo dõi tiến độ, thống nhất API và review tích hợp | `[Hà Đức Thắng - Quân - Phong - Trang ]` |
| `[Nguyễn Đức Trọng ]` | API / nghiệp vụ | Router, service, schema và xử lý góp ý/chủ đề | `[Hà Đức Thắng]` |
| `[Nguyễn Đức Trọng ]` | Database | Model, repository, migration Alembic và seed dữ liệu | `[Đào Thu Trang]` |
| `[Đào Thu Trang]` | Kiểm thử / tài liệu | Test API, dữ liệu đánh giá, hướng dẫn chạy và API docs | `[Nguyễn Anh Quân ]` |
| `[Nguyễn Đức Trọng ]` | Tích hợp / vận hành | Cấu hình môi trường, CORS, hỗ trợ tích hợp frontend và rà soát triển khai | `[Hà Đức Thắng - Phong - Quân ]` |

### Nguyên tắc phân công

- Mỗi đầu việc có một người chịu trách nhiệm chính và đầu ra kiểm tra được.
- Năm vai trò trên là gợi ý phân chia; nhóm có thể đổi người phụ trách theo năng lực và khối lượng thực tế, nhưng cần ghi rõ người chịu trách nhiệm cho từng đầu việc.
- Người phụ trách cập nhật trạng thái trên công cụ quản lý công việc của nhóm và báo sớm khi có vướng mắc.
- Thay đổi API, schema hoặc migration cần thông báo cho thành viên frontend và người phụ trách database.
- Thành viên review code cần hiểu thay đổi và kiểm tra ảnh hưởng trước khi duyệt.

## 2. Quy tắc Git và quy trình làm việc

### Nhánh

- `main`: phiên bản ổn định, sẵn sàng trình diễn hoặc phát hành.
- `develop`: nhánh tích hợp công việc của sprint.
- Nhánh tính năng tạo từ `develop`, đặt tên theo dạng:
  - `feature/mã/<mo-ta-ngan>` — tính năng mới.
  - `fix/mã/<mo-ta-ngan>` — sửa lỗi.
  - `docs/mã/<mo-ta-ngan>` — tài liệu.
  - `test//mã<mo-ta-ngan>` — kiểm thử.

Ví dụ: `feature/CN-001-0001/filter-feedback-by-topic`.

### Luồng làm việc

1. Cập nhật `develop` trước khi bắt đầu: `git switch develop` rồi `git pull --ff-only origin develop`.
2. Tạo nhánh công việc từ `develop`.
3. Commit các thay đổi nhỏ, tập trung vào một mục đích; không commit `.env`, mật khẩu, token hoặc dữ liệu nhạy cảm.
4. Trước khi push, cập nhật nhánh với `develop`, xử lý xung đột và kiểm tra thay đổi.
5. Push nhánh và tạo Pull Request vào `develop`; mô tả mục đích, cách kiểm tra và ảnh hưởng API/database.
6. Nhờ ít nhất một thành viên khác review. Chỉ merge sau khi review và các kiểm tra cần thiết đạt.
7. Xóa nhánh đã merge nếu không còn dùng.

### Quy tắc commit

Viết ngắn gọn, dùng động từ và nêu phạm vi thay đổi. Có thể dùng tiền tố:

- `feat:` thêm chức năng.
- `fix:` sửa lỗi.
- `docs:` cập nhật tài liệu.
- `test:` thêm hoặc chỉnh test.
- `refactor:` tổ chức lại code, không đổi hành vi.
- `chore:` cấu hình hoặc công việc bảo trì.

Ví dụ: `feat: add feedback topic filter`.

## 3. Công nghệ sử dụng

| Nhóm | Công nghệ | Vai trò trong backend |
|---|---|---|
| Ngôn ngữ | Python 3.11+ | Ngôn ngữ phát triển backend |
| Web framework | FastAPI | Xây dựng REST API, dependency injection và OpenAPI/Swagger |
| Validation / settings | Pydantic, pydantic-settings | Kiểm tra request/response và đọc cấu hình môi trường |
| ORM / database | SQLAlchemy 2.x | Khai báo model và truy vấn dữ liệu |
| Cơ sở dữ liệu | SQLite khi chạy local; PostgreSQL/Neon theo cấu hình nhóm | Lưu góp ý và chủ đề |
| Migration | Alembic | Quản lý thay đổi schema database theo phiên bản |
| ASGI server | Uvicorn | Chạy ứng dụng FastAPI |
| Kiểm thử | pytest, HTTPX / FastAPI TestClient | Kiểm thử API và logic backend |
| Driver PostgreSQL | psycopg 3 | Kết nối PostgreSQL |
| Quản lý mã nguồn | Git và GitHub | Branch, review và tích hợp thay đổi |

Luồng tạo góp ý hiện đã tích hợp phân loại chủ đề bằng LLM khi cấu hình đầy đủ,
và tự chuyển sang phân loại từ khóa nếu LLM chưa cấu hình hoặc gặp lỗi. Chi tiết
cách hoạt động và các API liên quan được mô tả trong mục
[Luồng hoạt động backend](#luồng-hoạt-động-backend).

#### 15.1 Nghiên cứu LLM, cấu hình API

- **Nhà cung cấp:** Google Gemini.
- **Mô hình đang dùng để test:** Gemini 3.5 Flash-Lite.
- **Model ID:** `gemini-3.5-flash-lite`.
- **Endpoint chat completions tương thích OpenAI:**
  `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`
- **Ngày ghi nhận:** 28/12/2026.

**Gói và account**

Gemini Web có thể hiển thị gói Free riêng; gói này không đại diện cho quota
Gemini Developer API. Theo tài liệu pricing Gemini Developer API, Gemini Helium
được liệt kê là `Free of charge` trên Free tier. Phiên API thành công đã được
test bằng project/account đang cấu hình; kết quả test này không thay thế việc
kiểm tra tier/quota theo từng project trong Google AI Studio.

**Giới hạn và chính sách**

- RPM/TPM/RPD thực tế khác nhau theo model, usage tier và project, và chỉ
  có thể xác nhận chính xác trên
  [bảng giới hạn theo project trong Google AI Studio](https://aistudio.google.com/rate-limit).
- Tài liệu không công bố một mức RPM/TPM/RPD cố định chung cho Helium trong
  phần công khai đã kiểm tra; không ghi một con số cụ thể nếu chưa lấy từ
  dashboard của project đang dùng.
- Rate limits áp dụng theo project, không theo từng API key.
- RPD reset lúc 00:00 giờ Thái Bình Dương (midnight Pacific time).
- Chính sách spend-based, tier và quota có thể thay đổi; xem dashboard/rate
  limits của project thay vì ghi một bảng chung không có trong tài liệu.

**Giá tham khảo**

Thông tin giá và quota phụ thuộc model, tier và project; kiểm tra bảng pricing và rate limits hiện hành trước khi chạy.

- Free tier: input/output `Free of charge`.
- Paid Standard: input `$1.50 / 1M tokens`, output `$7.50 / 1M tokens`
  (khi sử dụng paid tier).

**Trạng thái kiểm tra**

- Ngày test: 28/12/2026.
- Endpoint: `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`.
- Model: `gemini-3.5-flash-lite`.
- Request mẫu: `Ping`.
- Kết quả: thành công; provider trả
  `Pong! How can I help you today?`.
- Usage trong response test: 35 prompt tokens, 10 completion tokens, 82
  tổng tokens; các con số usage có thể khác theo request/provider.
- Kết quả xác nhận key/project có thể gọi thành công model này; chưa xác nhận
  tier/rate limit cụ thể bằng dashboard của project và không phải là cam kết
  quota không đổi.
- Không commit API key, secret hoặc thông tin billing.

**Trạng thái triển khai backend**

- Đã thêm `llm_base_url` vào `Settings`, `.env.example` và cấu hình local.
- Đã thêm LLM client dùng `httpx`, timeout và ánh xạ lỗi sang `LLMError`.
- Đã triển khai `classify_with_llm(content, topics)` và
  `ClassificationResult(topic, source="llm", confidence)`.
- Topic do LLM trả ngoài danh sách được chuyển thành `Khác`.
- Timeout, 429, mất mạng và malformed JSON/response được xử lý như
  `LLMError`; luồng tạo góp ý fallback sang keyword classifier.
- Đã thêm test mock cho LLM; unit test không gọi Gemini API thật.
- Kiểm tra test toàn bộ: `51 passed`.

`LLM_BASE_URL` phải là base URL, ví dụ
`https://generativelanguage.googleapis.com/v1beta/openai`. Client luôn nối
`/chat/completions`; không đưa endpoint đầy đủ có sẵn phần đuôi này vào biến
môi trường.

**Nguồn chính thức**

- [Latest Gemini models](https://aistudio.google.com/docs/latest-model)
- [Gemini 3.5 Flash-Lite model](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)
- [Gemini Developer API pricing](https://aistudio.google.com/docs/pricing)
- [Gemini API rate limits](https://aistudio.google.com/docs/rate-limits)
- [Google AI Studio rate limits theo project](https://aistudio.google.com/rate-limit)
- [OpenAI compatibility cho Gemini API](https://ai.google.dev/gemini-api/docs/openai)

## 4. Coding convention

### Python

- Theo PEP 8; dùng 4 dấu cách để thụt lề, không dùng tab.
- Tên module và hàm dùng `snake_case`; class dùng `PascalCase`; hằng số dùng `UPPER_SNAKE_CASE`.
- Ưu tiên type hint cho tham số và giá trị trả về của hàm.
- Tách trách nhiệm theo cấu trúc hiện có: `routers` xử lý HTTP, `services` xử lý nghiệp vụ, `repositories` truy cập dữ liệu, `models` khai báo bảng, `schemas` kiểm tra dữ liệu vào/ra.
- Dùng dependency `get_db` để nhận SQLAlchemy session trong endpoint; không tạo kết nối database rải rác trong router.
- Validate và chuẩn hóa dữ liệu ở schema hoặc lớp nghiệp vụ phù hợp; trả lỗi HTTP có mã trạng thái và thông điệp rõ ràng.
- Không đưa bí mật hoặc thông tin cá nhân vào log, code, test fixture hay commit.

### API và dữ liệu

- Endpoint phiên bản mới đặt dưới `/api/v1`; giữ route tương thích chỉ khi còn cần cho tích hợp hiện tại.
- Dùng schema Pydantic riêng cho request và response; không trả trực tiếp dữ liệu nội bộ ngoài hợp đồng API.
- Dùng mã trạng thái nhất quán: `200` đọc thành công, `201` tạo thành công, `409` xung đột dữ liệu, `422` dữ liệu đầu vào không hợp lệ.
- Khi đổi schema database, tạo migration Alembic và mô tả ảnh hưởng trong Pull Request.
- Seed phải có thể chạy lại an toàn, tránh tạo bản ghi trùng.

### Tài liệu và kiểm tra thay đổi

- Tài liệu API phải khớp với route, schema, giới hạn validation và response hiện tại.
- Khi thay đổi hành vi API hoặc nghiệp vụ, cập nhật test tương ứng.
- Trước khi mở Pull Request, chạy các kiểm tra dự án đã thống nhất và ghi kết quả trong mô tả PR.
- Giữ UTF-8 cho source code và tài liệu tiếng Việt để tránh lỗi hiển thị dấu.

## 5. Thông tin nhóm cần hoàn thiện

- Điền tên thật, vai trò và người phối hợp trong bảng phân công.
- Chốt người review mặc định và quy định số lượng phê duyệt PR.
- Chốt lệnh kiểm tra bắt buộc trước merge và cập nhật vào README hoặc cấu hình CI.
- Cập nhật bảng công nghệ nếu nhóm thay đổi database, framework hoặc bật phân loại tự động.

