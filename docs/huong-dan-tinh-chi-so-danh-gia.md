# Hướng dẫn tính các chỉ số đánh giá phân loại

Tài liệu này giải thích cách tính và đọc các chỉ số trong báo cáo đánh giá bộ
phân loại chủ đề theo từ khóa. Các công thức áp dụng cho bài toán phân loại
nhiều lớp, trong đó mỗi câu có đúng một nhãn chuẩn và một nhãn dự đoán.

Dữ liệu hiện tại có 300 câu, dùng nhãn chuẩn `expected_topic` để đối chiếu với
nhãn dự đoán. Không thay đổi nhãn chuẩn dựa trên kết quả của bộ phân loại.

## 1. Ký hiệu và ma trận nhầm lẫn

Ma trận nhầm lẫn trong báo cáo có:

- Hàng là **chủ đề thực tế** (`expected_topic`).
- Cột là **chủ đề dự đoán** (`predicted_topic`).
- Ô giao giữa một hàng và một cột là số câu có nhãn thực tế ở hàng đó nhưng
  được dự đoán thành nhãn ở cột đó.
- Các ô trên đường chéo là số câu dự đoán đúng.

Khi tính chỉ số cho một chủ đề cụ thể, xem chủ đề đó là lớp dương và gộp các
chủ đề còn lại thành lớp âm:

- **TP (True Positive):** Câu thực sự thuộc chủ đề và được dự đoán đúng chủ đề.
- **FP (False Positive):** Câu thực sự thuộc chủ đề khác nhưng bị dự đoán thành
  chủ đề đang xét.
- **FN (False Negative):** Câu thực sự thuộc chủ đề đang xét nhưng bị dự đoán
  thành một chủ đề khác.
- **TN (True Negative):** Câu không thuộc chủ đề đang xét và cũng không bị dự
  đoán thành chủ đề đó.

Với ma trận có `N` câu:

- `TP` là ô đường chéo của chủ đề đang xét.
- `FP` là tổng cột của chủ đề đó trừ `TP`.
- `FN` là tổng hàng của chủ đề đó trừ `TP`.
- `TN = N - TP - FP - FN`.

## 2. Accuracy

Accuracy đo tỷ lệ câu được phân loại đúng trên toàn bộ dữ liệu:

```text
Accuracy = số câu dự đoán đúng / tổng số câu
         = tổng các ô đường chéo / N
```

Nếu muốn biểu diễn theo phần trăm, nhân kết quả với `100%`.

Trong báo cáo hiện tại:

```text
Số câu đúng = 300 - 120 = 180
Accuracy = 180 / 300 = 0.6 = 60%
```

Một câu chỉ được tính đúng khi nhãn dự đoán trùng chính xác với
`expected_topic`. Accuracy cho cái nhìn tổng thể, nhưng không cho biết riêng
chủ đề nào bị bỏ sót hoặc bị dự đoán nhầm nhiều.

## 3. Precision theo chủ đề

Precision trả lời câu hỏi: **Trong các câu được dự đoán là chủ đề này, có bao
nhiêu câu thực sự thuộc chủ đề này?**

```text
Precision = TP / (TP + FP)
```

Precision thấp thường có nghĩa là bộ phân loại gán chủ đề đó quá thường xuyên
cho những câu không thuộc chủ đề.

## 4. Recall theo chủ đề

Recall trả lời câu hỏi: **Trong các câu thực sự thuộc chủ đề này, bộ phân loại
tìm đúng được bao nhiêu câu?**

```text
Recall = TP / (TP + FN)
       = TP / số câu thực tế thuộc chủ đề
```

Recall thấp thường có nghĩa là nhiều câu của chủ đề đó bị bỏ sót và gán sang
chủ đề khác.

## 5. F1-score theo chủ đề

F1-score là trung bình điều hòa của precision và recall. Chỉ số này thấp nếu
precision hoặc recall thấp:

```text
F1 = 2 × Precision × Recall / (Precision + Recall)
```

Công thức tương đương, tính trực tiếp từ TP, FP và FN:

```text
F1 = 2 × TP / (2 × TP + FP + FN)
```

Nếu precision và recall đều bằng 0, F1 được quy ước là `0`.

## 6. Ví dụ tính cho chủ đề Mentor

Đọc hàng `Mentor` trong ma trận nhầm lẫn hiện tại:

- Có `77` câu thực tế thuộc chủ đề Mentor.
- `38` câu trong số đó được dự đoán đúng là Mentor, nên `TP = 38`.
- Tổng cột Mentor là `64` câu được dự đoán là Mentor.
- Trong 64 câu dự đoán Mentor, có `64 - 38 = 26` câu thực tế thuộc chủ đề
  khác, nên `FP = 26`.
- Có `77 - 38 = 39` câu Mentor bị dự đoán thành chủ đề khác, nên `FN = 39`.

Từ đó:

```text
Precision_Mentor = 38 / (38 + 26) = 0.59375
Recall_Mentor    = 38 / (38 + 39) = 0.493506...
F1_Mentor        = 2 × 0.59375 × 0.493506... /
                   (0.59375 + 0.493506...) = 0.539007...
```

