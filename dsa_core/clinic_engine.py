import time
from dsa_core.models import PatientRecord, VALID_STATUSES
from dsa_core.hash_table import CustomHashTable
from dsa_core.min_heap import CustomMinHeap, HeapEntry
from dsa_core.trie import CustomTrie
from dsa_core.history_buffer import RecentHistoryBuffer


class ClinicEngine:

    def __init__(self, initial_capacity: int = 16):
        self.patient_table = CustomHashTable(initial_capacity=initial_capacity)
        self.triage_heap = CustomMinHeap()
        self.name_trie = CustomTrie()
        self.history_buffer = RecentHistoryBuffer()
        self.seq_counter = 0
        self.waiting_count = 0

    def _next_seq(self) -> int:
        self.seq_counter += 1
        return self.seq_counter

    def bulk_load(self, records: list) -> None:
        """
        Nạp danh sách bản ghi từ tầng Persistence lên các cấu trúc trên RAM.
        Sử dụng thuật toán dựng Heap tuyến tính O(N) của Floyd.
        """
        self.patient_table = CustomHashTable(initial_capacity=max(16, len(records) * 2))
        self.triage_heap = CustomMinHeap()
        self.name_trie = CustomTrie()
        self.history_buffer = RecentHistoryBuffer()
        self.seq_counter = 0
        self._waiting_count = 0

        waiting_entries = []
        completed_list = []

        for rec in records:
            if self.patient_table.contains(rec.patient_id):
                continue
            self.patient_table.put(rec.patient_id, rec)
            self.name_trie.insert(rec.full_name, rec.patient_id)
            if rec.status == "WAITING":
                self.waiting_count += 1
                waiting_entries.append(
                    HeapEntry(
                        triage_level=rec.triage_level,
                        arrival_timestamp=rec.arrival_timestamp,
                        seq_num=self._next_seq(),
                        patient_id=rec.patient_id,
                        version=rec.version,
                    )
                )
            elif rec.status == "COMPLETED":
                completed_list.append(rec)

        self.triage_heap.build_heap(waiting_entries)
        completed_list.sort(key=lambda r: r.completed_timestamp)
        for rec in completed_list:
            self.history_buffer.append(rec)

  def add_patient(
        self,
        patient_id: str,
        full_name: str,
        triage_level: int,
        arrival_timestamp: int = None,
        doctor_id: str = "DOC_GENERAL",
        diagnosis_notes: str = "",
    )->PatientRecord:
        patient_id = self._normalize_patient_id(patient_id)
        if not patient_id:
            raise ValueError("Mã bệnh nhân (patient_id) không được để trống.")
        if not full_name or not full_name.strip():
            raise ValueError("Họ tên bệnh nhân không được để trống.")
        if not (1 <= triage_level <= 5):
            raise ValueError("Mức độ ưu tiên (triage_level) phải từ 1 đến 5.")
        if self.patient_table.contains(patient_id):
            raise ValueError(f"Trùng mã bệnh nhân: '{patient_id}' đã tồn tại.")
        if arrival_timestamp is None:
            arrival_timestamp = int(time.time() * 1000)
        record = PatientRecord(
            patient_id=patient_id,
            full_name=full_name.strip(),
            triage_level=triage_level,
            arrival_timestamp=arrival_timestamp,
            doctor_id=doctor_id,
            status="WAITING",
            diagnosis_notes=diagnosis_notes,
            version=1,
        )
        self.patient_table.put(patient_id, record)
        self.name_trie.insert(record.full_name, patient_id)
        self.triage_heap.push(
            HeapEntry(
                triage_level=record.triage_level,
                arrival_timestamp=record.arrival_timestamp,
                seq_num=self._next_seq(),
                patient_id=record.patient_id,
                version=record.version,
            )
        )
        self._waiting_count += 1
        return record

    # ---------------- MC1: Tra cứu chính xác theo ID ----------------
    def _normalize_patient_id(patient_id: str) -> str:
        return patient_id.strip() if isinstance(patient_id, str) else ""
    def get_patient(self, patient_id: str) -> Optional[PatientRecord]:
        key = self._normalize_patient_id(patient_id)
        if not key:
            return None
        return self.patient_table.get(key)
    # ---------------- MC2: Gọi bệnh nhân ưu tiên cao nhất -----------
    def call_next_patient(self):
        while self.triage_heap.is_empty()==False:
            entry = self.triage_heap.pop()
            record = self.patient_table.get(entry.patient_id)
            if (record != None and record.status == "WAITING" and record.version == entry.version):
                record.status = "IN_EXAMINATION"
                self.waiting_count -= 1
                return record
        return None

    # ---------------- REQ-3: Đổi ưu tiên hoặc hủy lượt chờ ---------
      def is_valid_entry(self, entry):
        record = self.patient_table.get(entry.patient_id)

        if record is None:
            return False

        if record.status != "WAITING":
            return False

        if record.version != entry.version:
            return False

        return True
    def update_triage(self, patient_id, new_triage_level):
        if type(new_triage_level) is not int:
            raise ValueError("Mức độ ưu tiên phải là số nguyên.")

        if new_triage_level < 1 or new_triage_level > 5:
            raise ValueError("Mức độ ưu tiên phải từ 1 đến 5.")

        record = self.get_patient(patient_id)

        if record is None:
            return False

        if record.status != "WAITING":
            return False

        if record.triage_level == new_triage_level:
            return True

        new_version = record.version + 1

        new_entry = HeapEntry(
            triage_level=new_triage_level,
            arrival_timestamp=record.arrival_timestamp,
            seq_num=self._next_seq(),
            patient_id=record.patient_id,
            version=new_version
        )

        self.triage_heap.push(new_entry)

        record.triage_level = new_triage_level
        record.version = new_version

        if len(self.triage_heap) > max(32, self._waiting_count * 3):
            self.compact_heap()

        return True

    def cancel_patient(self, patient_id):
        record = self.get_patient(patient_id)

        if record is None:
            return False

        if record.status != "WAITING":
            return False

        record.status = "CANCELLED"
        record.version += 1
        self._waiting_count -= 1

        if len(self.triage_heap) > max(32, self._waiting_count * 3):
            self.compact_heap()

        return True
            def compact_heap(self):
        clean_entries = []

        for rec in self.patient_table.values():
            if rec.status == "WAITING":
                clean_entries.append(
                    HeapEntry(
                        triage_level=rec.triage_level,
                        arrival_timestamp=rec.arrival_timestamp,
                        seq_num=self._next_seq(),
                        patient_id=rec.patient_id,
                        version=rec.version,
                    )
                )

        self.triage_heap.build_heap(clean_entries)
    # ---------------- REQ-4: Lịch sử K ca khám hoàn tất ------------
    def complete_examination(
        self,
        patient_id: str,
        diagnosis_notes: str = "",
        completed_timestamp: int = None,
    ) -> bool:
        """Đánh dấu ca khám hoàn tất và ghi vào bộ đệm lịch sử."""
        record = self.get_patient(patient_id)
        if record is None or record.status not in ("WAITING", "IN_EXAMINATION"):
            return False

        if record.status == "WAITING":
            self._waiting_count -= 1
            record.version += 1

        record.status = "COMPLETED"
        if diagnosis_notes:
            record.diagnosis_notes = diagnosis_notes
        record.completed_timestamp = (
            completed_timestamp if completed_timestamp is not None else int(time.time() * 1000)
        )
        self.history_buffer.append(record)
        return True

    def get_recent_completed(self, k: int) -> list:
        """Trả về K ca khám hoàn tất gần nhất."""
        return self.history_buffer.get_recent(k)

    # ---------------- REQ-5: Tìm kiếm theo tiền tố họ tên ----------
    def search_by_name_prefix(self, prefix: str, limit: int = 20) -> list:
        """Tìm danh sách hồ sơ bệnh nhân có họ tên bắt đầu bằng prefix."""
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
        """Quét tuyến tính O(N) để tìm theo ID (dùng đối chứng MC1)."""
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
