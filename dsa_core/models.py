from dataclasses import asdict, dataclass

VALID_STATUSES = ("WAITING", "IN_EXAMINATION", "COMPLETED", "CANCELLED")
# them cái hàm normalize
def normalize_patient_id(patient_id):
    return patient_id.strip().upper() if isinstance(patient_id, str) else ""


@dataclass
class PatientRecord:
    patient_id: str
    full_name: str
    triage_level: int
    arrival_timestamp: int
    doctor_id: str = "DOC_GENERAL"
    status: str = "WAITING"
    diagnosis_notes: str = ""
    completed_timestamp: int = 0
    version: int = 1

    def __post_init__(self):
        if not all(isinstance(v, str) for v in (self.patient_id, self.full_name, self.doctor_id, self.diagnosis_notes)):
            raise ValueError("Mã, tên, bác sĩ và ghi chú phải là chuỗi.")
        if any(type(v) is not int for v in (self.triage_level, self.version, self.arrival_timestamp, self.completed_timestamp)) or self.version < 1:
            raise ValueError("Mức, phiên bản và thời điểm phải là số nguyên hợp lệ.")
        self.patient_id = normalize_patient_id(self.patient_id)            #moi sua lai dong nay
        self.full_name = self.full_name.strip()
        if not self.patient_id or not self.full_name:
            raise ValueError("Thiếu mã hoặc tên.")
        if self.status not in VALID_STATUSES or not 1 <= self.triage_level <= 5:
            raise ValueError("Sai trạng thái hoặc mức ưu tiên.")

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, row):
        data = dict(row)
        for key in ("triage_level", "arrival_timestamp", "completed_timestamp", "version"):
            if key in data and isinstance(data[key], str):
                data[key] = int(data[key])
        return cls(**data)
