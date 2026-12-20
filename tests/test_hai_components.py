
import os
import tempfile
import time
import unittest

from dsa_core.history_buffer import RecentHistoryBuffer
from dsa_core.models import PatientRecord
from persistence.storage import FilePersistence


def _make_rec(pid: str, name: str = "Phạm Tấn Dũng", triage: int = 3, ts: int = 1000) -> PatientRecord:
    return PatientRecord(
        patient_id=pid,
        full_name=name,
        triage_level=triage,
        arrival_timestamp=ts,
        doctor_id="DOC_01",
        status="COMPLETED",
        diagnosis_notes="Ổn định, có dấu phẩy",
        completed_timestamp=ts + 50,
        version=1,
    )


class TestHaiRecentHistoryBuffer(unittest.TestCase):
    def test_empty_and_non_positive_k(self):
        buf = RecentHistoryBuffer()
        self.assertEqual(buf.get_recent(5), [])
        buf.append(_make_rec("BN01"))
        self.assertEqual(buf.get_recent(0), [])
        self.assertEqual(buf.get_recent(-2), [])

    def test_invalid_inputs_raise_errors(self):
        buf = RecentHistoryBuffer()
        with self.assertRaises(ValueError):
            buf.append(None)
        with self.assertRaises(TypeError):
            buf.get_recent(True)
        with self.assertRaises(TypeError):
            buf.get_recent(2.5)  # type: ignore[arg-type]

    def test_order_and_immutability(self):
        buf = RecentHistoryBuffer()
        for i in range(1, 6):
            buf.append(_make_rec(f"BN0{i}", ts=i * 100))

        self.assertEqual([r.patient_id for r in buf.get_recent(3)], ["BN05", "BN04", "BN03"])
        self.assertEqual([r.patient_id for r in buf.get_recent(99)], ["BN05", "BN04", "BN03", "BN02", "BN01"])

        res = buf.get_recent(2)
        res.clear()
        self.assertEqual(len(buf), 5)

    def test_scale_10000_records(self):
        buf = RecentHistoryBuffer()
        t0 = time.perf_counter()
        for i in range(10_000):
            buf.append(_make_rec(f"BN{i:05d}", ts=i))
        append_s = time.perf_counter() - t0

        t1 = time.perf_counter()
        top5 = buf.get_recent(5)
        query_s = time.perf_counter() - t1

        self.assertEqual([r.patient_id for r in top5], ["BN09999", "BN09998", "BN09997", "BN09996", "BN09995"])
        self.assertLess(append_s, 2.0)
        self.assertLess(query_s, 0.05)


class TestHaiFilePersistence(unittest.TestCase):
    def test_json_and_csv_roundtrip_vietnamese(self):
        sample = [
            _make_rec("BN01", "Lê Hồng Bảo Ân", 1, 1000),
            PatientRecord("BN02", "Phùng Quang Thanh", 4, 1100, status="WAITING", completed_timestamp=0),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            jpath = os.path.join(tmp, "records.json")
            cpath = os.path.join(tmp, "records.csv")

            FilePersistence(jpath).save_all(sample)
            self.assertEqual(FilePersistence(jpath).load_all(), sample)

            FilePersistence(cpath).save_all(sample)
            self.assertEqual(FilePersistence(cpath).load_all(), sample)

    def test_missing_and_empty_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(FilePersistence(os.path.join(tmp, "none.json")).load_all(), [])
            self.assertEqual(FilePersistence(os.path.join(tmp, "none.csv")).load_all(), [])

            empty_j = os.path.join(tmp, "empty.json")
            open(empty_j, "w", encoding="utf-8").close()
            self.assertEqual(FilePersistence(empty_j).load_all(), [])

            empty_c = os.path.join(tmp, "empty.csv")
            open(empty_c, "w", encoding="utf-8").close()
            self.assertEqual(FilePersistence(empty_c).load_all(), [])

    def test_malformed_json_and_csv_missing_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_j = os.path.join(tmp, "bad.json")
            with open(bad_j, "w", encoding="utf-8") as f:
                f.write("{broken json")
            with self.assertRaises(ValueError):
                FilePersistence(bad_j).load_all()

            bad_c = os.path.join(tmp, "bad.csv")
            with open(bad_c, "w", encoding="utf-8") as f:
                f.write("patient_id,full_name\nBN01,An\n")
            with self.assertRaises(ValueError):
                FilePersistence(bad_c).load_all()


if __name__ == "__main__":
    unittest.main(verbosity=2)
