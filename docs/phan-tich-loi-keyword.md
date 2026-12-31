# Phân tích sơ bộ các trường hợp phân loại sai

## 1. Phạm vi và cách dùng tài liệu

Phân tích này dựa trên 120 mục `mistakes` trong
`keyword-evaluation-300.json`, tương ứng bộ dữ liệu 300 câu. Mỗi cặp bên dưới
được hiểu là **nhãn chuẩn → nhãn dự đoán**.

Các nguyên nhân dưới đây là **giả thuyết ban đầu từ nội dung câu và hành vi
đếm từ khóa**, chưa phải kết luận đã được hai người xác nhận. Không sửa nhãn
chuẩn hoặc từ khóa chỉ dựa trên phân tích sơ bộ này. Hai người nên đánh giá độc
lập rồi ghi nhận ý kiến thống nhất ở phần 4.

## 2. Tổng hợp cặp nhầm lẫn

| Nhãn chuẩn → dự đoán | Số câu | Tỷ lệ trong 120 lỗi | Nhận định ban đầu |
|---|---:|---:|---|
| Mentor → Dự án | 32 | 26,7% | Câu về hướng dẫn, review hoặc phản hồi có thêm từ khóa dự án như `code`, `task`, `sprint`, `deadline`, `demo`. |
| Lịch học → Dự án | 21 | 17,5% | Câu nêu lịch/ca học nhưng đồng thời nhắc task, deadline, báo cáo, dự án; các tín hiệu dự án cạnh tranh hoặc lấn át tín hiệu lịch. |
| Cơ sở vật chất → Mentor | 16 | 13,3% | Thiết bị, phòng, tài khoản hoặc phần mềm được nhắc cùng hoạt động mentor, bài giảng, workshop hoặc thực hành. |
| Lịch học → Khác | 13 | 10,8% | Cách nói về giờ, ngày, buổi, thông báo hoặc việc đi học không trùng từ khóa lịch hiện có. Có cả câu không dấu. |
| Cơ sở vật chất → Dự án | 11 | 9,2% | Cơ sở vật chất là vấn đề chính nhưng câu có thêm ngữ cảnh code, demo, deadline hoặc quy trình dự án. |
| Lịch học → Mentor | 8 | 6,7% | Câu có hoạt động workshop, 1-1, hỏi đáp hoặc review với mentor, dù yêu cầu chính là đổi/xếp lịch. |
| Mentor → Khác | 5 | 4,2% | Ý kiến về cách hỗ trợ hoặc giao tiếp được diễn đạt gián tiếp, thiếu từ khóa nhận diện mentor. |
| Dự án → Khác | 4 | 3,3% | Câu về chia việc, yêu cầu, đề tài hoặc trải nghiệm sản phẩm nhưng không có từ khóa hiện được nhận diện. |
| Cơ sở vật chất → Khác | 3 | 2,5% | Vấn đề thiết bị/không gian được nói bằng cách mô tả hậu quả như dột nước, thiếu chỗ nghỉ, nhảy cầu dao. |
| Cơ sở vật chất → Lịch học | 3 | 2,5% | Cơ sở vật chất gây trễ ca hoặc lỡ giờ học; câu có tín hiệu của cả hai chủ đề. |
| Dự án → Mentor | 1 | 0,8% | Một câu về task kiểm thử có thêm yêu cầu mentor hướng dẫn. |
| Khác → Mentor | 1 | 0,8% | Câu hỏi quyền lợi hỗ trợ bị khớp với nghĩa rộng của từ `hỗ trợ`. Cần kiểm tra lại nhãn chuẩn và phạm vi chủ đề. |
| Mentor → Cơ sở vật chất | 1 | 0,8% | Câu về việc hỏi và được hướng dẫn có cụm “tìm trên mạng”, có thể kích hoạt từ khóa thiết bị/mạng. |
| Mentor → Lịch học | 1 | 0,8% | Câu về buổi 1-1 bị trùng lịch, có tín hiệu đồng thời của mentor và lịch. |
| **Tổng** | **120** | **100%** | 14 cặp nhầm lẫn. |

Ba cặp lớn nhất chiếm **69/120 lỗi (57,5%)**; sáu cặp lớn nhất chiếm
**101/120 lỗi (84,2%)**. Vì vậy, nên ưu tiên kiểm tra ranh giới giữa Mentor,
Dự án, Lịch học và Cơ sở vật chất trước.

