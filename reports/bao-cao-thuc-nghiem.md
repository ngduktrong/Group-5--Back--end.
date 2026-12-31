# Báo cáo kết quả thực nghiệm

> **User story:** Là Product Owner, tôi muốn biết LLM tốt hơn bao nhiêu để
> quyết định có đáng dùng không.

## 1. Tóm tắt cho Product Owner

Để trả lời nhận xét rằng độ chính xác còn thấp, phần so sánh chính dưới đây
dùng **keyword v2 và LLM trên cùng 92 câu test giữ riêng**, theo phép chia
phân tầng cố định của nhóm:

- Keyword v2 đạt Accuracy **79,35%** (73/92) và Macro-F1 **79,25%**.
- LLM đạt Accuracy **75,00%** (69/92) và Macro-F1 **78,90%**, khi tính 6 request
  lỗi là không có dự đoán hợp lệ.
- Như vậy, trên phép so sánh end-to-end này, LLM thấp hơn keyword v2 **4,35
  điểm phần trăm Accuracy** và **0,35 điểm phần trăm Macro-F1**.
- Nếu chỉ tính 86 request LLM thành công, Accuracy là **80,23%** (69/86),
  nhỉnh hơn keyword v2 **0,88 điểm phần trăm**; nhưng đây là chỉ số phụ vì đã
  loại 6 request lỗi. Tỷ lệ lỗi trên tập test là **6/92 (6,52%)**.
- Hai người đã đối chiếu 120 trường hợp lỗi của keyword cũ: 116 thống nhất, 3
  còn bất đồng và 1 cần người phụ trách xác nhận.

**Khuyến nghị:** Kết quả hiện tại chưa chứng minh LLM tốt hơn keyword v2 khi
tính cả lỗi request. Keyword v2 đạt kết quả tương đương hoặc tốt hơn trong
lần test này và không phụ thuộc provider; LLM chỉ nhỉnh hơn nhẹ nếu chỉ xét
phản hồi thành công. Thời gian chạy keyword v2 riêng trên tập test chưa được
ghi nhận. Chưa có số liệu chi phí, và kết quả 92 câu chưa đủ để kết luận tổng
quát. Nên giữ keyword v2 làm phương án hiện có, đồng thời đánh giá thêm cách
giảm lỗi/quota và chạy lại trên dữ liệu holdout mới trước khi quyết định thay
thế.

## 2. Thiết lập thực nghiệm

| Hạng mục | Giá trị |
|---|---|
| Dataset | `tests/data/eval_200.csv` (tên file cũ; có 300 câu) |
| Phạm vi so sánh chính | Tập test phân tầng 92/300 câu, cùng ID cho hai phương pháp |
| Cách chia | 70% dev / 30% test theo chủ đề; seed `20261230` |
| Bộ phân loại từ khóa | Keyword v2 (commit `a421d1d`) |
| LLM nhóm dùng trong lần thực nghiệm | `gemini-3.5-flash-lite` |
| Phiên bản prompt | `topic_prompt_v1` |
| Số mẫu so sánh | 92 |
| Request LLM lỗi trong 92 câu test | 6: 4 lỗi HTTP 429, 2 lỗi HTTP 503 |
| Báo cáo dự đoán LLM nguồn | `reports/classifier-comparison-300-live.json` |
| Cách lấy dự đoán LLM cho phép so sánh | Lọc các ID thuộc tập test 92 từ lần chạy live 300 câu; không gửi request mới |

Tập test được tạo bởi `scripts/evaluate_split.py` với seed cố định và được giữ
riêng khi tinh chỉnh keyword v2. Dự đoán LLM được ghép theo ID với đúng các câu
test này. Request lỗi được giữ trong mẫu số khi tính Accuracy end-to-end.
Phép so sánh này dùng lại kết quả LLM live đã có, không phải lần chạy LLM mới.

## 3. Bảng so sánh tổng quan

