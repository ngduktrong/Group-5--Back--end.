# SCRUM-98 – Phân tích các trường hợp phân loại sai

## 1. Mục tiêu

Phân tích các trường hợp hệ thống phân loại sai chủ đề góp ý, xác định nguyên nhân và đề xuất hướng cải thiện.

Phân tích gồm:

- Bộ từ khóa trên 300 câu.
- LLM live trên 30 câu đầu tiên của cùng dataset.
- So sánh nhãn chuẩn, nhãn dự đoán và lỗi request.

## 2. Dữ liệu và phạm vi

- Dataset: `tests/data/eval_200.csv`
- Dataset hiện có 300 câu, ID 1–300.
- Cột dùng để đánh giá: `id`, `input`, `expected_topic`.
- Chủ đề hợp lệ:
  - Cơ sở vật chất
  - Lịch học
  - Dự án
  - Mentor
  - Khác
- Report keyword đầy đủ: `reports/keyword-evaluation-300.json`
- Report 30 câu là bản tạm thời đã được gộp vào tài liệu này; không còn lưu riêng.
- Script: `scripts/evaluate_keyword_classifier.py`

Lưu ý:

- LLM live chỉ được chạy trên 30 câu đầu tiên vì quota/provider hiện trả HTTP 429.
- 30 câu LLM không đủ để kết luận độ chính xác tổng thể của LLM.
- 9 request LLM trong mẫu 30 câu lỗi 429 nên không có nhãn dự đoán.
- Các request lỗi không được tính là dự đoán sai, nhưng accuracy hiện tính lỗi là dự đoán không hợp lệ và vì vậy accuracy 0.7.

## 3. Kết quả tổng quan

### Keyword trên 300 câu

- Accuracy: 0.60
- Macro-F1: 0.6066
- Số câu sai: 120
- Độ chính xác cao nhất: `Khác` và `Cơ sở vật chất`.
- Dự án có recall cao nhưng precision thấp.
- Mentor và Lịch học dễ bị nhầm sang chủ đề khác.

### Keyword trên 30 câu đầu

- Accuracy: 0.7667
- Macro-F1: 0.4218
- Số câu sai: 7
- Các câu sai đều dự đoán `Khác`.

### LLM live trên 30 câu đầu

- Accuracy: 0.70
- Macro-F1: 0.4622
- Request lỗi 429: 9
- Dự đoán đúng: 21
- Dự đoán sai nhãn: 0 trong mẫu 30 câu
- Không thể kết luận LLM phân loại đúng/sai trên 9 câu bị lỗi 429.

Trong 30 câu:

- LLM không tạo dự đoán sai nhãn.
- 9 câu lỗi request 429.
- 21 câu còn lại đều dự đoán đúng nhãn chuẩn.

## 4. Bảng so sánh nhãn chuẩn và dự đoán

### Keyword – các trường hợp sai trong 30 câu đầu

| ID | Nội dung | Nhãn chuẩn | Keyword dự đoán |
|---|---|---|---|
| 16 | Buổi trưa không có chỗ nào để ngả lưng nên chiều ai cũng mệt. | Cơ sở vật chất | Khác |
| 18 | Hôm trước mưa, nước dột xuống ngay cạnh chỗ em ngồi. | Cơ sở vật chất | Khác |
| 20 | Lúc cả nhóm cùng cắm sạc là bị nhảy cầu dao. | Cơ sở vật chất | Khác |
| 26 | cho em hoi tet duong lich co duoc nghi khong a | Lịch học | Khác |
| 28 | Hôm qua em đến đúng giờ nhưng lớp đã chuyển sang buổi chiều mà không ai báo. | Lịch học | Khác |
| 29 | Em thích cách xếp học buổi sáng, tự làm buổi chiều như hiện tại. | Lịch học | Khác |
| 30 | Bắt đầu lúc 8 giờ thì sớm quá, em đi xe buýt gần một tiếng rưỡi mới tới. | Lịch học | Khác |

