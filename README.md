# Nhóm 09 · Quản lý hàng đợi và hồ sơ phòng khám

DASA230179 · Bản tích hợp 21/12/2026 · Python 3.10 trở lên, chỉ dùng thư viện chuẩn. Dữ liệu giả lập.

## Chạy thử trên Windows

Giải nén toàn bộ và mở thư mục chứa benchmark.py. Nhấp đúp CHAY.bat, chọn 1 để mở web, 2 để chạy CLI, 3 chạy kiểm thử hoặc 4 đo hiệu năng. Nếu không dùng Windows, mở terminal tại đây và chọn một trong các lệnh sau.

    python -m presentation.web_visualizer
    python -m presentation.cli_app
    python -m unittest discover -s tests -v
    python benchmark.py

Web chạy trên http://127.0.0.1:8080/ và dừng bằng Ctrl+C. Bấm Lưu JSON trước khi thoát web. CLI dùng mục 0 để lưu. Chỉ mở một giao diện tại một thời điểm để tránh ghi đè dữ liệu demo. Nạp lại sẽ bỏ các thay đổi chưa lưu. Chép data/demo.json thành data/clinic_records.json khi cần khôi phục 6 hồ sơ ban đầu.

## Demo trong 3 phút

1. Tìm “nguyễn v”. BN001 và BN002 trùng tên. Tra BN002 theo mã để xác nhận mức 1. Thử thêm lại BN002 và quan sát lỗi trùng.
2. Đổi BN001 từ 3 lên 1. Hai người cùng mức nhưng BN001 đến trước. Hủy BN002. Kiểm tra bảng heap có các mục cũ, giải thích status và version.
3. Gọi ca tiếp theo. Kết quả là BN001. Hoàn tất BN001 với ghi chú bất kỳ. Xem 5 ca gần nhất, chỉ có BN001. Gọi tiếp được BN003. Lưu, nạp lại và kiểm tra lịch sử.
4. Mở evidence/summary.csv, đối chiếu MC1 và MC2 ở hai quy mô. Giải thích lý do nạp hai lần, giới hạn của phép đo trên hàng chờ sạch.

## Tái lập kết quả

- data/records_10k.json và data/records_100k.json đã có sẵn. Chạy python generate_data.py khi muốn sinh lại. Khác với bộ demo, các tệp này chỉ dùng để đo.
- python benchmark.py ghi lại raw.csv, summary.csv và environment.txt trong evidence. Chạy trên bản sao nếu cần giữ minh chứng ban đầu. Thời gian thay đổi theo máy.
- python audit_demo.py tái hiện lỗi dùng chung đối tượng. evidence/tests.txt là log kiểm thử. D4 là mã nguồn ngay trong thư mục này.
- Mốc triển khai dùng patient_id cho một hồ sơ duy nhất. Không quản lý nhiều lượt độc lập trên cùng mã. D1 nêu ý tưởng ban đầu. Thứ tự tiếp nhận khi trùng giờ được tái tạo theo thứ tự dòng trong tệp, cần giữ nguyên thứ tự khi nhập dữ liệu ngoài.
- Chỉ sử dụng với dữ liệu giả trên máy cá nhân. Không dùng cho hồ sơ y tế thật.

## Nguồn và đóng góp

Kho gốc https://github.com/Haruto28122007/DSA-PROJECT tại 0ff4f5bb33b3a78af466c214cf22ca1fe18e4204. Tích hợp PR #2 e6815df20914dcb8cb84623ba21f19fb22985d37. Bản đóng gói cục bộ bổ sung mã sau commit, xem evidence/THAY_DOI.md. Lịch sử đóng góp gốc ở GitHub, không tạo commit thay thành viên. Phân công dự kiến ở D3. ChatGPT/Codex đã hỗ trợ soạn mã, sửa tích hợp, viết và chạy kiểm thử, đo hiệu năng, soạn tài liệu. Từng thành viên cần tự kiểm tra và giải trình phần mình.

Đề bài https://challenge.kmin.edu.vn/#ch00/group-project-requirement-final-v2

## Mã bệnh nhân và chú thích

Nhập bn01, Bn01 hay BN01 đều tạo mã BN01. Chương trình từ chối thêm lại mã đã tồn tại. Tên bệnh nhân vẫn giữ cách viết ban đầu. Khi nạp JSON/CSV có hai hồ sơ trùng mã sau chuẩn hóa, hãy sao lưu tệp và xác minh hai hồ sơ trước khi sửa mã. Xem [bảng thay đổi theo thành viên](evidence/THAY_DOI.md).

Bộ số liệu trong evidence là kết quả đo D5 trên Windows của Duy trước bản chuẩn hóa mã. Nếu cần báo cáo tốc độ của bản mới, hãy đo lại trên cùng máy và cập nhật D5.
