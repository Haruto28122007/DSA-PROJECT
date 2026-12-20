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
