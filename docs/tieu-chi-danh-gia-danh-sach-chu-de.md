# Quy tắc dữ liệu và đánh giá phân loại chủ đề

- Story: SCRUM-27 — So sánh bộ phân loại từ khóa và LLM trên bộ dữ liệu góp ý

## 1. Mục tiêu

Tài liệu này thống nhất danh sách chủ đề, cách gán nhãn chuẩn và tiêu chí so sánh bộ phân loại từ khóa với LLM. Hai phương pháp phải được đánh giá trên cùng dữ liệu và cùng quy tắc.

## 2. Danh sách chủ đề

Dùng đúng tên nhãn dưới đây trong dữ liệu và kết quả dự đoán:

| Nhãn | Ý nghĩa |
|---|---|
| Cơ sở vật chất | Phòng ốc, chỗ ngồi, thiết bị, mạng, máy tính và phần mềm phục vụ công việc hoặc học tập. |
| Lịch học | Lịch, ca, giờ học, lịch nghỉ, đổi lịch, học bù và thời gian tham gia chương trình. |
| Dự án | Công việc, task, phân công, quy trình, yêu cầu, tiến độ, deadline, code và sản phẩm của dự án. |
| Mentor | Hướng dẫn, hỗ trợ, giải đáp, phản hồi, đào tạo và nhận xét chuyên môn. |
| Khác | Nội dung góp ý hợp lệ nhưng không thuộc bốn chủ đề trên. Không dùng nhãn này chỉ vì câu thiếu thông tin để xác định chủ đề. |

Bốn chủ đề đầu được đối chiếu với từ khóa trong
`app/core/topic_keywords.json`. `Khác` là nhãn dự phòng và vẫn được tính
là một nhãn hợp lệ khi đánh giá.

## 3. Quy tắc gán nhãn chuẩn

1. Mỗi câu có đúng một nhãn chuẩn trong cột `expected_topic`.
2. Chọn nhãn phản ánh vấn đề hoặc mong muốn chính của người viết.
3. Nếu câu chứa từ khóa của nhiều chủ đề, không chọn nhãn chỉ bằng cách đếm
   số từ khóa. Xem xét ngữ cảnh, vấn đề chính và điều người viết muốn thay đổi.
4. Nếu có nhiều vấn đề, chọn vấn đề được nhấn mạnh nhất.
5. Nếu câu không đủ thông tin để xác định chủ đề, không tự động gán `Khác`.
   Đánh dấu câu là cần review riêng (ví dụ trong cột `review_status` hoặc
   `note`) và nhờ người phụ trách bổ sung ngữ cảnh hoặc thống nhất nhãn chính.
   Trước khi chạy đánh giá chính thức, mọi câu phải có đúng một nhãn chuẩn
   thuộc danh sách ở mục 2; không để câu chưa thống nhất bị tính như nhãn `Khác`.
6. Không dùng kết quả dự đoán của bộ phân loại từ khóa hoặc LLM để quyết định
   nhãn chuẩn.
7. Người review kiểm tra các nhãn chuẩn và thống nhất các trường hợp còn mơ hồ
   trước khi chạy đánh giá chính thức.

Ví dụ: “Lịch học ca chiều trùng buổi họp dự án, mong đổi sang ca sáng” được
gán `Lịch học`, vì yêu cầu chính là đổi lịch.

## 4. Kiểm tra chất lượng dữ liệu

Trước khi chạy, kiểm tra:

- Mỗi dòng có ID duy nhất, nội dung không rỗng và một nhãn hợp lệ.
- Nhãn chỉ thuộc danh sách ở mục 2; cách viết phải thống nhất tuyệt đối.
- Không có câu trùng lặp ngoài chủ ý.
- Không còn câu thiếu thông tin hoặc chưa thống nhất nhãn trong danh sách đưa
  vào đánh giá chính thức; các trường hợp này phải được review và chốt nhãn.
- Nếu bộ dữ liệu yêu cầu mỗi câu chứa từ khóa thuộc ít nhất hai chủ đề, kiểm tra
  điều kiện đó riêng cho từng câu. Việc một câu có từ khóa của nhiều chủ đề
  không quyết định nhãn chuẩn.
- Hoàn tất review nhãn trước khi dùng dữ liệu làm bộ đánh giá.

## 5. Hướng dẫn gán nhãn mức ưu tiên

Mỗi câu được gán một mức ưu tiên trong `high`, `medium`, `low`, dựa trên mức
độ khẩn cấp và ảnh hưởng chính của vấn đề; không dựa vào kết quả của bộ phân
loại từ khóa hoặc LLM.