### LLM – request lỗi trong 30 câu đầu

| ID | Nội dung | Nhãn chuẩn | Kết quả |
|---|---|---|---|
| 8 | Nhà vệ sinh tầng 4 hay hết giấy, nhờ ban quản lý để ý giúp. | Cơ sở vật chất | 429 |
| 9 | Phòng họp nhỏ cách âm kém, nhóm bên cạnh nói gì cũng nghe thấy. | Cơ sở vật chất | 429 |
| 19 | Chuột với bàn phím dùng chung cái thì liệt phím, cái thì không nhận. | Cơ sở vật chất | 429 |
| 20 | Lúc cả nhóm cùng cắm sạc là bị nhảy cầu dao. | Cơ sở vật chất | 429 |
| 21 | Thông tin người liên hệ khẩn cấp của em đã thay đổi, nhờ cập nhật vào hồ sơ. | Khác | 429 |
| 22 | Ca chiều bắt đầu 13h30 hơi sớm với các bạn nhà xa về ăn trưa. | Lịch học | 429 |
| 23 | Mong có lịch cả tuần từ thứ Hai để em sắp xếp ca làm thêm. | Lịch học | 429 |
| 24 | Công ty có chương trình tặng sách hoặc học bổng cho sinh viên có hoàn cảnh khó khăn không? | Khác | 429 |
| 25 | Thứ Năm bị trùng với giờ thi trên trường, em xin được học bù buổi khác. | Lịch học | 429 |

### Keyword – các trường hợp sai tiêu biểu trên 300 câu

| ID | Nội dung | Nhãn chuẩn | Keyword dự đoán | Nguyên nhân chính |
|---|---|---|---|---|
| 201 | Lịch học ca chiều trùng buổi họp dự án, mong đổi sang ca sáng để kịp deadline. | Lịch học | Dự án | Từ khóa `dự án`, `deadline` mạnh hơn từ khóa lịch |
| 214 | Lịch học nên gửi trước một tuần để em sắp xếp buổi 1-1 với mentor. | Lịch học | Mentor | `mentor` và `1-1` làm bộ từ khóa ưu tiên mentor |
| 235 | Em mong được hướng dẫn cách chấm công trên phần mềm khi tham gia workshop thực hành. | Cơ sở vật chất | Mentor | `hướng dẫn`, `mentor` không xuất hiện nhưng từ khóa chấm công/phần mềm chưa đủ |
| 252 | Máy tính phòng họp chạy chậm, nhóm không kịp sửa code trước buổi demo. | Cơ sở vật chất | Dự án | `code`, `demo`, `dự án` làm bộ từ khóa chọn Dự án |
| 270 | Chỗ để xe thường kín khiến em đến muộn ca sáng, ảnh hưởng lịch học thực hành. | Cơ sở vật chất | Lịch học | `ca sáng`, `lịch học` làm bộ từ khóa ưu tiên Lịch học |
| 288 | Thang máy thường chờ lâu vào ca sáng, em nhiều lần lỡ giờ học thực hành. | Cơ sở vật chất | Lịch học | `ca sáng`, `giờ học` che mất từ khóa thiết bị |
| 297 | Laptop cấp cho em hết dung lượng, không thể tải dữ liệu để hoàn thành chức năng dự án. | Cơ sở vật chất | Dự án | `dự án`, `chức năng` mạnh hơn `laptop`, `dung lượng` |
| 300 | Thiết bị âm thanh phòng học bị rè, em không nghe rõ phần hướng dẫn về deadline và task. | Cơ sở vật chất | Dự án | `deadline`, `task`, `hướng dẫn` tạo nhiễu |

## 5. Nguyên nhân phân loại sai

### 5.1 Từ khóa không đủ hoặc không có trong câu

Ví dụ ID 16, 18, 20:

