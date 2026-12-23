import unittest
from unicodedata import normalize
from dsa_core.clinic_engine import ClinicEngine
from dsa_core.trie import CustomTrie
from generate_data import generate


class TestTrie(unittest.TestCase):
    def setUp(self):
        self.t = CustomTrie()
        self.t.insert("Nguyễn An", "BN01")

    def test_unicode(self):
        self.assertEqual(self.t.search_prefix(normalize("NFD", " NGUYỄN   a")), ["BN01"])
        self.assertEqual(self.t.search_prefix("nguyen"), [])
        self.assertEqual(self.t.search_prefix("An"), [])

    def test_shared_prefix(self):
        self.t.insert("Nguyễn Anh", "BN02")
        self.t.insert("Nguyễn An", "BN03")
        # [MÃ IN HOA | Duy] Chèn lại với mã viết thường không làm lặp kết quả.
        self.t.insert("nguyễn AN", " BN01 ")
        self.t.insert("Nguyễn An", " bn01 ")
        self.assertEqual(self.t.search_prefix("nguyễn an"), ["BN01", "BN02", "BN03"])
        self.assertEqual(self.t.search_prefix("nguyễn anh"), ["BN02"])
        with self.assertRaises(ValueError):
            self.t.insert("Võ An", "BN01")

    def test_limit_and_copy(self):
        for i in range(30):
            self.t.insert("Ngọc", str(i))
        self.t.search_prefix("ng").clear()
        self.assertEqual(len(self.t.search_prefix("ng")), 20)
        self.assertEqual(self.t.search_prefix("ng", 2), ["BN01", "0"])
        self.assertEqual(self.t.search_prefix("ng", 0), [])
        self.assertEqual(self.t.search_prefix("ng", -1), [])
        with self.assertRaises(TypeError):
            self.t.search_prefix("ng", True)

    def test_empty(self):
        self.assertEqual(self.t.search_prefix("  "), [])
        for pair in [(" ", "A"), ("An", "")]:
            with self.assertRaises(ValueError):
                self.t.insert(*pair)

    def test_against_scan(self):
        rows = generate(1000)
        e = ClinicEngine()
        e.bulk_load(rows)
        for key in ["đ", "lê", "võ thanh", "nguyễn văn", "x"]:
            self.assertEqual(e.search_by_name_prefix(key, 15),
                             [p for p in rows if p.full_name.casefold().startswith(key)][:15])


class TestIntegration(unittest.TestCase):
    def test_reload(self):
        e = ClinicEngine()
        rows = generate(50)
        for _ in range(2):
            e.bulk_load(rows + rows[:1])
            self.assertEqual(e.stats()["waiting_patients"], 50)
            self.assertEqual(len(e.patient_table.values()), 50)
        with self.assertRaises(ValueError):
            e.add_patient(" BN000001 ", "An", 1)
        self.assertIs(e.get_patient(" BN000001 "), rows[0])
        self.assertIsNone(e.get_patient("X"))

    def test_lazy_history(self):
        e = ClinicEngine()
        self.assertIsNone(e.call_next_patient())
        for pid, level, stamp in [("A", 1, 1), ("B", 3, 2), ("C", 2, 3)]:
            e.add_patient(pid, "An", level, stamp)
        self.assertTrue(e.cancel_patient("A"))
        self.assertFalse(e.update_triage("A", 1))
        self.assertTrue(e.update_triage("B", 1))
        self.assertEqual(e.call_next_patient().patient_id, "B")
        self.assertTrue(e.complete_examination("B"))
        self.assertEqual(e.get_recent_completed(1)[0].patient_id, "B")
        self.assertEqual(e.call_next_patient().patient_id, "C")
        self.assertIsNone(e.call_next_patient())
        self.assertEqual(e.stats()["waiting_patients"], 0)
        self.assertEqual(len(e.search_by_name_prefix("an")), 3)

    
    def test_tie(self):
        e = ClinicEngine()
        for pid, ts in [("A", 2), ("B", 1), ("C", 1)]:
            e.add_patient(pid, "An", 2, ts)
        self.assertEqual([e.call_next_patient().patient_id for _ in range(3)], list("BCA"))

    
    def test_compact(self):
        e = ClinicEngine()
        e.add_patient("A", "An", 2)
        for i in range(40):
            e.update_triage("A", i % 5 + 1)
        self.assertLess(len(e.triage_heap), 32)
        self.assertEqual(e.call_next_patient().triage_level, 5)
        self.assertIsNone(e.call_next_patient())

    
    def test_seed(self):
        self.assertEqual(generate(10), generate(20)[:10])
