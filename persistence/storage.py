import csv
import json
import os
from dsa_core.models import PatientRecord


class FilePersistence:
 

    CSV_FIELDS = [
        "patient_id",
        "full_name",
        "triage_level",
        "arrival_timestamp",
        "doctor_id",
        "status",
        "diagnosis_notes",
        "completed_timestamp",
        "version",
    ]
    REQUIRED_CSV_FIELDS = {
        "patient_id",
        "full_name",
        "triage_level",
        "arrival_timestamp",
    }

    def __init__(self, filepath: str = "data/clinic_records.json"):
        self.filepath = os.fspath(filepath)

    @staticmethod
    def _check_ids(records):
        seen = set()
        for record in records:
            if record.patient_id in seen:
                raise ValueError(
                    f"Trùng mã bệnh nhân {record.patient_id} sau khi chuyển sang chữ hoa. "
                    "Hãy sao lưu và kiểm tra các hồ sơ trùng trong tệp trước khi nạp."
                )
            seen.add(record.patient_id)
        return records

    def load_all(self) -> list:

        if not os.path.exists(self.filepath):
            return []

        if self.filepath.lower().endswith(".csv"):
            records = []

            with open(self.filepath, mode="r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    return []
                missing = self.REQUIRED_CSV_FIELDS - set(reader.fieldnames)
                if missing:
                    raise ValueError(
                        f"File CSV thiếu cột bắt buộc: {sorted(missing)}"
                    )
                for line_no, row in enumerate(reader, start=2):
                    try:
                        
                        if not row.get("completed_timestamp"):
                            row["completed_timestamp"] = 0
                        if not row.get("version"):
                            row["version"] = 1
                        records.append(PatientRecord.from_dict(row))
                    except (KeyError, ValueError, TypeError) as exc:
                        raise ValueError(
                            f"Lỗi định dạng CSV tại dòng {line_no}: {exc}"
                        ) from exc
            return self._check_ids(records)

        with open(self.filepath, mode="r", encoding="utf-8") as f:
            raw_text = f.read().strip()
        if not raw_text:
            return []
        try:
            raw_list = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"File JSON không hợp lệ ({self.filepath}): {exc}") from exc

        if not isinstance(raw_list, list):
            raise ValueError(f"File JSON phải chứa một mảng danh sách bản ghi: {self.filepath}")
        records = []
        for index, item in enumerate(raw_list, start=1):
            try:
                if not isinstance(item, dict):
                    raise ValueError("Cần một đối tượng JSON.")
                records.append(PatientRecord.from_dict(item))
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(f"Bản ghi JSON thứ {index} không hợp lệ: {exc}") from exc
        return self._check_ids(records)

    def save_all(self, records: list) -> None:
 
        folder = os.path.dirname(self.filepath)
        if folder:
            os.makedirs(folder, exist_ok=True)

        if self.filepath.lower().endswith(".csv"):
            
            with open(self.filepath, mode="w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=self.CSV_FIELDS)
                writer.writeheader()
                for rec in records:
                    writer.writerow(rec.to_dict())
            return

        with open(self.filepath, mode="w", encoding="utf-8") as f:
            json.dump([rec.to_dict() for rec in records], f, ensure_ascii=False, indent=2)
