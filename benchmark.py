"""D5. Đo theo lô, so sánh từng kết quả bên ngoài vùng đo."""
import csv
import platform
from pathlib import Path
from random import Random
from statistics import mean
from time import perf_counter_ns
from dsa_core.clinic_engine import ClinicEngine
from persistence.storage import FilePersistence
from generate_data import filename, SIZES, SEED

ROUNDS, COUNT = 5, 50


def measure(fn, queries):
    start = perf_counter_ns()
    answers = [fn(q) for q in queries]
    elapsed = perf_counter_ns() - start
    return elapsed / len(queries) / 1000, [a.patient_id if a else None for a in answers]


def trial(n, r):
    store = FilePersistence(filename(n))
    records = store.load_all()
    scan = store.load_all()
    engine = ClinicEngine()
    engine.bulk_load(records)
    if len(records) != n or engine.stats()["waiting_patients"] != n:
        raise ValueError("Hãy chạy generate_data.py trước.")
    rng = Random(SEED + r)
    ids = [item.patient_id for item in rng.sample(records, COUNT*4//5)]
    ids += ["XX000000"] * (COUNT - len(ids))
    rng.shuffle(ids)

    def linear_call(_):
        best = engine.naive_find_next_waiting(scan)
        if best:
            best.status = "IN_EXAMINATION"
        return best

    for task, queries, fast, slow in (
        ("MC1", ids, engine.get_patient, lambda key: engine.naive_find_by_id(scan, key)),
        ("MC2", range(COUNT), lambda _: engine.call_next_patient(), linear_call)
    ):
        if r % 2:
            a, x = measure(fast, queries)
            b, y = measure(slow, queries)
        else:
            b, y = measure(slow, queries)
            a, x = measure(fast, queries)
        if x != y or (task == "MC2" and (None in x or len(set(x)) != COUNT)):
            raise RuntimeError(f"Sai đối chứng {task}, n={n}, vòng {r}")
        yield [n, task, r, COUNT, a, b, "PASS"]


def main():
    out = Path("evidence")
    out.mkdir(exist_ok=True)
    rows, summary = [], []
    for n in SIZES:
        for r in range(1, ROUNDS+1):
            rows.extend(trial(n, r))
        for task in ("MC1", "MC2"):
            group = [row for row in rows if row[:2] == [n, task]]
            a, b = [mean(row[i] for row in group) for i in (4, 5)]
            summary.append([n, task, round(a, 4), round(b, 4), round(b/a, 2)])
            print(summary[-1], flush=True)
    for name, header, data in (
        ("raw", "n task round count engine_us scan_us check", rows),
        ("summary", "n task engine_us scan_us speedup", summary)
    ):
        with (out / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(data)
    (out / "environment.txt").write_text(platform.platform() + " Python " +
        platform.python_version() + f" seed={SEED} rounds={ROUNDS} count={COUNT}\n")


if __name__ == "__main__":
    main()
