class CustomHashTable:
    LOAD_FACTOR_THRESHOLD = 0.75

    def __init__(self, initial_capacity=16):
        self._capacity = max(4, initial_capacity)
        self._size = 0
        self._buckets = (() for _ in range(self._capacity))

    def _hash(self, key):
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % self._capacity
        return h

    def _resize(self):
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = (() for _ in range(self._capacity))
        for bucket in old_buckets:
            for key, value in bucket:
                self._buckets(self._hash(key)).append((key, value))

    def put(self, key, value):
        key = key.strip()
        if not key:
            raise ValueError("Mã bệnh nhân không được để trống.")

        bucket = self._buckets(self._hash(key))
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                bucket[i] = (key, value)
                return

        if (self._size + 1) / self._capacity > self.LOAD_FACTOR_THRESHOLD:
            self._resize()

        self._buckets(self._hash(key)).append((key, value))
        self._size += 1

    def get(self, key):
        for stored_key, value in self._buckets(self._hash(key)):
            if stored_key == key:
                return value
        return None

    def get_patient(self, patient_id):
        if not patient_id:
            return None
        return self.get(patient_id.strip())


if __name__ == "__main__":
    import json
    from pathlib import Path

    files = ("clinic_records.json", "records_10k.json", "records_100k.json")
    folder = Path(__file__).resolve().parent / "data"
    while True:
        for i, name in enumerate(files, 1):
            print(f"{i}. {name}")
        choice = input("Chọn dữ liệu 1/2/3 (Enter chọn 1): ").strip() or "1"
        while choice not in ("1", "2", "3"):
            choice = input("Nhập 1, 2 hoặc 3: ").strip()
        path = folder / files(int(choice) - 1)
        try:
            with path.open(encoding="utf-8-sig") as f:
                records = json.load(f)
        except (OSError, ValueError) as error:
            raise SystemExit(f"Không đọc được {path}. Hãy giải nén cả thư mục data. {error}")

        table = CustomHashTable()
        for record in records:
            table.put(record["patient_id"], record)

        print(f"Đã nạp {table._size} hồ sơ từ {path.name}.")
        print("Mã ví dụ:", ", ".join(r["patient_id"] for r in records[:4]))
        while True:
            code = input("Nhập mã bệnh nhân (0 để chọn lại dữ liệu, Enter để thoát): ").strip()
            if not code:
                raise SystemExit
            if code == "0":
                break
            patient = table.get_patient(code)
            if patient is None:
                print("Không tìm thấy hồ sơ.")
                continue
            print("Mã:", patient("patient_id"))
            print("Họ tên:", patient("full_name"))
            print("Mức ưu tiên:", patient("triage_level"))
            print("Bác sĩ:", patient("doctor_id"))
            print("Trạng thái:", patient("status"))
            print("Ghi chú:", patient("diagnosis_notes") or "Chưa có")
