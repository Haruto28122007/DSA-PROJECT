"""Kiểm tra các ca biên khi tích hợp năm phần việc."""
import json
import random
import tempfile
import unittest
from pathlib import Path

from dsa_core.clinic_engine import ClinicEngine
from dsa_core.hash_table import CustomHashTable
from dsa_core.min_heap import CustomMinHeap, HeapEntry
from persistence.storage import FilePersistence


# [D9 | Dũng, kiểm thử chung] Bổ sung các ca hồi quy cho cả nhóm.
class Regression(unittest.TestCase):
    def test_hash_collision_resize(self):
        table = CustomHashTable(4)
        self.assertEqual(table._hash("A"), table._hash("E"))
        keys = ["A", "E"] + [str(i) for i in range(250)]
        for key in keys:
            table.put(key, key)
        # [MÃ IN HOA | Ân] Cập nhật đúng khóa sau khi resize, không tăng số khóa.
        table.put(" a ", "new")
        self.assertTrue(table.contains(" a "))
        self.assertEqual(table.get("a"), "new")
        self.assertEqual(table.get("E"), "E")
        self.assertEqual(table.values(), ["new"] + keys[1:])
        self.assertEqual(len(table), len(keys))

    # [D9 | Dũng] Kiểm tra heap rỗng, một mục và thứ tự khi có nhiều mục.
    def test_heap_empty_single(self):
        h = CustomMinHeap()
        self.assertIsNone(h.peek())
        self.assertIsNone(h.pop())
        x = HeapEntry(1, 100, 1, "A", 1)
        h.push(x)
        self.assertIs(h.pop(), x)
        self.assertTrue(h.is_empty())

    def test_heap_order(self):
        r = random.Random(9)
        items = [HeapEntry(r.randint(1, 5), r.randrange(100), i, str(i), 1)
                 for i in range(10000)]
        expected = sorted(items, key=lambda e: (e.triage_level, e.arrival_timestamp, e.seq_num))
        for bulk in (True, False):
            h = CustomMinHeap()
            if bulk:
                h.build_heap(items)
            else:
                for entry in items:
                    h.push(entry)
            self.assertEqual([h.pop() for _ in items], expected)

    def test_json_bad_record_index(self):
        good = dict(patient_id="X", full_name="An", arrival_timestamp=1, triage_level=2)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "records.json"
            for bad in (None, [], "An", {}, dict(good, triage_level=True),
                        dict(good, full_name=None), dict(good, triage_level=2.5)):
                path.write_text(json.dumps([good, bad]), encoding="utf8")
                with self.assertRaisesRegex(ValueError, "JSON thứ 2"):
                    FilePersistence(path).load_all()

    def test_all_matches(self):
        engine = ClinicEngine()
        for i in range(45):
            engine.add_patient(str(i), "Nguyễn Văn An", 2, 1)
        engine.cancel_patient("0")
        engine.complete_examination("1")
        rows = engine.search_by_name_prefix("  NGUYỄN  v  ")
        self.assertEqual([x.patient_id for x in rows], list(map(str, range(45))))
        self.assertEqual(len(engine.search_by_name_prefix("ng", 5)), 5)
        self.assertEqual(engine.search_by_name_prefix("Nguyen"), [])

    # [D9 | Dũng, Thanh] So hàng chờ sau các lượt cập nhật và hủy với cách quét.
    def test_mixed_queue_against_reference(self):
        rng = random.Random(15)
        e = ClinicEngine()
        expected = {}
        for i in range(120):
            level = rng.randint(1, 5)
            expected[str(i)] = (level, i % 6, i)
            e.add_patient(str(i), "An", level, i % 6)
        for _ in range(400):
            key = str(rng.randrange(120))
            if key not in expected:
                continue
            if rng.random() < 0.1:
                self.assertTrue(e.cancel_patient(key))
                del expected[key]
            else:
                level = rng.randint(1, 5)
                e.update_triage(key, level)
                expected[key] = (level, *expected[key][1:])
        for key in sorted(expected, key=expected.get):
            self.assertEqual(e.call_next_patient().patient_id, key)
        self.assertIsNone(e.call_next_patient())
        self.assertEqual(e.waiting_count, 0)