## 3. Phân tích nguyên nhân và hướng kiểm tra

### 3.1. Từ khóa chung làm lấn át chủ đề chính

Các cặp Mentor → Dự án, Lịch học → Dự án và Cơ sở vật chất → Dự án thường
chứa nhiều chủ đề trong cùng một câu. Ví dụ, câu ID 201 có yêu cầu đổi ca học
nhưng nhắc họp dự án và deadline; câu ID 152 nói về mentor review code trước
buổi demo.

Bộ phân loại hiện chọn chủ đề có nhiều từ khóa khớp nhất; mỗi từ khóa khớp
đóng góp một lượt đếm. Do đó, từ khóa xuất hiện trong ngữ cảnh phụ có thể lấn
át nhu cầu chính của câu. Người review cần xác định **vấn đề/nguyện vọng chính**
theo quy tắc gán nhãn, không chỉ đếm số từ khóa. Nếu nhãn chuẩn phản ánh ý
chính, đây là hạn chế của cách chấm điểm; nếu nhãn chuẩn không phản ánh ý
chính, cần đánh dấu để người phụ trách dữ liệu xem xét.

### 3.2. Tín hiệu lịch học diễn đạt gián tiếp hoặc không dấu

Nhóm Lịch học → Khác có các cách nói như “ngày 01/01 có phải đi hay không”,
“bắt đầu lúc 8 giờ”, “buổi thứ Ba kết thúc muộn” hoặc câu hỏi nghỉ Tết viết
không dấu. Đây là tín hiệu về ngày/giờ/lịch nhưng không nhất thiết chứa cụm
hiện có như `lịch học`, `ca học` hoặc `đổi lịch`.

Ngoài ra, code hiện tại chỉ thử so khớp từ khóa đã bỏ dấu khi từ khóa có dấu
cách. Vì vậy, từ khóa một từ như `lịch` không được đối chiếu theo dạng không
dấu `lich`; đây là điểm kỹ thuật cần kiểm thử riêng với câu ID 26. Khi thêm
hỗ trợ không dấu, cần tránh khớp nhầm từ ngắn hoặc chuỗi con trong từ khác.

### 3.3. Câu có hai chủ đề hợp lý

Các cặp Cơ sở vật chất → Mentor, Lịch học → Mentor, Cơ sở vật chất → Lịch học
và Mentor → Cơ sở vật chất có thể chứa hai nhu cầu thật. Ví dụ: ID 255 nói
màn hình phòng lab bị mờ ảnh hưởng việc đọc bài giảng; ID 288 nói thang máy
khiến người học lỡ giờ. Cần thống nhất chủ đề chính theo bộ tiêu chí. Không
đổi nhãn chỉ để làm tăng điểm của classifier.

### 3.4. Thiếu từ khóa diễn đạt tương đương

Các câu Mentor → Khác, Dự án → Khác và Cơ sở vật chất → Khác mô tả ý bằng hậu
quả hoặc cách nói đời thường thay vì từ khóa trực tiếp. Ví dụ: ID 70 nói ngại
hỏi vì bị chê; ID 44 nói chia việc không đều; ID 18 mô tả nước mưa dột vào chỗ
ngồi. Nếu hai người xác nhận nhãn chuẩn đúng, đây có thể là trường hợp cần bổ
sung cụm từ đồng nghĩa hoặc xử lý ngữ cảnh.

### 3.5. Từ khóa quá rộng và nhãn `Khác`

Một số từ khóa như `hỗ trợ`, `mạng`, `phòng`, `họp` có thể xuất hiện ở ngữ
cảnh không đại diện cho chủ đề mà từ khóa đó đang gán. Kiểm tra ID 95
(`Khác → Mentor`) và ID 65 (`Mentor → Cơ sở vật chất`) để xác định từ nào thực
sự kích hoạt nhãn dự đoán. Nếu nhãn `Khác` được dùng cho nội dung thuộc chính
sách/quyền lợi chưa nằm trong bốn chủ đề, cần kiểm tra quy tắc gán nhãn trước
khi xem đây là lỗi mô hình.

## 4. Bảng đối chiếu cho hai người

Danh sách đầy đủ 120 câu, gồm ID, nội dung, nhãn chuẩn và nhãn dự đoán, nằm
trong mảng `mistakes` của `keyword-evaluation-300.json`. Mỗi người nên ghi
đánh giá riêng theo các trường sau:

