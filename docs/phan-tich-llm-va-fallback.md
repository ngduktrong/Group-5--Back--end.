# Phân tích lỗi LLM và thiết kế phân loại dự phòng

## 1. Mục tiêu

Khi phân loại nội dung góp ý thực tập, hệ thống ưu tiên sử dụng LLM. Nếu dịch vụ LLM gặp sự cố, hệ thống chuyển sang phân loại bằng từ khóa để việc tiếp nhận góp ý không bị gián đoạn.

Tài liệu này quy định cách nhận diện lỗi LLM, cách chuyển đổi giữa hai phương pháp và các tình huống cần kiểm thử.

## 2. Đầu vào và kết quả

Hàm phân loại LLM là `classify_with_llm(content, topics)`.

- `content` là nội dung góp ý cần phân loại.
- `topics` là danh sách chủ đề hợp lệ lấy từ hệ thống.

Kết quả có cấu trúc `ClassificationResult`, gồm:

| Trường | Ý nghĩa |
|---|---|
| `topic` | Chủ đề được gán cho góp ý |
| `source` | Nguồn tạo ra kết quả: `llm` hoặc `keyword` |
| `confidence` | Độ tin cậy dạng số nếu có; có thể không có, đặc biệt với phân loại từ khóa |

Danh sách chủ đề phải thống nhất với các chủ đề trong cơ sở dữ liệu. Chủ đề “Khác” cần tồn tại để dùng khi nội dung không khớp hoặc LLM trả một chủ đề không hợp lệ.

## 3. Các lỗi cần xử lý từ LLM

Mọi lỗi khi gửi yêu cầu, nhận phản hồi hoặc phân tích nội dung phản hồi cần được chuyển thành lỗi chung `LLMError`. Tầng xử lý bên ngoài dựa vào lỗi này để kích hoạt phân loại dự phòng.

| Tình huống | Nguyên nhân | Cách xử lý |
|---|---|---|
| Timeout | LLM phản hồi quá thời gian cho phép | Phát sinh `LLMError` |
| HTTP 429 | Vượt giới hạn sử dụng hoặc hết hạn mức | Phát sinh `LLMError` |
| Mất kết nối | Không kết nối được API hoặc có lỗi mạng | Phát sinh `LLMError` |
| JSON không hợp lệ | Phản hồi không đúng định dạng mong đợi | Phát sinh `LLMError` |
| Thiếu dữ liệu bắt buộc | Không có chủ đề hoặc thiếu dữ liệu cần thiết | Phát sinh `LLMError` |
| Lỗi API khác | API trả lỗi trong quá trình xử lý | Phát sinh `LLMError` |

### Chủ đề LLM trả về không hợp lệ

Nếu phản hồi đọc được nhưng tên chủ đề không nằm trong `topics`, đây không phải lỗi LLM cần kích hoạt fallback. Hệ thống gán chủ đề “Khác”, giữ nguồn là `llm`, và giữ độ tin cậy nếu giá trị đó hợp lệ; nếu không thì để trống.

## 4. Luồng fallback

1. Nhận nội dung góp ý.
2. Lấy danh sách chủ đề hợp lệ từ cơ sở dữ liệu.
3. Gọi `classify_with_llm(content, topics)`.
4. Nếu LLM phân loại thành công, sử dụng kết quả LLM.
5. Nếu phát sinh `LLMError`, phân loại nội dung bằng từ khóa.
6. Ghi nhận chủ đề và nguồn phân loại cùng góp ý.

LLM là phương pháp chính; từ khóa là phương pháp dự phòng. Chỉ lỗi LLM mới kích hoạt fallback. Trường hợp LLM trả chủ đề ngoài danh sách được xử lý riêng bằng chủ đề “Khác”.

| Phương pháp | Giá trị nguồn |
|---|---|
| LLM | `llm` |
| Phân loại dự phòng bằng từ khóa | `keyword` |

## 5. Nguyên tắc phân loại từ khóa