| Nhãn | Định nghĩa và ranh giới |
|---|---|
| `high` | Vấn đề khẩn cấp ảnh hưởng trực tiếp đến an toàn; hạ tầng thiết yếu hỏng hoàn toàn; hoặc lỗi nghiêm trọng đang chặn tiến độ hay đe dọa hạn cần xử lý ngay. Không dùng chỉ vì góp ý có từ ngữ mạnh nếu chưa có tác động khẩn cấp rõ ràng. |
| `medium` | Bất tiện ảnh hưởng một phần đến hiệu suất, lịch học, phối hợp, quy trình hoặc tài liệu dự án; hiện vẫn có cách xử lý tạm và cần giải quyết trong sprint. Không dùng cho lỗi khẩn cấp cần xử lý ngay hoặc đề xuất chỉ mang tính cải tiến. |
| `low` | Đề xuất cải tiến/bổ sung, hoạt động giao lưu hoặc nhận xét tích cực không gây gián đoạn. Không dùng nếu nội dung cho thấy có ảnh hưởng đáng kể đến công việc hoặc cần xử lý trong sprint. |

### Quy trình gán nhãn priority

1. Hai người gán nhãn độc lập, không xem kết quả phân loại từ khóa hoặc LLM
   trước khi hoàn tất lượt gán của mình.
2. Ghi nhãn riêng vào `annotator_1_priority` và `annotator_2_priority`.
   Chỉ điền `high`, `medium` hoặc `low`.
3. Sau khi cả hai lượt đã hoàn tất, đối soát các trường hợp bất đồng và ghi
   nhãn đã thống nhất vào `expected_priority`. Không tự sao chép nhãn của một
   người sang cột chuẩn nếu chưa đối soát.
4. Để trống nhãn nếu chưa gán hoặc chưa đối soát; không coi ô trống là `low`.

Trong `tests/data/eval_200.csv`, phạm vi gán priority là các câu ID 101–300.
Các trường priority của ID 1–100 để trống và không thuộc phạm vi này.

## 6. Phương pháp và tiêu chí đánh giá

So sánh bộ phân loại từ khóa và LLM trên cùng các câu, cùng nhãn hợp lệ và
cùng phiên bản dữ liệu. Không đưa `expected_topic` vào nội dung gửi cho bộ
phân loại hoặc LLM.

Trước khi chạy đánh giá chính thức, chốt prompt LLM và ghi mã `PROMPT_VERSION`
cùng model/cấu hình trong báo cáo cho mỗi lần chạy. Nếu prompt thay đổi, tăng
phiên bản và coi kết quả là một lần đo riêng; không gộp số liệu của hai phiên
bản prompt.

### 6.1 Accuracy

`Accuracy = số câu dự đoán đúng / tổng số câu đánh giá × 100%`

Một dự đoán chỉ đúng khi nhãn dự đoán trùng chính xác với `expected_topic`.

### 6.2 Precision, recall và F1 theo chủ đề

Báo cáo precision, recall và F1 cho từng chủ đề; đồng thời báo cáo macro-F1
(trung bình F1 giữa các chủ đề). Các chỉ số này giúp thấy rõ chủ đề nào bị
phân loại kém, kể cả khi accuracy tổng thể có vẻ tốt.

### 6.3 Thời gian xử lý

Với mỗi phương pháp, ghi:

- Tổng thời gian xử lý toàn bộ bộ dữ liệu.
- Thời gian trung bình trên mỗi câu.
- Cách đo và môi trường chạy.

Với LLM, ghi rõ thời gian có bao gồm độ trễ gọi API hay không, cùng model và
cấu hình sử dụng nếu có. Không so sánh thời gian nếu cách đo giữa hai phương
pháp khác nhau mà không nêu rõ sự khác biệt.

### 6.4 Đầu ra lỗi hoặc không hợp lệ

Ghi nhận riêng số lần timeout, lỗi gọi API, phản hồi rỗng hoặc nhãn ngoài danh
sách. Không tự chuyển đầu ra lỗi thành một nhãn đúng. Khi tính accuracy,
đầu ra không hợp lệ được tính là dự đoán sai; đồng thời báo cáo tỷ lệ lỗi để
phân biệt lỗi hệ thống với lỗi phân loại.

## 7. Kết quả cần bàn giao

Báo cáo cần có:

- Số lượng câu và phân bố nhãn chuẩn.
- Accuracy của từng phương pháp.
- Precision, recall và F1 theo chủ đề; macro-F1.
- Thời gian tổng và trung bình, kèm cách đo.
- Bảng hoặc ma trận nhầm lẫn.
- Các trường hợp phân loại sai tiêu biểu và nhận xét nguyên nhân.
- Thông tin model/cấu hình LLM và số lần lỗi nếu có.
- `PROMPT_VERSION` được dùng cho lần chạy LLM.

Chỉ ghi các số liệu thu được từ lần chạy thực tế; không ước lượng hoặc điền
trước kết quả.