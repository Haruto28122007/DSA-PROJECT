"""Dữ liệu mô phỏng, không dùng hồ sơ thật."""
from random import Random
from dsa_core.models import PatientRecord
from persistence.storage import FilePersistence

SIZES = (10_000, 100_000)
SEED = 2026


def generate(n, seed=SEED):
    rng = Random(seed)
    surnames = "Nguyễn Lê Trần Võ Phạm Hồ Đặng Đỗ Hoàng Bùi".split()
    middle = "Thanh Văn Thị Minh Ngọc Gia Quang Anh".split()
    given = "An Bình Châu Duy Dũng Hải Hùng Lan Linh Nam Như Tâm Tú Vy Ân".split()
    records = []
    for i in range(n):
        name = " ".join(rng.choice(part) for part in (surnames, middle, given))
        records.append(PatientRecord(f"BN{i+1:06d}", name, rng.randint(1, 5),
                                     1700000000000 + i * 1000, f"DOC_{i%10:02d}"))
    return records


def filename(n):
    return f"data/records_{n//1000}k.json"


if __name__ == "__main__":
    for size in SIZES:
        FilePersistence(filename(size)).save_all(generate(size))
        print(filename(size), size)
