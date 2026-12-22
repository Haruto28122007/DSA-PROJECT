import time
from typing import Optional

from dsa_core.models import PatientRecord, normalize_patient_id
from dsa_core.hash_table import CustomHashTable
from dsa_core.min_heap import CustomMinHeap, HeapEntry
from dsa_core.trie import CustomTrie
from dsa_core.history_buffer import RecentHistoryBuffer


class ClinicEngine:
    def __init__(self, initial_capacity: int = 16):
        self._reset(initial_capacity)

    # [D9 | Thanh] Khởi tạo lại chỉ mục, bộ đếm và thứ tự tiếp nhận khi nạp dữ liệu.
    def _reset(self, capacity):
        self.patient_table = CustomHashTable(initial_capacity=capacity)
        self.triage_heap = CustomMinHeap()
        self.name_trie = CustomTrie()
        self.history_buffer = RecentHistoryBuffer()
        self._waiting_count = 0
        self._arrival_order = {}  # ID -> thứ tự tiếp nhận, cố định cả khi đổi mức.

    @property
    def waiting_count(self):
        return self._waiting_count

    @staticmethod
    def _normalize_patient_id(patient_id):
        # [MÃ IN HOA] Thêm, tra cứu, đổi mức, hủy và hoàn tất dùng chung một mã.
        return normalize_patient_id(patient_id)

    @staticmethod
    def _check_level(level):
        if type(level) is not int or not 1 <= level <= 5:
            raise ValueError("Mức ưu tiên phải là số nguyên từ 1 đến 5.")

    # [D9 | Thanh] Đồng bộ bảng băm, Trie, số thứ tự và bộ đếm chờ.
    def _index_record(self, rec):
        self.patient_table.put(rec.patient_id, rec)
        self.name_trie.insert(rec.full_name, rec.patient_id)
        self._arrival_order[rec.patient_id] = len(self._arrival_order) + 1
        if rec.status == "WAITING":
            self._waiting_count += 1

    # [D9 | Thanh, Dũng] Dùng lại số tiếp nhận gốc khi đổi mức ưu tiên.
    def _entry(self, rec):
        return HeapEntry(
            triage_level=rec.triage_level,
            arrival_timestamp=rec.arrival_timestamp,
            seq_num=self._arrival_order[rec.patient_id],
            patient_id=rec.patient_id,
            version=rec.version,
        )

    # [D9 | Thanh] Nạp lại từ đầu, bỏ mã lặp, dựng heap và lịch sử theo trạng thái.
    def bulk_load(self, records: list) -> None:
        """Giữ hồ sơ đầu tiên khi trùng mã. Nếu trùng giờ, ưu tiên thứ tự trong tệp."""
        self._reset(max(16, len(records) * 2))
        waiting, completed = [], []
        for rec in records:
            if self.patient_table.contains(rec.patient_id):
                continue
            self._check_level(rec.triage_level)
            self._index_record(rec)
            if rec.status == "WAITING":
                waiting.append(self._entry(rec))
            elif rec.status == "COMPLETED":
                completed.append(rec)
        self.triage_heap.build_heap(waiting)
        self._rebuild_history(completed)

    # Thêm bệnh nhân mới
    def add_patient(
        self,
        patient_id: str,
        full_name: str,
        triage_level: int,
        arrival_timestamp: Optional[int] = None,
        doctor_id: str = "DOC_GENERAL",
        diagnosis_notes: str = ""
    ) -> PatientRecord:
        patient_id = self._normalize_patient_id(patient_id) # Chuẩn hóa mã bệnh nhân thành chữ in hoa
        if not patient_id: # Kiểm tra mã bệnh nhân
            raise ValueError("Mã bệnh nhân không được để trống.")
        if not isinstance(full_name, str):
            raise ValueError("Họ tên phải là chuỗi ký tự.")
        full_name = full_name.strip()
        if not full_name:
            raise ValueError("Họ tên bệnh nhân không được để trống.")
        self._check_level(triage_level)
        if self.patient_table.contains(patient_id):
            raise ValueError("Trùng mã bệnh nhân: " + patient_id)
        if arrival_timestamp is None: # Lấy thời gian hiện tại nếu chưa nhập
            arrival_timestamp = int(time.time() * 1000)
        if type(arrival_timestamp) is not int: # Kiểm tra thời gian có phải số nguyên hay không
            raise ValueError("Thời điểm đến phải là số nguyên.")
         # Tạo hồ sơ
        patient = PatientRecord( 
            patient_id=patient_id,
            full_name=full_name,
            triage_level=triage_level,
            arrival_timestamp=arrival_timestamp,
            doctor_id=doctor_id,
            status="WAITING",
            diagnosis_notes=diagnosis_notes,
            version=1
        )
        self._index_record(patient)
        entry = self._entry(patient) # Thêm vào hàng ưu tiên
        self.triage_heap.push(entry)
        return patient

    # MC1 Tìm kiếm bệnh nhân theo mã bằng bảng băm
    def get_patient(self, patient_id: str) -> Optional[PatientRecord]:
        patient_id = self._normalize_patient_id(patient_id)
        if not patient_id:
            return None
        patient = self.patient_table.get(patient_id)
        return patient
    # MC2 và REQ-3 dùng chung điều kiện loại bản ghi cũ.
    #Kiểm tra bản ghi trong Heap còn hợp lệ không
    def _valid_record(self, entry):
        if entry is None:
            return None
        rec = self.patient_table.get(entry.patient_id)
        if rec is not None and rec.status == "WAITING" and rec.version == entry.version:
            return rec
        return None

    def is_valid_entry(self, entry):
        return self._valid_record(entry) is not None

    def call_next_patient(self):
        while not self.triage_heap.is_empty():
            rec = self._valid_record(self.triage_heap.pop())
            if rec is not None:
                rec.status = "IN_EXAMINATION"
                self._waiting_count -= 1
                return rec
        return None

    #Thay đổi mức độ ưu tiên của bệnh nhân đang chờ
    def update_triage(self, patient_id, new_triage_level):
        self._check_level(new_triage_level)
        rec = self.get_patient(patient_id)
        if rec is None or rec.status != "WAITING":
            return False
        if rec.triage_level != new_triage_level:
            rec.triage_level = new_triage_level
            rec.version += 1

            # Tạo bản ghi mới, giữ nguyên thời điểm và thứ tự tiếp nhận
            new_entry = self._entry(rec)
            # Đưa bản ghi mới vào Heap, bản ghi cũ sẽ được bỏ qua khi gọi khám
            self.triage_heap.push(new_entry)
          
            self._compact_if_needed()
        return True

    #Hủy lượt chờ nhưng vẫn giữ hồ sơ bệnh nhân
    def cancel_patient(self, patient_id):
        rec = self.get_patient(patient_id)
        if rec is None or rec.status != "WAITING":
            return False
        rec.status = "CANCELLED"
        rec.version += 1
        self._waiting_count -= 1
        self._compact_if_needed()
        return True

    def _compact_if_needed(self):
        # Dọn Heap khi số phần tử vượt quá 3 lần số người đang chờ
        if len(self.triage_heap) > max(32, self._waiting_count * 3):
            self.compact_heap()
        

    def compact_heap(self):
        """Lọc các mục lỗi thời rồi dựng lại heap, giữ nguyên số tiếp nhận."""
        entries = [e for e in self.triage_heap.raw_entries() if self.is_valid_entry(e)]
        self.triage_heap.build_heap(entries)

    # REQ-4
    # [D9 | Thanh, Hải] Khôi phục đúng thứ tự khi nạp tệp hoặc nhập thời điểm ngược.
    def _rebuild_history(self, records):
        self.history_buffer = RecentHistoryBuffer()
        for rec in sorted(records, key=lambda r: r.completed_timestamp):
            self.history_buffer.append(rec)

    def complete_examination(self, patient_id: str, diagnosis_notes: str = "",
                             completed_timestamp: Optional[int] = None) -> bool:
        rec = self.get_patient(patient_id)
        if rec is None or rec.status not in ("WAITING", "IN_EXAMINATION"):
            return False
        if completed_timestamp is None:
            completed_timestamp = int(time.time() * 1000)
        if type(completed_timestamp) is not int:
            raise ValueError("Thời điểm hoàn tất phải là số nguyên.")
        if rec.status == "WAITING":
            self._waiting_count -= 1
            rec.version += 1
        rec.status = "COMPLETED"
        rec.completed_timestamp = completed_timestamp
        if diagnosis_notes:
            rec.diagnosis_notes = diagnosis_notes
        self._compact_if_needed()
        recent = self.history_buffer.get_recent(1)
        if recent and completed_timestamp < recent[0].completed_timestamp:
            # Chỉ sắp lại khi tiếp nhận ca hoàn tất muộn hơn thứ tự thời gian.
            self._rebuild_history([r for r in self.patient_table.values()
                                   if r.status == "COMPLETED"])
        else:
            self.history_buffer.append(rec)
        return True

    def get_recent_completed(self, k: int) -> list:
        return self.history_buffer.get_recent(k)

    # ---------------- REQ-5: Tìm kiếm theo tiền tố họ tên ----------
    # [D9 | Duy, Hải] Khi không truyền limit, trả đủ kết quả cho Web và CLI.
    def search_by_name_prefix(self, prefix: str, limit: Optional[int] = None) -> list:
        """Tìm danh sách hồ sơ bệnh nhân có họ tên bắt đầu bằng prefix."""
        if limit is None:
            limit = len(self.patient_table)
        matched_ids = self.name_trie.search_prefix(prefix, limit=limit)
        results = []
        for pid in matched_ids:
            rec = self.patient_table.get(pid)
            if rec is not None:
                results.append(rec)
        return results

    # ---------------- Phương pháp Naive đối chứng Benchmark (D5) ---
    @staticmethod
    def naive_find_by_id(records_list: list, patient_id: str):
        # [MÃ IN HOA] Đối chứng MC1 cũng chuẩn hóa truy vấn, chỉ một lần trước vòng lặp.
        patient_id = normalize_patient_id(patient_id)
        for rec in records_list:
            if rec.patient_id == patient_id:
                return rec
        return None

    @staticmethod
    def naive_find_next_waiting(records_list: list):
        """Quét tuyến tính O(N) để tìm bệnh nhân chờ ưu tiên cao nhất (dùng đối chứng MC2)."""
        best = None
        for rec in records_list:
            if rec.status == "WAITING":
                if best is None or (rec.triage_level, rec.arrival_timestamp) < (
                    best.triage_level,
                    best.arrival_timestamp,
                ):
                    best = rec
        return best

    def stats(self) -> dict:
        return {
            "total_records": len(self.patient_table),
            "waiting_patients": self._waiting_count,
            "heap_physical_size": len(self.triage_heap),
            "stale_entries_in_heap": len(self.triage_heap) - self._waiting_count,
            "completed_count": len(self.history_buffer),
        }