- Câu có rõ vấn đề về chỗ ngả lưng, nước dột, cầu dao.
- Nhưng bộ từ khóa không có từ khóa đủ mạnh để nhận ra Cơ sở vật chất.
- Kết quả trở thành `Khác`.

Hướng cải thiện:

- Bổ sung từ khóa cụ thể: `ngả lưng`, `nước dột`, `cầu dao`, `ổ điện`, `nhảy cầu dao`.
- Bổ sung cụm nhiều từ thay vì từ đơn.
- Dùng scoring theo cụm có nghĩa, tránh từ khóa quá chung.

### 5.2 Câu có nhiều chủ đề

Ví dụ ID 201, 214, 252, 270, 297:

- Câu chứa cả lịch, dự án, mentor hoặc thiết bị.
- Bộ từ khóa đếm số từ khóa, nhưng không xác định vấn đề chính.
- Chủ đề phụ có nhiều từ khóa mạnh hơn chủ đề chính.

Hướng cải thiện:

- Định nghĩa rõ ràng “vấn đề chính”.
- Thêm quy tắc ưu tiên theo chủ đề chính.
- Dùng LLM để hiểu ranh giới chủ đề.
- Nếu câu có nhiều vấn đề, trả một topic chính theo prompt.

### 5.3 Từ khóa chung tạo nhiễu

Ví dụ:

- `task`, `deadline`, `code`, `demo`, `hướng dẫn`, `giờ học`.
- Các từ này xuất hiện trong nhiều chủ đề.
- Từ khóa chung làm bộ phân loại chọn Dự án/Mentor/Lịch học sai.

Hướng cải thiện:

- Giảm trọng số từ khóa chung.
- Tạo cụm từ có ngữ cảnh: `deadline dự án`, `hướng dẫn mentor`, `giờ học thực hành`.
- Loại bỏ từ khóa đơn quá phổ biến.
- Tách keyword theo nhóm ngữ cảnh.

### 5.4 Không dấu và lỗi gõ

Ví dụ ID 26:

```text
cho em hoi tet duong lich co duoc nghi khong a
```

- Nhãn chuẩn là Lịch học.
- Keyword trả Khác.
- Câu không dấu, từ khóa hiện tại không đủ để nhận ra `Tết Dương lịch`, `nghỉ`, `lịch`.

Hướng cải thiện:

- Chuẩn hóa không dấu tốt hơn.
- Bổ sung biến thể không dấu cho cụm quan trọng.
- Thêm mapping `tet duong lich`, `lich hoc`, `nghi le`.

### 5.5 Câu quá chung hoặc thiếu căn cứ

Ví dụ ID 29, 30:

- Câu nói về giờ học, lịch học nhưng không chứa cụm từ khóa đủ mạnh.
- Bộ từ khóa trả Khác.

Hướng cải thiện:

- Bổ sung cụm `bắt đầu lúc`, `xếp học`, `buổi sáng`, `giờ học`.
- Khi không đủ căn cứ, `Khác` là fallback hợp lệ.
- LLM có thể hiểu ngữ cảnh tốt hơn keyword.

### 5.6 LLM bị quota/rate limit

Trong 30 câu live:

- 9 request trả HTTP 429.
- Backend fallback keyword trong luồng API thật.
- Evaluation script ghi lỗi riêng và không fallback keyword.
- Vì vậy 9 câu không có nhãn LLM để đánh giá.

Hướng cải thiện:

- Kiểm tra quota/provider trước khi chạy đánh giá 300 câu.
- Giảm tốc độ request hoặc dùng batch nếu provider hỗ trợ.
- Retry có giới hạn và backoff.
- Khi quota hết, ghi rõ lỗi và không coi là dự đoán sai.
- Khi API tạo Feedback fallback keyword, lưu `topic_source="keyword"` để biết nguồn.

## 6. Các trường hợp dễ nhầm lẫn