| Trường | Cách ghi |
|---|---|
| Nhãn chuẩn có hợp lý không? | Có / Không / Chưa rõ |
| Chủ đề chính theo người review | Một trong năm nhãn hoặc “cần thống nhất” |
| Nguyên nhân chính | Thiếu từ khóa / từ khóa quá rộng / nhiều chủ đề / cách diễn đạt hoặc không dấu / nhãn chuẩn cần review / khác |
| Bằng chứng trong câu | Từ hoặc cụm thể hiện vấn đề chính |
| Đề xuất | Bổ sung cụm từ / giới hạn hoặc bỏ từ khóa / sửa cách xử lý ưu tiên / giữ nguyên / review nhãn |
| Mức chắc chắn | Cao / Vừa / Thấp |

Để đối chiếu công bằng:

1. Hai người đọc độc lập các câu sai và ghi ý kiến trước khi xem kết luận của
   nhau.
2. Dùng cùng quy tắc gán nhãn chủ đề; ưu tiên vấn đề/nguyện vọng chính của câu.
3. Sau đó so sánh nhãn chủ đề chính, nguyên nhân và đề xuất; đánh dấu mọi bất
   đồng thay vì tự chọn một ý kiến.
4. Cùng xem lại các bất đồng. Nếu nhãn chuẩn có thể sai hoặc chưa rõ, chuyển
   cho người phụ trách dữ liệu quyết định; không tự sửa nhãn trong bộ test.
5. Chỉ sau khi thống nhất mới sửa từ khóa/quy tắc. Chạy lại đánh giá và ghi
   rõ phiên bản thay đổi.

## 5. Ưu tiên cải tiến sau khi review

1. Chốt các trường hợp nhãn chuẩn mơ hồ hoặc không thống nhất.
2. Xem lại từ khóa chung gây nhầm lẫn giữa Mentor và Dự án, đặc biệt các từ
   liên quan đến `code`, `task`, `hướng dẫn`, `review`, `deadline` và `demo`.
3. Bổ sung các tín hiệu lịch học về ngày, giờ, thông báo, đi học/nghỉ học; bổ
   sung biến thể không dấu với kiểm thử chống khớp nhầm.
4. Tách tín hiệu “vấn đề cơ sở vật chất” khỏi hoạt động được thực hiện trên
   thiết bị/phòng đó; tránh để từ khóa ngữ cảnh như mentor hoặc dự án quyết
   định nhãn khi nhu cầu chính là thiết bị.
5. Chạy lại bộ 300 câu để so sánh, nhưng không xem điểm trên cùng bộ đã dùng
   chỉnh từ khóa là bằng chứng độc lập cho khả năng tổng quát hóa. Cần thêm
   một tập câu mới, được gán nhãn và giữ riêng để kiểm chứng.

## 6. Kết luận sơ bộ

Các lỗi chủ yếu không phải chỉ do thiếu từ khóa đơn lẻ: nhiều câu có nhiều chủ
đề cùng lúc, còn thuật toán hiện tại dựa vào đếm khớp và không xác định ý chính.
Trước khi sửa luật, hai người cần thống nhất các trường hợp giao thoa và rà
nhãn chuẩn. Phân tích này **chưa xác nhận** rằng bất kỳ từ khóa cụ thể nào cần
thêm/bỏ, và chưa chứng minh có thể đạt ngưỡng Accuracy hoặc F1 trên 80%.

## 7. Bảng ghi kết quả từng trường hợp

Đã tạo [bảng CSV 120 trường hợp sai](./keyword-error-review.csv) từ mảng
`mistakes` của báo cáo đánh giá. Mỗi dòng có ID, nội dung, nhãn chuẩn, nhãn dự
đoán, gợi ý nguyên nhân sơ bộ và các cột để Người 1/Người 2 ghi kết quả review,
đề xuất và trạng thái đối chiếu.

Các gợi ý trong CSV do phân tích sơ bộ tạo ra, **không phải kết luận của Người
1**. Người 1 cần tự điền các cột của mình sau khi xem từng câu; Người 2 ghi
đánh giá độc lập trước khi hai người đối chiếu. Hiện các cột kết luận của cả
hai người vẫn để trống và trạng thái mỗi dòng là `Chưa review`.
