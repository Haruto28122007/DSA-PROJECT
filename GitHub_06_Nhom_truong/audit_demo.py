from dsa_core.clinic_engine import ClinicEngine
from dsa_core.models import PatientRecord


def sample():
    return [PatientRecord("A", "An", 1, 1), PatientRecord("B", "Bình", 2, 2)]


if __name__ == "__main__":
    for shared in (True, False):
        rows = sample()
        other = rows[:] if shared else sample()
        engine = ClinicEngine()
        engine.bulk_load(rows)
        x = engine.call_next_patient().patient_id
        y = engine.naive_find_next_waiting(other).patient_id
        print("shared =", shared, "engine =", x, "scan =", y)