| Chỉ số | Keyword v2 | LLM | Chênh lệch LLM − Keyword v2 |
|---|---:|---:|---:|
| Số câu đánh giá | 92 | 92 | — |
| Dự đoán đúng | 73 | 69 | −4 câu |
| Accuracy end-to-end | 79,35% | 75,00% | **−4,35 điểm %** |
| Macro-F1 | 79,25% | 78,90% | **−0,35 điểm %** |
| Request lỗi | Không áp dụng | 6/92 (6,52%) | — |
| Accuracy LLM chỉ trên request thành công | Không áp dụng | 80,23% (69/86) | +0,88 điểm % so với keyword v2 |

Trong 92 mẫu LLM có 69 câu đúng, 17 câu có nhãn nhưng sai và 6 request lỗi.
Accuracy end-to-end giữ cả 6 lỗi trong mẫu số; Accuracy 80,23% chỉ trên request
thành công được nêu riêng để tham khảo, không dùng làm kết quả triển khai.

### Kết quả 300 câu trước đây — baseline keyword cũ

Lần chạy ban đầu dùng bộ phân loại keyword cũ, không phải keyword v2. Kết quả
trên toàn bộ 300 câu là keyword cũ Accuracy **60,00%** / Macro-F1 **60,66%**,
LLM Accuracy **78,33%** / Macro-F1 **80,46%** với 13/300 request lỗi. Đây là
kết quả lịch sử trên toàn bộ dữ liệu và **không so trực tiếp** với kết quả
keyword v2 ở tập test 92 câu, vì phiên bản keyword và phạm vi mẫu khác nhau.

## 4. Biểu đồ so sánh

![Biểu đồ so sánh Keyword v2 và LLM trên cùng tập test 92 câu](./comparison.svg)

## 5. So sánh theo chủ đề

Precision, Recall và F1 được tính theo từng chủ đề. Số phần trăm đã làm tròn
đến hai chữ số.

| Chủ đề | Support | Keyword v2 P / R / F1 | LLM P / R / F1 | Chênh lệch F1 |
|---|---:|---:|---:|---:|
| Cơ sở vật chất | 19 | 93,33 / 73,68 / 82,35% | 93,75 / 78,95 / 85,71% | +3,36 điểm % |
| Lịch học | 22 | 82,61 / 86,36 / 84,44% | 86,36 / 86,36 / 86,36% | +1,92 điểm % |
| Dự án | 18 | 68,18 / 83,33 / 75,00% | 65,00 / 72,22 / 68,42% | −6,58 điểm % |
| Mentor | 24 | 88,89 / 66,67 / 76,19% | 73,68 / 58,33 / 65,12% | −11,08 điểm % |
| Khác | 9 | 64,29 / 100,00 / 78,26% | 88,89 / 88,89 / 88,89% | +10,63 điểm % |

`P / R / F1` lần lượt là Precision, Recall và F1-score. Macro-F1 là trung bình
không trọng số của F1 ở năm chủ đề.

### Diễn giải

- Trên tập test này, LLM có F1 cao hơn ở Cơ sở vật chất, Lịch học và Khác;
  keyword v2 có F1 cao hơn ở Dự án và Mentor.
- F1 của Dự án và Mentor thấp hơn 80% ở cả hai phương pháp; kết quả chưa đồng
  đều giữa các nhãn.
- Không phương pháp nào vượt 80% ở cả Accuracy và Macro-F1 end-to-end trên
  tập test: keyword v2 đạt 79,35% / 79,25%, LLM đạt 75,00% / 78,90%.
- Accuracy LLM trên request thành công đạt 80,23%, nhưng không tính 6 lỗi
  request; cần ưu tiên độ ổn định thay vì chỉ nhìn chỉ số này.

## 6. Thời gian và chi phí vận hành

Ở lần chạy live cũ trên 300 câu, xử lý toàn bộ mất khoảng 29 phút với LLM và
0,068 giây với bộ từ khóa cũ. Đây không phải phép đo thời gian của keyword v2
trên 92 câu; script chia test không ghi thời gian chạy, nên không suy rộng các
con số này sang phép so sánh chính. Thời gian LLM bao gồm độ trễ request/
response; kết quả có thể thay đổi theo mạng, provider, quota, tải hệ thống và
cấu hình retry.

