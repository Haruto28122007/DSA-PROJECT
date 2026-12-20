
Vậy bắt đầu phần Unit Test đi, bạn hướng dẫn tôi từng bước tự code bằng Python và giải thích chi tiết từng dòng nhé. và unit test sẽ đưa lên đâu
Bây giờ chúng ta bắt đầu Unit Test – phần tiếp theo của D4 và D5. Mình sẽ hướng dẫn bạn tự code từ đầu, giải thích từng dòng để bạn có thể hiểu và tự bảo vệ trước thầy.

Chúng ta sẽ sử dụng thư viện unittest có sẵn trong Python, không cần cài đặt thêm.

1. Unit Test là gì?
Unit Test (kiểm thử đơn vị) là việc viết các đoạn code để tự động kiểm tra xem một chức năng có hoạt động đúng như mong đợi hay không.

Ví dụ, trong ClinicEngine, bạn có hàm:

def cancel_patient(self, patient_id):

Theo D2 của bạn, khi hủy lượt thành công thì:

Trạng thái chuyển từ WAITING sang CANCELLED.
Phiên bản version tăng thêm 1.
Bệnh nhân không được gọi khám nữa.
Hồ sơ bệnh nhân vẫn được lưu.
Hàm trả về True.
Unit Test sẽ giúp bạn tự động kiểm tra những điều trên.

Nếu kết quả thực tế khác kết quả mong đợi, chương trình kiểm thử sẽ báo lỗi.

2. Unit Test sẽ đưa lên đâu?
Theo cấu trúc dự án mẫu nhóm trưởng đã gửi, Unit Test được đặt trong thư mục tests trên GitHub của nhóm.

clinic_dsa_project/
│
├── dsa_core/
│   ├── clinic_engine.py
│   ├── hash_table.py
│   ├── min_heap.py
│   ├── models.py
│   ├── trie.py
│   └── history_buffer.py
│
├── tests/
│   ├── __init__.py
│   └── test_clinic_dsa.py    ← Phần Unit Test của bạn
│
├── benchmark/
├── persistence/
├── presentation/
└── README.md
Nếu GitHub của nhóm đã có test_clinic_dsa.py, bạn bổ sung code vào đó theo phân công.

Nếu chưa có, bạn có thể tạo file này trong thư mục tests.

Bạn không viết Unit Test bên trong clinic_engine.py.

3. Những Unit Test bạn cần xây dựng
Mình đề xuất chia thành các nhóm sau để dễ thực hiện.

STT	Tên hàm kiểm thử	Nội dung
1	test_empty_queue	Gọi khám khi hàng đợi rỗng
2	test_duplicate_patient_id	Thêm trùng mã bệnh nhân
3	test_patient_not_found	Tra cứu bệnh nhân không tồn tại
4	test_priority_order	Kiểm tra thứ tự ưu tiên
5	test_same_priority	Cùng mức ưu tiên, xét giờ đến
6	test_update_triage	Thay đổi mức ưu tiên
7	test_invalid_triage	Nhập mức ưu tiên không hợp lệ
8	test_same_triage	Nhập lại mức ưu tiên hiện tại
9	test_cancel_patient	Hủy lượt chờ
10	test_cancel_twice	Hủy một bệnh nhân hai lần
11	test_update_after_cancel	Cập nhật sau khi hủy
12	test_lazy_deletion	Bỏ qua bản ghi hết hiệu lực
13	test_versioning	Kiểm tra phiên bản
14	test_compact_heap	Kiểm tra dựng lại heap
Đây là danh sách đề xuất dựa trên yêu cầu và code của nhóm. Chúng ta sẽ làm lần lượt, sau đó bổ sung kiểm thử cho REQ-4 và REQ-5 nếu cần trong bộ test chung.

4. Bước 1 – Tạo file Unit Test
Bạn mở thư mục dự án bằng VS Code.

Sau đó:

Tìm thư mục tests.
Nếu chưa có thì tạo bằng New Folder.
Nhấn chuột phải vào thư mục tests.
Chọn New File.
Đặt tên test_clinic_dsa.py.
Nếu đã có file này thì mở ra và kiểm tra nội dung trước để tránh ghi đè code có sẵn.

5. Bước 2 – Khởi tạo bộ kiểm thử
Trước tiên, bạn tự gõ đoạn code sau.

import unittest
from dsa_core.clinic_engine import ClinicEngine


class TestClinicEngine(unittest.TestCase):

    def setUp(self):
        self.engine = ClinicEngine()

Giải thích chi tiết từng dòng
Dòng 1
import unittest

Nhập thư viện kiểm thử có sẵn trong Python.

Thư viện này cung cấp các công cụ để:

Kiểm tra hai giá trị có bằng nhau không.
Kiểm tra kết quả đúng hoặc sai.
Kiểm tra giá trị None.
Kiểm tra chương trình có phát sinh ngoại lệ đúng mong đợi không.
Tự động chạy nhiều bài kiểm thử.
Dòng 2
from dsa_core.clinic_engine import ClinicEngine

Lấy class ClinicEngine từ file clinic_engine.py nằm trong thư mục dsa_core.