| Nhóm dễ nhầm | Ví dụ | Lý do |
|---|---|---|
| Lịch học ↔ Dự án | `deadline`, `task`, `sprint`, `họp dự án` | Câu có lịch nhưng cũng chứa công việc dự án |
| Lịch học ↔ Mentor | `1-1`, `họp mentor`, `buổi hướng dẫn` | Câu có lịch trao đổi với mentor |
| Cơ sở vật chất ↔ Dự án | `laptop`, `máy tính`, `code`, `demo` | Thiết bị bị lỗi nhưng câu nhắc công việc dự án |
| Cơ sở vật chất ↔ Mentor | `phòng họp`, `bảng trắng`, `máy chiếu`, `hướng dẫn` | Thiết bị phòng học có mentor hướng dẫn |
| Cơ sở vật chất ↔ Lịch học | `ca sáng`, `giờ học`, `trễ ca` | Vấn đề thiết bị khiến trễ lịch |
| Mentor ↔ Dự án | `review code`, `hướng dẫn task`, `yêu cầu chức năng` | Mentor hướng dẫn nhưng nội dung chính là dự án |
| Khác ↔ các chủ đề | câu chung chung, thủ tục, phụ cấp, ăn uống | Thiếu từ khóa rõ hoặc không thuộc 4 chủ đề chính |

## 7. Đề xuất cải thiện

### 7.1 Keyword

1. Bổ sung từ khóa theo cụm và ngữ cảnh.
2. Giảm trọng số từ khóa chung như `task`, `deadline`, `hướng dẫn`.
3. Tăng trọng số cụm chủ đề chính:
   - `nước dột`, `cầu dao`, `thang máy`, `ổ điện`.
   - `lịch học`, `thời khóa biểu`, `buổi học`, `ca sáng`.
   - `deadline dự án`, `yêu cầu chức năng`, `sprint`, `Jira`.
   - `mentor review`, `mentor hướng dẫn`, `1-1 với mentor`.
4. Chuẩn hóa không dấu và biến thể gõ sai.
5. Xử lý câu nhiều chủ đề bằng quy tắc “vấn đề chính”.

### 7.2 LLM

1. Giữ prompt yêu cầu chỉ chọn một topic.
2. Bổ sung hướng dẫn rõ về “vấn đề chính”.
3. Thêm ví dụ cho các trường hợp dễ nhầm:
   - thiết bị + dự án;
   - lịch + mentor;
   - lịch + dự án;
   - phòng học + mentor.
4. Giữ JSON schema topic/confidence.
5. Khi LLM trả topic ngoài danh sách → `Khác`.
6. Không fallback keyword trong script đánh giá LLM; chỉ fallback trong API thật.

### 7.3 Kiểm thử

1. Chạy đánh giá 300 câu khi quota/provider đủ.
2. Chạy lại keyword sau khi sửa từ khóa.
3. Chạy lại LLM trên cùng 300 câu.
4. So sánh accuracy, macro-F1 và confusion matrix.
5. Kiểm tra riêng các câu nhiều chủ đề.
6. Ghi lỗi 429/timeout riêng, không coi lỗi request là dự đoán sai.

## 8. Kết luận

- Keyword 300 câu có accuracy 0.60 và macro-F1 0.6066.
- Keyword sai chủ yếu ở câu thiếu từ khóa, câu không dấu, câu nhiều chủ đề và từ khóa chung tạo nhiễu.
- Mẫu 30 câu LLM live không có dự đoán sai nhãn, nhưng 9/30 request lỗi 429.
- Vì quota lỗi, không thể kết luận LLM tốt hơn keyword trên toàn bộ 300 câu.
- Cần chạy lại 300 câu LLM khi quota/provider ổn định để có kết luận đầy đủ.
- API thật vẫn fallback keyword khi LLM lỗi, nên góp ý không bị mất và `topic_source="keyword"` cho biết nguồn fallback.