Chưa có dữ liệu giá model, token đầu vào/đầu ra hoặc hóa đơn provider. Vì vậy,
báo cáo **không ước tính chi phí tiền tệ**. Trước khi quyết định triển khai,
cần lấy giá provider và token thực tế, ước tính số lượng feedback theo tháng,
đồng thời xem xét quyền riêng tư dữ liệu gửi ra dịch vụ bên ngoài.

## 7. Phân tích các trường hợp phân loại sai

Hai người đã review độc lập và đối chiếu 120 trường hợp keyword cũ (v1) phân
loại sai trên toàn bộ 300 câu. Đây là phân tích baseline lịch sử, không phải
danh sách 19 lỗi keyword v2 trên tập test 92 câu. Theo cột trạng thái trong
[bảng review đầy đủ](./keyword-error-review.csv):

- **116/120** trường hợp được đánh dấu `Đã đối chiếu - thống nhất`.
- **3/120** trường hợp còn bất đồng: ID 31, 175, 198.
- **1/120** trường hợp cần người phụ trách xác nhận: ID 235.

Đây là phân tích các lỗi của **bộ từ khóa**, không phải 120 lỗi của LLM. Bảng
CSV giữ nội dung nhận định, đề xuất của từng người và trạng thái từng trường
hợp.

### Các nhóm nhầm lẫn chính sau đối chiếu

| Nhãn chuẩn → Keyword dự đoán | Số trường hợp | Nguyên nhân được hai người ghi nhận |
|---|---:|---|
| Mentor → Dự án | 32 | Câu về hướng dẫn/phản hồi đồng thời chứa từ khóa code, task, sprint hoặc demo; tín hiệu dự án lấn át chủ đề hỗ trợ. |
| Lịch học → Dự án | 21 | Từ khóa task, báo cáo, deadline hoặc dự án cạnh tranh với yêu cầu chính về lịch. |
| Cơ sở vật chất → Mentor | 16 | 15 câu nêu thiết bị/phòng/tài khoản nhưng có bối cảnh mentor, bài giảng hoặc workshop; ID 235 còn cần xác nhận vì liên quan hướng dẫn chấm công trên phần mềm. |
| Lịch học → Khác | 13 | Ngày, giờ, nghỉ hoặc đổi buổi được diễn đạt gián tiếp/không dấu, thiếu tín hiệu lịch mà bộ từ khóa nhận ra. |
| Cơ sở vật chất → Dự án | 11 | Vấn đề thiết bị/phòng đi cùng từ khóa code, sản phẩm, deadline hoặc demo. |
| Lịch học → Mentor | 8 | Câu nêu thời gian/ca học đồng thời nhắc mentor, 1-1, workshop hoặc review. |
| Mentor → Khác | 5 | Nhu cầu hỗ trợ/giao tiếp được diễn đạt gián tiếp hoặc thiếu cụm nhận diện mentor. |
| Dự án → Khác | 4 | Phân công, yêu cầu, khối lượng hoặc sản phẩm được diễn đạt bằng cụm ít đặc trưng. |
| Cơ sở vật chất → Khác | 3 | Vấn đề được kể qua hậu quả/cách nói đời thường thay vì gọi trực tiếp thiết bị hoặc không gian. |
| Cơ sở vật chất → Lịch học | 3 | Trục trặc cơ sở vật chất gây trễ giờ/lỡ ca, khiến tín hiệu lịch cạnh tranh. |
| Các cặp còn lại | 4 | Mỗi cặp 1 trường hợp; gồm các tín hiệu chéo về mạng/thiết bị, hỗ trợ quyền lợi, lịch hẹn mentor và yêu cầu dự án có nhắc mentor. |
| **Tổng** | **120** |  |

