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
# Đo hiệu năng MC1 và MC2, so sánh với phương pháp quét tuần tự
# MC1: Tìm kiếm bệnh nhân theo mã bằng Hash Table
# MC2: Gọi bệnh nhân tiếp theo bằng Min Heap

# Hàm đo thời gian thực hiện trung bình của một truy vấn
def measure(fn, queries):
    start = perf_counter_ns()
    answers = [fn(q) for q in queries]
    elapsed = perf_counter_ns() - start
    # Tính thời gian trung bình và chuyển từ ns sang µs
    # Trả về danh sách mã bệnh nhân để đối chiếu kết quả
    return elapsed / len(queries) / 1000, [a.patient_id if a else None for a in answers]

# Thực hiện một vòng benchmark với n hồ sơ, r là số thứ tự vòng đo
def trial(n, r):
    store = FilePersistence(filename(n))
    
    # Đọc hai bộ dữ liệu độc lập để tránh ảnh hưởng lẫn nhau
    # khi thay đổi trạng thái bệnh nhân trong MC2
    records = store.load_all()
    scan = store.load_all()
    
     # Khởi tạo hệ thống và nạp dữ liệu vào RAM trước khi đo
    engine = ClinicEngine()
    engine.bulk_load(records)
    if len(records) != n or engine.stats()["waiting_patients"] != n:
        raise ValueError("Hãy chạy generate_data.py trước.")
    rng = Random(SEED + r)
    
    # Chọn ngẫu nhiên 80% mã bệnh nhân có tồn tại (40 mã)
    ids = [item.patient_id for item in rng.sample(records, COUNT*4//5)]

    # Bổ sung 20% truy vấn với mã không tồn tại (10 lần)
    ids += ["XX000000"] * (COUNT - len(ids))
    rng.shuffle(ids)
    
    # Phương pháp quét tuần tự dùng để đối chứng với MC2
    # Dấu _ biểu thị tham số không cần sử dụng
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
        # Kiểm tra kết quả của hai phương pháp có giống nhau không
        # Riêng MC2 phải gọi đủ 50 bệnh nhân và không được trùng mã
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

