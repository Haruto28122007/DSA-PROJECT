# Hướng dẫn đọc các thay đổi theo thành viên

Tên chỉ phạm vi phụ trách. Các chú thích và bản sửa mã bệnh nhân do ChatGPT/Codex hỗ trợ. Mốc so sánh D9 là main 0ff4f5b và PR #2 e6815df của Duy. Bản sửa mới lấy sáu gói ZIP Duy gửi ngày 22/12 làm đầu vào.

- Tìm `[D9` trong VS Code để xem những phần đã tích hợp trước đây. Với tệp mới, chú thích đầu tệp có thể áp dụng cho cả lớp.
- Tìm `[MÃ IN HOA` để xem thay đổi lần này. Chỉ chuẩn hóa patient_id bằng strip().upper(). Không thay đổi cách tìm theo dấu tiếng Việt.
- Các tệp __init__.py rỗng chỉ đánh dấu package. Không chèn chú thích vào JSON, CSV hay log đo để tránh thay đổi định dạng.

| Phần việc | Đã bổ sung hoặc chỉnh khi tích hợp D9 | Sửa lần này |
|---|---|---|
| Ân | hash_table.py giữ thứ tự khóa, thêm contains, values và len. Bỏ chương trình đọc thử tệp ở tầng lõi. | put, get và contains dùng cùng hàm chuẩn hóa. put vẫn cho phép cập nhật khóa. add_patient chịu trách nhiệm từ chối hồ sơ trùng. |
| Duy | Giữ bốn tệp Python của PR #2. Hai bộ dữ liệu và ba tệp minh chứng đi kèm. | trie.py chuẩn hóa mã khi chèn, test_duy.py kiểm tra chèn lại bằng mã thường. Giữ nguyên benchmark.py và generate_data.py. JSON đo được thu gọn khoảng trắng để tải lên web. |
| Thanh | Thêm models.py, đồng bộ bộ đếm, thứ tự tiếp nhận và cơ chế bỏ mục cũ trong clinic_engine.py. Hoàn thiện test_invalid_triage và thêm các test sau đó trong test_clinic.py. | models.py định nghĩa normalize_patient_id. Engine áp dụng trước khi kiểm tra trùng, tìm và quét đối chứng. Mở rộng test chuẩn hóa và hủy. |
| Hải | Giữ HTML/CSS gốc. Chỉnh cách nạp, kiểm tra mục cũ và tìm kiếm trên Web/CLI, kiểm tra lỗi tệp. Bổ sung test_interfaces.py, demo.json và clinic_records.json. | storage.py chặn mã trùng khi nạp tệp cũ. Kiểm tra Web và CLI bằng mã thường. |
| Dũng | min_heap.py gốc giữ nguyên. Bổ sung test_regression.py chung cho kiểm thử heap, bảng băm, dữ liệu và tìm kiếm. | Kiểm tra khóa khác hoa/thường sau khi bảng băm tăng dung lượng. |
| Nhóm trưởng | Thêm CHAY.bat, audit_demo.py, hướng dẫn và minh chứng kiểm thử. | Chú thích menu và ví dụ sao chép nông. Cập nhật log kiểm thử và tài liệu. |

## Kiểm tra nhanh

1. Thêm bn999 qua Web hoặc CLI. Mã trả về phải là BN999.
2. Nhập Bn999 với tên khác. Chương trình báo trùng và giữ nguyên hồ sơ đầu.
3. Tra bn999, đổi mức bằng bN999, lưu rồi nạp lại. Kiểm tra mã trong tệp là BN999.
4. Với tệp cũ có bn999 và BN999, chương trình báo lỗi khi nạp. Không tự gộp hồ sơ hoặc tự ghi lại tệp. Dữ liệu hợp lệ viết thường sẽ được lưu dưới dạng in hoa vào lần lưu tiếp theo.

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