Trong đó:

Thành phần	Ý nghĩa
from	Lấy từ
dsa_core	Tên thư mục
clinic_engine	Tên file Python, bỏ đuôi .py
import ClinicEngine	Nhập class cần kiểm thử
Nhờ dòng này, bạn có thể sử dụng những hàm đã viết trong D4.

Ví dụ:

self.engine.update_triage()
self.engine.cancel_patient()
self.engine.call_next_patient()

Khi gọi thực tế, bạn cần truyền đủ tham số cho từng hàm.

Dòng 3
class TestClinicEngine(unittest.TestCase):

Khai báo một class chứa các hàm kiểm thử.

TestClinicEngine là tên class do bạn đặt.
unittest.TestCase là class có sẵn của thư viện unittest.
Class của bạn kế thừa các phương thức kiểm thử từ unittest.TestCase.
Nhờ cơ chế kế thừa, bạn có thể sử dụng những hàm như:

self.assertEqual()
self.assertTrue()
self.assertFalse()
self.assertIsNone()

Chúng ta sẽ học từng hàm khi sử dụng.

Dòng 4
def setUp(self):

Đây là hàm đặc biệt của unittest.

Python sẽ tự động gọi hàm này trước mỗi bài kiểm thử.

Chú ý viết đúng chữ U in hoa trong setUp.

Dòng 5
self.engine = ClinicEngine()

Khởi tạo một đối tượng ClinicEngine mới để thực hiện kiểm thử.

Khi đó, hệ thống sẽ có:

Hash Table rỗng.
Min-Heap rỗng.
Trie rỗng.
History Buffer rỗng.
Số bệnh nhân đang chờ bằng 0.
Tại sao cần setUp()?
Giả sử bạn có ba bài kiểm thử.

Bài kiểm thử	Thao tác	Trạng thái ban đầu
Test 1	Thêm 5 bệnh nhân	Hệ thống rỗng
Test 2	Hủy bệnh nhân	Hệ thống rỗng
Test 3	Gọi khám khi không có bệnh nhân	Hệ thống rỗng
Nếu sử dụng chung một đối tượng mà không khởi tạo lại, dữ liệu của Test 1 có thể ảnh hưởng đến Test 2 và Test 3.

setUp() giúp các bài kiểm thử độc lập với nhau.

6. Bước 3 – Viết Unit Test đầu tiên
Chúng ta bắt đầu bằng trường hợp đơn giản nhất trong D1 của bạn.

Gọi khám khi hàng đợi rỗng.

Trước khi code, bạn cần xác định ba yếu tố.

Yếu tố	Nội dung
Điều kiện ban đầu	Không có bệnh nhân đang chờ
Thao tác	Gọi call_next_patient()
Kết quả mong đợi	Trả về None
Bây giờ bạn viết tiếp bên dưới hàm setUp().

    def test_empty_queue(self):
        result = self.engine.call_next_patient()

        self.assertIsNone(result)

Giải thích từng dòng
Dòng 1
def test_empty_queue(self):

Khai báo hàm kiểm thử hàng đợi rỗng.

Tên hàm bắt đầu bằng test_ để unittest tự động nhận diện đây là một bài kiểm thử theo quy ước mặc định.

Dòng 2
result = self.engine.call_next_patient()

Gọi hàm lấy bệnh nhân tiếp theo trong ClinicEngine.

Kết quả trả về được lưu vào biến result.

Do chưa thêm bệnh nhân nào nên Min-Heap đang rỗng.

Trong code MC2 có đoạn:

while not self.triage_heap.is_empty():

Vì heap đang rỗng nên vòng lặp không được thực hiện và chương trình đi đến:

return None

Lúc này:

result = None

Dòng 3
self.assertIsNone(result)

Kiểm tra biến result có thực sự là None hay không.

Giá trị thực tế	Kết quả kiểm thử
None	PASS
False	FAIL
0	FAIL
Một đối tượng bệnh nhân	FAIL
Bạn có thể hiểu đơn giản là chương trình đang kiểm tra điều kiện:

result is None

7. Code hoàn chỉnh sau bước đầu tiên
Đến đây, file test_clinic_dsa.py của bạn sẽ có nội dung như sau nếu tạo mới.

import unittest
from dsa_core.clinic_engine import ClinicEngine


class TestClinicEngine(unittest.TestCase):

    def setUp(self):
        self.engine = ClinicEngine()

    def test_empty_queue(self):
        result = self.engine.call_next_patient()

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()

Hai dòng cuối cho phép chạy bộ kiểm thử khi file được thực thi trực tiếp.

