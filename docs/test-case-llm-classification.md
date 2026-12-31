# Test case: Phân loại góp ý bằng LLM và fallback

## 1. Mục tiêu

Kiểm tra luồng phân loại góp ý khi LLM phản hồi bình thường và khi LLM gặp lỗi. Xác nhận hệ thống dùng đúng nguồn phân loại, chuyển sang bộ từ khóa khi cần và vẫn tạo được góp ý.

## 2. Phạm vi

- Phân loại trực tiếp bằng LLM.
- Xử lý phản hồi LLM không hợp lệ.
- Chuyển sang phân loại từ khóa khi LLM gặp lỗi.
- Lưu góp ý cùng nguồn phân loại tương ứng.

## 3. Điều kiện kiểm thử

- Backend và cơ sở dữ liệu kiểm thử đang hoạt động.
- Cơ sở dữ liệu có các chủ đề hợp lệ, bao gồm chủ đề “Khác”.
- Khi kiểm tra LLM thật, cấu hình LLM đã được thiết lập trong môi trường kiểm thử; không ghi API key vào tài liệu.
- Khi kiểm tra các lỗi LLM, có thể mô phỏng phản hồi hoặc lỗi từ dịch vụ.
- Dùng dữ liệu kiểm thử, không đưa thông tin cá nhân vào nội dung góp ý.

## 4. Các test case

| ID     | Tình huống                           | Câu góp ý mẫu / thao tác                                                 | Kết quả mong đợi                                                                                                             |
| ------ | ------------------------------------ | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| LLM-01 | LLM phản hồi hợp lệ                  | Deadline dự án khá gấp, nhóm cần thêm thời gian để hoàn thiện công việc. | Góp ý được tạo thành công; chủ đề khớp phản hồi LLM; nguồn phân loại là `llm`                                                |
| LLM-02 | LLM trả chủ đề không thuộc danh sách | Góp ý chung về môi trường thực tập.                                      | Góp ý được tạo thành công; chủ đề được chuyển thành “Khác”; nguồn vẫn là `llm`                                               |
| LLM-03 | LLM không phản hồi đúng thời hạn     | Phòng học buổi chiều rất nóng và điều hòa thường xuyên bị hỏng. Mô phỏng timeout khi gọi dịch vụ. | Hệ thống chuyển sang phân loại từ khóa; góp ý vẫn được tạo; chủ đề là “Cơ sở vật chất”; nguồn là `keyword`; lỗi được ghi log |
| LLM-04 | LLM mất kết nối                      | Lịch học thay đổi sát ngày khiến em khó sắp xếp thời gian.               | Hệ thống chuyển sang phân loại từ khóa; góp ý vẫn được tạo; chủ đề là “Lịch học”; nguồn là `keyword`; lỗi được ghi log       |
| LLM-05 | LLM trả lỗi giới hạn yêu cầu         | Deadline dự án khá gấp, nhóm cần thêm thời gian để hoàn thiện công việc. | Hệ thống chuyển sang phân loại từ khóa; góp ý vẫn được tạo; chủ đề là “Dự án”; nguồn là `keyword`; lỗi được ghi log          |
| LLM-06 | LLM trả lỗi máy chủ                  | Mentor hướng dẫn nhiệt tình nhưng nên tổ chức thêm buổi hỏi đáp.         | Hệ thống chuyển sang phân loại từ khóa; góp ý vẫn được tạo; chủ đề là “Mentor”; nguồn là `keyword`; lỗi được ghi log         |
| LLM-07 | Phản hồi LLM không phải JSON hợp lệ  | Phòng học buổi chiều rất nóng và điều hòa thường xuyên bị hỏng.          | Lỗi được chuẩn hóa; hệ thống chuyển sang phân loại từ khóa; góp ý vẫn được tạo; nguồn là `keyword`                           |
| LLM-08 | Phản hồi LLM thiếu chủ đề            | Hôm nay thời tiết rất đẹp.                                               | Hệ thống chuyển sang phân loại từ khóa; góp ý vẫn được tạo; chủ đề là “Khác”; nguồn là `keyword`                             |
| LLM-09 | Từ khóa nhận diện được chủ đề        | Phòng học nóng, điều hòa bị hỏng.                                        | Chủ đề là “Cơ sở vật chất”; nguồn là `keyword`                                                                               |
| LLM-10 | Không từ khóa nào khớp               | Hôm nay thời tiết rất đẹp.                                               | Chủ đề là “Khác”; nguồn là `keyword`                                                                                         |
| LLM-11 | LLM chưa được cấu hình               | Mentor hướng dẫn nhiệt tình nhưng nên tổ chức thêm buổi hỏi đáp.         | Không gọi LLM; hệ thống phân loại bằng từ khóa; chủ đề là “Mentor”; nguồn là `keyword`                                       |

Các câu mẫu có thể nhập trên website để kiểm tra chủ đề và `topic_source`. Timeout, mất kết nối, lỗi HTTP, phản hồi sai định dạng hoặc thiếu chủ đề cần được mô phỏng ở dịch vụ LLM; chỉ nhập câu góp ý không tự tạo ra các lỗi này.

## 5. Kiểm tra chung sau mỗi lần gửi

1. Xác nhận yêu cầu tạo góp ý không bị lỗi khi LLM gặp sự cố.
2. Xác nhận nội dung và chủ đề được lưu đúng.
3. Xác nhận `topic_source` phản ánh phương pháp thực tế đã dùng.
4. Với lỗi LLM, kiểm tra log có ghi nhận lỗi và việc chuyển sang fallback.
5. Dọn dữ liệu kiểm thử khỏi cơ sở dữ liệu kiểm thử sau khi hoàn tất.

## 6. Phân biệt kết quả mong đợi

- LLM trả kết quả hợp lệ: `topic_source` là `llm`.
- LLM trả chủ đề ngoài danh sách nhưng phản hồi vẫn hợp lệ: chủ đề là “Khác”, `topic_source` vẫn là `llm`.
- LLM phát sinh lỗi hoặc chưa được cấu hình: hệ thống dùng từ khóa và `topic_source` là `keyword`.
- LLM gặp lỗi không đồng nghĩa với việc tạo góp ý thất bại; fallback phải cho phép hoàn tất luồng.