Hàm minh họa trong tài liệu nguồn có tên `classify_by_keyword`. Cách phân loại được mô tả như sau:

1. Chuẩn hóa nội dung về chữ thường.
2. Tìm các từ khóa thuộc từng chủ đề trong nội dung.
3. Đếm số từ khóa khớp theo từng chủ đề.
4. Chọn chủ đề có số lượng từ khóa khớp cao nhất.
5. Nếu không có từ khóa nào khớp, chọn “Khác”.

Các ví dụ về chủ đề và từ khóa:

| Chủ đề | Từ khóa minh họa |
|---|---|
| Cơ sở vật chất | Phòng học, máy tính, điều hòa, wifi, bàn ghế, thiết bị |
| Lịch học | Lịch học, thời gian, buổi học, nghỉ học, giờ học |
| Dự án | Dự án, code, deadline, task, Git, lập trình |
| Mentor | Mentor, hướng dẫn, hỗ trợ, giải đáp, người hướng dẫn |
| Khác | Dùng khi không có chủ đề nào khớp |

Danh sách trên là ví dụ ban đầu, không thay thế danh sách chủ đề và bộ từ khóa đã được nhóm thống nhất. Không tự ý thêm chủ đề mới; cần lấy và đối chiếu chủ đề hợp lệ với cơ sở dữ liệu.

Nếu nhiều chủ đề có cùng số từ khóa khớp, cần thống nhất quy tắc xử lý hòa điểm. Tài liệu nguồn chưa xác định chủ đề nào được ưu tiên trong trường hợp này.

Hàm minh họa chỉ trả về tên chủ đề. Khi tích hợp vào luồng phân loại chung, kết quả từ khóa cần dùng cùng cấu trúc `ClassificationResult`, ghi `source` là `keyword` và không có độ tin cậy do LLM cung cấp.

## 6. Ví dụ phân loại

| Nội dung góp ý | Kết quả mong đợi |
|---|---|
| Phòng học nóng, điều hòa hỏng | Cơ sở vật chất |
| Lịch học thay đổi liên tục | Lịch học |
| Deadline dự án quá gấp | Dự án |
| Mentor hướng dẫn chưa rõ | Mentor |
| Tôi có một góp ý khác | Khác |

## 7. Các tình huống cần kiểm thử

- LLM trả về một chủ đề hợp lệ và kết quả có nguồn LLM.
- LLM timeout và hệ thống chuyển sang phân loại từ khóa.
- LLM trả lỗi HTTP 429 và hệ thống chuyển sang phân loại từ khóa.
- LLM mất kết nối và hệ thống chuyển sang phân loại từ khóa.
- LLM trả JSON không hợp lệ hoặc thiếu dữ liệu bắt buộc và hệ thống chuyển sang phân loại từ khóa.
- LLM trả chủ đề ngoài danh sách; kết quả trở thành “Khác” nhưng nguồn vẫn là LLM.
- Bộ từ khóa phân loại đúng các ví dụ về cơ sở vật chất, lịch học, dự án và mentor.
- Nội dung không có từ khóa khớp được gán chủ đề “Khác”.
- Góp ý vẫn được tiếp nhận và lưu sau khi LLM gặp lỗi.

## 8. Lưu ý khi đưa vào sử dụng

- Dùng `LLMError` làm loại lỗi thống nhất cho các lỗi gọi LLM và xử lý phản hồi.
- Không xem chủ đề ngoài danh sách là lỗi dịch vụ; xử lý bằng “Khác”.
- Không để lỗi LLM làm gián đoạn quy trình gửi góp ý.
- Đảm bảo chủ đề “Khác” có trong danh sách chủ đề của cơ sở dữ liệu.
- Thống nhất bộ từ khóa với nhóm và xác định cách giải quyết trường hợp hòa điểm.
- Giữ cấu trúc kết quả thống nhất giữa LLM và phân loại từ khóa, đồng thời ghi rõ nguồn phân loại.