Các giá trị này tương ứng với mục `per_topic.Mentor` trong báo cáo. `support`
của Mentor là `77`, tức số câu có nhãn chuẩn Mentor; đây không phải một điểm
số chất lượng phân loại.

## 7. Macro-F1

Macro-F1 tính F1 riêng cho từng chủ đề rồi lấy trung bình cộng, không cân theo
số câu của từng chủ đề:

```text
Macro-F1 = (F1_1 + F1_2 + ... + F1_K) / K
```

Trong đó `K` là số chủ đề được đánh giá. Báo cáo hiện tại có 5 chủ đề:
`Dự án`, `Mentor`, `Lịch học`, `Cơ sở vật chất`, `Khác`.

```text
Macro-F1 =
  (F1_Dự án + F1_Mentor + F1_Lịch học
   + F1_Cơ sở vật chất + F1_Khác) / 5
  = 0.606551... = 60.66%
```

Macro-F1 giúp nhìn thấy chất lượng trên từng chủ đề công bằng hơn khi số câu
giữa các chủ đề không bằng nhau. Một chủ đề ít mẫu vẫn có trọng số bằng một
chủ đề nhiều mẫu.

## 8. Support và danh sách lỗi

- **Support** của một chủ đề là số câu có nhãn chuẩn thuộc chủ đề đó, tức tổng
  hàng tương ứng trong ma trận nhầm lẫn.
- **Mistakes** là các câu mà `predicted_topic` khác `expected_topic`. Mỗi mục
  nên được xem cùng ID, nội dung, nhãn chuẩn và nhãn dự đoán để phân tích
  nguyên nhân.
- Tổng số câu sai phải bằng tổng các ô ngoài đường chéo và bằng
  `sample_count - số câu đúng`.

Trong báo cáo hiện tại có 120 câu sai; do đó 120 cũng phải bằng tổng các ô
ngoài đường chéo của ma trận.

## 9. Thời gian xử lý

Báo cáo ghi thời gian xử lý bằng giây:

```text
elapsed_seconds = tổng thời gian chạy phần phân loại các câu
average_seconds_per_sample = elapsed_seconds / sample_count
```

Đây là chỉ số hiệu năng, không phải chỉ số độ chính xác. Khi so sánh hai bộ
phân loại, cần dùng cùng dữ liệu và nêu rõ môi trường cũng như phần thời gian
được tính. Với bộ phân loại LLM, cần nói rõ thời gian có bao gồm độ trễ mạng và
provider hay không.

## 10. Trường hợp mẫu số bằng 0 và làm tròn

Nếu không có câu nào được dự đoán thành một chủ đề (`TP + FP = 0`), precision
được đặt bằng `0`. Nếu tập đánh giá không có câu thực tế thuộc chủ đề đó
(`TP + FN = 0`), recall được đặt bằng `0`. Nếu precision và recall cùng bằng
`0`, F1 cũng bằng `0`. Đây là quy ước mà script đánh giá hiện tại sử dụng để
tránh chia cho 0.

Các giá trị trong JSON được lưu dưới dạng số thực để giữ độ chính xác tính
toán. Khi trình bày cho nhóm, có thể làm tròn đến hai chữ số thập phân theo
phần trăm; không làm tròn các giá trị trung gian trước khi tính Macro-F1.

## 11. Đọc nhanh báo cáo hiện tại

Trong `reports/keyword-evaluation-300.json`:

| Trường JSON | Ý nghĩa |
|---|---|
| `sample_count` | Tổng số câu được đánh giá |
| `accuracy` | Tỷ lệ dự đoán đúng, lưu theo dạng số từ 0 đến 1 |
| `macro_f1` | Trung bình F1 không trọng số giữa các chủ đề |
| `per_topic.<tên chủ đề>.support` | Số câu thực tế thuộc chủ đề |
| `per_topic.<tên chủ đề>.precision` | Precision của chủ đề |
| `per_topic.<tên chủ đề>.recall` | Recall của chủ đề |
| `per_topic.<tên chủ đề>.f1` | F1-score của chủ đề |
| `confusion_matrix` | Số câu theo từng cặp nhãn thực tế và nhãn dự đoán |
| `mistakes` | Chi tiết những câu dự đoán sai |
| `elapsed_seconds` | Tổng thời gian xử lý tính bằng giây |
| `average_seconds_per_sample` | Thời gian trung bình mỗi câu tính bằng giây |

Script hiện không báo cáo riêng weighted-F1, micro-F1 hoặc specificity; không
nên suy ra rằng các chỉ số đó đã được tính trong JSON.

## Tài liệu liên quan

- [Quy tắc dữ liệu và đánh giá phân loại chủ đề](./tieu-chi-danh-gia-danh-sach-chu-de.md)
- Script đánh giá: `scripts/evaluate_keyword_classifier.py`
- Báo cáo hiện tại: `reports/keyword-evaluation-300.json`
