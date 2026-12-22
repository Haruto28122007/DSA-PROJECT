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
        self.add("BN001", 2, 810)
        self.add("BN002", 2, 800)
        self.assertEqual(self.engine.call_next_patient().patient_id, "BN002")

    # REQ-3
    def test_invalid_triage(self):
        patient = self.add()
        # [D9 | Thanh] Hoàn thiện ca mức sai. Các test bên dưới bổ sung cho tích hợp.
        for level in (0, 6, -1, True, 2.5, "2", None):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    self.add("X", level)
                with self.assertRaises(ValueError):
                    self.engine.update_triage(patient.patient_id, level)
        self.assertEqual((patient.version, patient.triage_level), (1, 1))
        self.assertEqual(self.engine.stats()["total_records"], 1)

    def test_normalize(self):
        # [MÃ IN HOA] Kiểm tra từ tiếp nhận đến tìm kiếm, đổi mức và hủy.
        rec = self.add("  a ")
        self.assertEqual(rec.patient_id, "A")
        self.assertIs(self.engine.get_patient("a"), rec)
        with self.assertRaisesRegex(ValueError, "Trùng mã"):
            self.add("A")
        self.assertTrue(self.engine.update_triage("a", 3))
        self.assertEqual(self.engine.search_by_name_prefix("nguyễn"), [rec])
        self.assertIs(self.engine.get_patient(" A "), rec)
        for code, name in [("", "An"), (None, "An"), ("B", "  ")]:
            with self.assertRaises(ValueError):
                self.engine.add_patient(code, name, 1)
        self.assertEqual(self.engine.waiting_count, 1)

    def test_cancel_twice(self):
        rec = self.add("A")
        self.assertTrue(self.engine.cancel_patient("a"))
        self.assertFalse(self.engine.cancel_patient("A"))
        self.assertFalse(self.engine.update_triage("A", 3))
        self.assertFalse(self.engine.complete_examination("A"))
        self.assertEqual(rec.status, "CANCELLED")
        self.assertIsNone(self.engine.call_next_patient())
        self.assertEqual(self.engine.waiting_count, 0)

    def test_stale_entry(self):
        a = self.add("A")
        self.add("B", 2)
        old = self.engine.triage_heap.peek()
        self.assertTrue(self.engine.update_triage("A", 4))
        self.assertFalse(self.engine.is_valid_entry(old))
        self.assertEqual(a.version, 2)
        self.assertEqual(self.engine.call_next_patient().patient_id, "B")
        self.assertIs(self.engine.call_next_patient(), a)
        self.assertIsNone(self.engine.call_next_patient())

    def test_update_no_change(self):
        a = self.add("A", 3)
        self.assertTrue(self.engine.update_triage("A", 3))
        self.assertEqual(a.version, 1)
        self.assertEqual(len(self.engine.triage_heap), 1)

    def test_promote(self):
        self.add("A", 3)
        b = self.add("B", 3, 900)
        self.engine.update_triage("B", 1)
        self.assertIs(self.engine.call_next_patient(), b)
        self.assertFalse(self.engine.cancel_patient("B"))
        self.assertFalse(self.engine.update_triage("B", 4))

    def test_tie_update_and_compact(self):
        a = self.add("Z", 3)
        self.add("A", 3)
        for _ in range(20):
            self.engine.update_triage("Z", 1)
            self.engine.update_triage("Z", 3)
        self.assertLess(len(self.engine.triage_heap), 33)
        self.engine.compact_heap()
        self.assertEqual(self.engine.stats()["stale_entries_in_heap"], 0)
        self.assertIs(self.engine.call_next_patient(), a)

    def test_reload(self):
        a = self.add("A")
        b = self.add("B")
        self.engine.cancel_patient("B")
        for _ in range(2):
            self.engine.bulk_load([a, b, a])
            self.assertEqual(self.engine.stats()["waiting_patients"], 1)
            self.assertEqual(self.engine.stats()["total_records"], 2)
        self.assertIs(self.engine.call_next_patient(), a)
        self.assertIsNone(self.engine.call_next_patient())

    def test_history_out_of_order(self):
        for code, time in [("A", 1200), ("B", 1000), ("C", 1100)]:
            self.add(code)
            self.assertTrue(self.engine.complete_examination(code, completed_timestamp=time))
            self.assertFalse(self.engine.complete_examination(code))
        for _ in range(2):
            recent = self.engine.get_recent_completed(10)
            self.assertEqual([r.patient_id for r in recent], ["A", "C", "B"])
            self.assertEqual(self.engine.waiting_count, 0)
            self.assertIsNone(self.engine.call_next_patient())
            self.engine.bulk_load(self.engine.patient_table.values())

    def test_save_reload_tie(self):
        import tempfile
        from pathlib import Path
        from persistence.storage import FilePersistence

        self.add("Z", 2)
        self.add("A", 2)
        with tempfile.TemporaryDirectory() as folder:
            for suffix in ("json", "csv"):
                store = FilePersistence(str(Path(folder) / ("sample." + suffix)))
                store.save_all(self.engine.patient_table.values())
                restored = ClinicEngine()
                restored.bulk_load(store.load_all())
                self.assertEqual(restored.call_next_patient().patient_id, "Z")


if __name__ == "__main__":
    unittest.main()
