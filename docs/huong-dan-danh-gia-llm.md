# Hướng dẫn đánh giá bộ phân loại LLM

- Story: SCRUM-27 — So sánh bộ phân loại từ khóa và LLM trên cùng bộ dữ liệu.

## 1. Mục tiêu và trạng thái

Đánh giá khả năng phân loại chủ đề của riêng LLM trên cùng bộ dữ liệu và nhãn
chuẩn đã dùng để đánh giá bộ phân loại từ khóa. Kết quả được so sánh với
`reports/keyword-evaluation-300.json`.

Hiện tại repository có script đánh giá từ khóa
`scripts/evaluate_keyword_classifier.py`, nhưng chưa có
`scripts/evaluate_llm_classifier.py`. Các bước chạy bên dưới mô tả giao diện
dự kiến của script LLM; lệnh chạy chỉ dùng được sau khi script đó được tạo.

## 2. Phạm vi và dữ liệu

- CSV: `tests/data/eval_200.csv` (tên file cũ; hiện có 300 mẫu).
- Phạm vi chính thức: ID 1–300, mỗi ID đúng một lần.
- Cột cần đọc: `id`, `input`, `expected_topic`.
- Bỏ qua các cột priority; chúng không thuộc phép đánh giá chủ đề.
- Danh sách nhãn hợp lệ lấy từ `app.services.topic_classifier.topic_names()`.
- Không sửa nhãn chuẩn dựa trên kết quả của LLM hoặc bộ từ khóa.

Trước khi gọi provider, kiểm tra CSV có đủ ID 1–300, ID không trùng, nội dung
không rỗng và `expected_topic` thuộc danh sách nhãn hợp lệ. Không gửi
`expected_topic`, ID, hoặc bất kỳ thông tin nào khác ngoài nội dung cần phân
loại trong request đánh giá.

## 3. Cách gọi LLM đúng cho phép đánh giá

Script cần gọi trực tiếp `classify_with_llm` từ
`app.llm.classification` và dùng `LLMClient` từ `app.llm.client`. Không dùng
`classify_feedback_topic` từ `app.services.classification_service` cho phép
đo này: service đó tự động chuyển sang bộ từ khóa khi LLM lỗi, khiến kết quả
không còn phản ánh riêng LLM.

`classify_with_llm` tạo prompt bằng
`app.llm.prompt.build_classification_messages`, chuẩn hóa tên nhãn và đổi
nhãn không hợp lệ thành `Khác`. Request hiện đặt `temperature=0`; mã prompt
hiện tại là `topic_prompt_v1`. Script phải ghi lại mã này trong báo cáo.

### Cấu hình

Trong file `.env` cục bộ, cần có đủ:

```env
LLM_API_KEY=<API key>
LLM_MODEL=<tên model>
LLM_BASE_URL=<base URL của endpoint tương thích OpenAI>
```

Không điền placeholder, không đưa `.env` hoặc API key vào Git, log, báo cáo
hay ảnh chụp màn hình. Mỗi mẫu tạo một request LLM; lần chạy có thể phát sinh
chi phí và thời gian chờ theo provider.

Nội dung mẫu sẽ được gửi đến nhà cung cấp LLM. Backend hiện che email và số
điện thoại trước khi gửi, nhưng không bảo đảm phát hiện mọi dữ liệu cá nhân;
chỉ chạy trên dữ liệu đã được phép chia sẻ và đã loại bỏ thông tin nhạy cảm
cần thiết.

## 4. Chạy script

Sau khi `scripts/evaluate_llm_classifier.py` được triển khai, giao diện chạy
dự kiến:

```bash
python scripts/evaluate_llm_classifier.py \
  --output reports/llm-evaluation-300.json
```

Nếu muốn xem kết quả trực tiếp, có thể bỏ `--output` nếu script hỗ trợ hành vi
mặc định này. Chưa chạy lệnh trên trước khi file script tồn tại. Lỗi cấu hình,
lỗi provider hoặc dữ liệu không hợp lệ cần được báo rõ; không được âm thầm
chuyển sang từ khóa hoặc giả lập kết quả thành công.

## 5. Chỉ số và xử lý lỗi

Tính các chỉ số trên cùng 300 mẫu và cùng công thức với báo cáo từ khóa:

- Accuracy.
- Precision, recall và F1 cho từng chủ đề.
- Macro-F1, là trung bình F1 không trọng số giữa các chủ đề.
- Ma trận nhầm lẫn và danh sách mẫu phân loại sai.
- Tổng thời gian và thời gian trung bình mỗi mẫu. Với LLM, thời gian bao gồm
  độ trễ request/response của provider.

Phân biệt lỗi gọi LLM/phản hồi không hợp lệ với dự đoán sai:

- Ghi riêng số request lỗi, phản hồi rỗng hoặc không phân tích được.
- Không biến lỗi request thành nhãn `Khác` và không gọi fallback keyword.
- Tính mẫu không có dự đoán hợp lệ là dự đoán sai trong accuracy; báo cáo lỗi
  riêng để mẫu số vẫn phản ánh đủ 300 câu.
- Không bỏ mẫu lỗi khỏi mẫu số, trừ khi báo cáo nêu rõ một phép tính phụ trên
  các request thành công.

## 6. Báo cáo và so sánh

Báo cáo JSON dự kiến gồm tối thiểu:

- Đường dẫn dữ liệu, số mẫu và khoảng ID.
- `prompt_version`, tên model và số request lỗi.
- Accuracy, macro-F1, precision/recall/F1 theo chủ đề.
- Ma trận nhầm lẫn, lỗi phân loại và thời gian đo.

Không lưu API key, nội dung cấu hình `.env`, hoặc dữ liệu nhạy cảm trong JSON.
Khi so sánh với baseline từ khóa, xác nhận hai báo cáo dùng đúng cùng phiên bản
CSV, cùng 300 ID và cùng nhãn chuẩn. Ghi rõ model, thời điểm chạy và
`PROMPT_VERSION`; `temperature=0` không bảo đảm mọi provider luôn trả kết quả
hoàn toàn giống nhau.

Sau khi chạy, kiểm tra kết quả thực tế trước khi ghi nhận:

1. Xác nhận `sample_count` là 300 và ID là 1–300.
2. Đối chiếu tổng số dự đoán hợp lệ và lỗi request với 300.
3. Ghi accuracy, macro-F1, các chỉ số theo chủ đề và thời gian thực tế.
4. Review các nhóm nhầm lẫn; không thay nhãn chuẩn để cải thiện điểm số.

Quy tắc gán nhãn và định nghĩa chỉ số chung được mô tả trong
[`tieu-chi-danh-gia-danh-sach-chu-de.md`](./tieu-chi-danh-gia-danh-sach-chu-de.md).
