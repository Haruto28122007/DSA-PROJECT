# D5 · Nhật ký tích hợp và kiểm chứng

Các thay đổi được thực hiện trên bản sao. Tên người theo phân công gốc, phần sửa do ChatGPT/Codex hỗ trợ theo yêu cầu của Duy.

| Phạm vi | Hiện tượng, nguyên nhân | Sửa và kiểm thử |
|---|---|---|
| Ân · MC1 | Trong main 0ff4f5b phần khởi tạo bucket đã đúng. Tuy nhiên engine gọi contains, values và len còn thiếu. Trình đọc JSON thử nghiệm nằm trong tầng lõi và dùng sai thư mục. | Bổ sung các hàm, giữ thứ tự chèn bằng danh sách khóa và bỏ phần nhập xuất thử trong lõi. Dùng CLI mục 2. test_hash_collision_resize kiểm tra va chạm A/E, cập nhật khóa và tăng dung lượng. |
| Dũng · MC2 | Bộ kiểm thử riêng cho heap còn thiếu. | Giữ thuật toán. So hai cách dựng với 10.000 mục theo mức, thời điểm, số thứ tự. Kiểm tra rỗng và một phần tử. |
| Thanh · ClinicEngine | Lỗi thụt lề khi import, thiếu Optional, hàm chuẩn hóa thiếu staticmethod. Hai biến đếm từng cho kết quả 1 và −1 khi nạp và hủy một ca. | Sửa khai báo và dùng duy nhất _waiting_count. Kiểm tra nạp hai lần, hủy hai lần, hoàn tất và gọi khi rỗng. |
| Thanh và Dũng | A và B cùng giờ, A trước. Đổi A từ 3 lên 1 rồi về 3 từng làm B được gọi trước. | Cố định số tiếp nhận. Loại mục cũ theo trạng thái và phiên bản, giữ thứ tự khi lọc heap, lưu và nạp. test_tie_update_and_compact và test_save_reload_tie. |
| Hải và Thanh | Hoàn tất A tại 200 rồi nhập B tại 100 làm lịch sử đảo thứ tự sau khi nạp lại. | Giữ đường thêm cuối thông thường. Khi nhập ngược thời gian thì sắp lại. test_history_out_of_order. |
| Hải · lưu trữ | JSON [null] từng gây TypeError. | Kiểm tra kiểu, bắt lỗi tại từng phần tử và đánh số từ 1. test_json_bad_record_index. |
| Duy và Hải · REQ-5 | CLI 15, web 20 làm mất kết quả đối với tên phổ biến. | Hai giao diện gọi engine lấy đủ kết quả, còn Trie trực tiếp mặc định 20. test_all_matches sử dụng 45 người trùng tên. |
| Duy · D5 | Dùng chung đối tượng làm phép đo thứ hai thấy hàng chờ đã đổi. | audit_demo.py mô phỏng kết quả A/B rồi A/A. Nạp JSON hai lần ngoài phần đo. Xem audit.txt. |

Kiểm chứng AI của nhóm cần được các thành viên tự chạy lại và xác nhận. Kết quả tự động đã lưu trong tests.txt và raw.csv. test_invalid_triage trước đây chỉ tạo bệnh nhân, nay kiểm tra cả thêm và cập nhật sai mức. test_mixed_queue_against_reference kết hợp 400 lượt thử cập nhật hoặc hủy rồi đối chiếu thứ tự gọi.