8. Bước 4 – Chạy thử Unit Test
Trong VS Code, mở Terminal bằng tổ hợp phím Ctrl + `.

Đảm bảo Terminal đang ở thư mục gốc dự án, nơi chứa cả dsa_core và tests.

Nhập lệnh:

python -m unittest discover -s tests -v

Nếu máy bạn sử dụng py thì nhập:

py -m unittest discover -s tests -v

Nếu chỉ có bài kiểm thử vừa viết và code hoạt động đúng, bạn sẽ thấy kết quả tương tự:

test_empty_queue (test_clinic_dsa.TestClinicEngine.test_empty_queue) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.001s

OK
9. Những hàm kiểm thử bạn cần nhớ
Hàm	Công dụng
assertEqual(a, b)	Kiểm tra a bằng b
assertNotEqual(a, b)	Kiểm tra a khác b
assertTrue(a)	Kiểm tra a có giá trị đúng
assertFalse(a)	Kiểm tra a có giá trị sai
assertIsNone(a)	Kiểm tra a là None
assertIsNotNone(a)	Kiểm tra a khác None
assertRaises(ValueError)	Kiểm tra có phát sinh ngoại lệ ValueError
Bây giờ bạn chỉ cần thực hiện đến đây trước. Tạo file, viết setUp() và test_empty_queue(), sau đó chạy thử.

Khi hoàn thành, gửi mình kết quả để mình kiểm tra. Tiếp theo chúng ta sẽ viết test_duplicate_patient_id() và tìm hiểu cách kiểm thử trường hợp trùng mã bệnh nhân bằng assertRaises().

code cuối cùng của unit test
Đây là code Unit Test hoàn chỉnh của bạn, sử dụng Python unittest, viết đơn giản và không sử dụng Type Hint.

📄 
test_clinic_dsa.py

Mình đã chạy thử với ClinicEngine đã sửa và các cấu trúc dữ liệu trong dự án mẫu của nhóm.

Kết quả: 20/20 bài kiểm thử thành công.

1. Các trường hợp đã kiểm thử
STT	Chức năng kiểm thử	Kết quả
1	Hàng đợi rỗng	✅
2	Mã bệnh nhân không tồn tại	✅
3	Trùng mã bệnh nhân	✅
4	Thứ tự ưu tiên	✅
5	Cùng mức ưu tiên, xét giờ đến	✅
6	Mức ưu tiên không hợp lệ	✅
7	Nhập lại mức ưu tiên hiện tại	✅
8	Lazy Deletion	✅
9	Thay đổi mức ưu tiên, giữ giờ đến	✅
10	Versioning	✅
11	Hủy lượt khám	✅
12	Cập nhật sau khi hủy	✅
13	Hủy hai lần	✅
14	Hủy bệnh nhân đầu hàng đợi	✅
15	Cập nhật bệnh nhân đang khám	✅
16	Compact Heap	✅
17	Nạp lại dữ liệu và kiểm tra biến đếm	✅
18	Lịch sử khám REQ-4	✅
19	Tìm kiếm tiền tố REQ-5	✅
20	Lưu và khôi phục dữ liệu	✅
2. Đưa file lên GitHub
Bạn đặt file vừa tải vào vị trí sau trong dự án nhóm:

clinic_dsa_project/
├── dsa_core/
│   └── clinic_engine.py
├── tests/
│   └── test_clinic_dsa.py  ← File của bạn
├── benchmark/
├── persistence/
└── presentation/
Nếu đã có file cùng tên trên GitHub, hãy đối chiếu trước khi thay thế để tránh mất bài kiểm thử của thành viên khác.

3. Lệnh chạy Unit Test
Mở Terminal tại thư mục gốc dự án và chạy:

python -m unittest discover -s tests -v

Kết quả mình đã chạy được với riêng file này:

Ran 20 tests in 0.008s

OK
Bạn cần chạy lại trên phiên bản GitHub thực tế của nhóm để xác nhận và lấy minh chứng cho báo cáo.

Sau khi hoàn thành phần này, nhiệm vụ tiếp theo của bạn là viết Nhật ký Debug thuộc D4–D5.


test_clinic_dsa.py




import unittest
from dsa_core.clinic_engine import ClinicEngine


class TestClinicEngine(unittest.TestCase):
    def setUp(self):
        self.engine = ClinicEngine()

    def add(self, code="BN003", level=1, arrival=800):
        return self.engine.add_patient(code, "Nguyễn An", level, arrival_timestamp=arrival)

    # MC1 và MC2
    def test_empty_queue(self):
        self.assertIsNone(self.engine.call_next_patient())

    def test_patient_not_found(self):
        self.assertIsNone(self.engine.get_patient("BN999"))
        for code in ("", "   ", "BN999"):
            self.assertFalse(self.engine.update_triage(code, 2))
            self.assertFalse(self.engine.cancel_patient(code))

    def test_duplicate_patient_id(self):
        self.add()
        with self.assertRaises(ValueError):
            self.add()
        self.assertEqual(self.engine.stats()["waiting_patients"], 1)

    def test_priority_order(self):
        self.add("BN001", 4, 800)
        self.add("BN002", 1, 810)
        self.assertEqual(self.engine.call_next_patient().patient_id, "BN002")
        self.assertEqual(self.engine.call_next_patient().patient_id, "BN001")

    def test_same_priority(self):
        # Nạp người đến sau trước để kiểm tra heap có xét giờ đến.
        self.add("BN001", 2, 810)
        self.add("BN002", 2, 800)
        self.assertEqual(self.engine.call_next_patient().patient_id, "BN002")

    # REQ-3
    def test_invalid_triage(self):
        patient = self.add()
