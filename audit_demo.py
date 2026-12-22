from dsa_core.clinic_engine import ClinicEngine
from dsa_core.models import PatientRecord


# [D9 | Nhóm trưởng] Ví dụ kiểm chứng AI cho MC2 với hai bệnh nhân giả lập.
def sample():
    return [PatientRecord("A", "An", 1, 1), PatientRecord("B", "Bình", 2, 2)]


if __name__ == "__main__":
    for shared in (True, False):
        rows = sample()
        # [D9] Sao chép nông dùng chung hồ sơ. Gọi sample lần nữa tạo bộ độc lập.
        other = rows[:] if shared else sample()
        engine = ClinicEngine()
        engine.bulk_load(rows)
        x = engine.call_next_patient().patient_id
        y = engine.naive_find_next_waiting(other).patient_id
        print("shared =", shared, "engine =", x, "scan =", y)