Ba cặp xuất hiện nhiều nhất chiếm **69/120 (57,5%)** lỗi keyword. Điều này
cho thấy điểm yếu chính là các câu có nhiều chủ đề cùng lúc trong khi bộ
keyword dựa trên đếm từ khớp, chưa xác định được vấn đề/nguyện vọng chính.

### Các trường hợp còn chờ quyết định

| ID | Nhãn chuẩn đang giữ | Keyword dự đoán | Nội dung cần chốt |
|---:|---|---|---|
| 31 | Lịch học | Khác | Người 1 chưa chắc yêu cầu ghi hình buổi training thuộc Lịch học hay Mentor; cần thống nhất quy tắc cho yêu cầu ghi hình/bỏ lỡ buổi. |
| 175 | Mentor | Lịch học | Bất đồng liệu trọng tâm là hoạt động 1-1 với mentor hay yêu cầu sắp xếp lại giờ vì trùng lịch. |
| 198 | Mentor | Dự án | Bất đồng liệu trọng tâm là buổi hỏi đáp với mentor hay yêu cầu chuyển khung giờ do trùng ca học. |
| 235 | Cơ sở vật chất | Mentor | Cần người phụ trách xác nhận phạm vi chủ đề: hướng dẫn chấm công trên phần mềm thuộc Cơ sở vật chất, Mentor hay Khác. |

Hiện chưa sửa các nhãn chuẩn này; cần chốt quy tắc và xác nhận trước khi thay
nhãn hoặc điều chỉnh classifier. Phân tích lỗi chi tiết và đề xuất cho từng
câu được lưu trong CSV.

## 8. Hạn chế và bước tiếp theo

1. So sánh hiện tại có 92 câu test. Cần đánh giá trên bộ holdout mới, đủ lớn và
   đại diện hơn để xác nhận khả năng tổng quát hóa.
2. Có 6 request lỗi LLM trong 92 câu test: 4 lỗi HTTP 429 và 2 lỗi HTTP 503.
   Trên toàn bộ lần chạy live 300 câu trước đó có 13 lỗi (9 lỗi 429, 4 lỗi
   503). Cần kiểm tra quota/availability và chạy lại; không gộp lỗi thành nhãn
   `Khác`.
3. Đã đối chiếu 120 lỗi keyword; cần xử lý 3 bất đồng (ID 31, 175, 198) và xin
   người phụ trách xác nhận ID 235. Sau đó mới quyết định thay đổi nhãn chuẩn
   hoặc quy tắc phân loại; không sửa nhãn chỉ để tăng điểm.
4. Cần đo token, chi phí thật, độ trễ p95 và thời gian người dùng chờ trên một
   đợt chạy mới.
5. Nên chạy LLM mới trên đúng tập holdout hoặc tập mới với đủ quota, ghi lại
   đúng model/prompt và xử lý lỗi theo cùng quy tắc. Nếu cần giảm chi phí/độ
   trễ, có thể đánh giá phương án keyword trước, chỉ gọi LLM cho trường hợp độ
   tin cậy thấp; cần đo riêng phương án kết hợp trước khi kết luận.

## 9. Kết luận

Trên cùng tập test 92 câu, keyword v2 đạt Accuracy **79,35%** và Macro-F1
**79,25%**; LLM đạt **75,00%** và **78,90%** khi tính cả lỗi request. LLM chỉ
đạt Accuracy **80,23%** nếu loại 6 request lỗi khỏi mẫu số, nên đây không phải
chỉ số end-to-end. Kết quả này chưa cho thấy LLM tốt hơn keyword v2 trong vận
hành thực tế; LLM có thể nhỉnh hơn nhẹ trên các request thành công nhưng có
thêm lỗi provider và chưa có dữ liệu chi phí. Nên giữ keyword v2 làm baseline,
khắc phục độ ổn định của LLM và tiếp tục đánh giá trên tập holdout mới trước
khi quyết định thay thế.

### Nguồn

- `reports/classifier-comparison-300-live.json`
- `scripts/evaluate_split.py` và `app/services/keyword_classifier.py` từ commit
  `a421d1d` (split cố định, seed `20261230`)
- `tests/data/eval_200.csv`
