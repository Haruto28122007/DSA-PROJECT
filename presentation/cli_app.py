from dsa_core.clinic_engine import ClinicEngine
from persistence.storage import FilePersistence


def print_record(rec) -> None:
    if rec is None:
        print("  -> Không tìm thấy bản ghi phù hợp.")
        return
    print(
        f"  [{rec.patient_id}] {rec.full_name} | Mức ưu tiên: {rec.triage_level} | "
        f"Đến lúc: {rec.arrival_timestamp} | Trạng thái: {rec.status} | "
        f"Bác sĩ: {rec.doctor_id} | Version: {rec.version} | Ghi chú: {rec.diagnosis_notes}"
    )


def run_cli():
    storage = FilePersistence("data/clinic_records.json")
    engine = ClinicEngine()
    loaded = storage.load_all()
    engine.bulk_load(loaded)
    print(f"Đã nạp {len(loaded)} hồ sơ từ tầng Persistence lên DSA Core.")

    while True:
        print("1. Tiếp nhận bệnh nhân mới")
        print("2. [MC1] Tra cứu hồ sơ theo mã bệnh nhân (patient_id)")
        print("3. [MC2] Gọi bệnh nhân ưu tiên cao nhất tiếp theo")
        print("4. [REQ-3a] Cập nhật mức độ ưu tiên bệnh nhân đang chờ")
        print("5. [REQ-3b] Hủy lượt chờ của bệnh nhân")
        print("6. Hoàn tất ca khám (Chuyển sang COMPLETED)")
        print("7. [REQ-4] Xem K ca khám vừa hoàn tất gần nhất")
        print("8. [REQ-5] Tìm kiếm bệnh nhân theo tiền tố họ tên")
        print("9. Xem trạng thái nội bộ DSA Core (Hash / Heap / Lazy Deletion)")
        print("0. Lưu dữ liệu xuống Persistence & Thoát")
        choice = input("Chọn chức năng (0-9): ").strip()

        try:
            if choice == "1":
                pid = input("  Mã bệnh nhân (vd BN001): ").strip()
                name = input("  Họ và tên: ").strip()
                triage = int(input("  Mức ưu tiên (1=Nguy kịch .. 5=Thường): ").strip())
                doc = input("  Mã bác sĩ (mặc định DOC_01): ").strip() or "DOC_01"
                note = input("  Triệu chứng ban đầu: ").strip()
                rec = engine.add_patient(pid, name, triage, doctor_id=doc, diagnosis_notes=note)
                print("  -> Tiếp nhận thành công:")
                print_record(rec)

            elif choice == "2":
                pid = input("  Nhập patient_id cần tra cứu: ").strip()
                print_record(engine.get_patient(pid))

            elif choice == "3":
                rec = engine.call_next_patient()
                if rec is None:
                    print("  -> Hàng đợi hiện tại đang rỗng, không còn bệnh nhân chờ.")
                else:
                    print("  -> Mời bệnh nhân tiếp theo vào khám:")
                    print_record(rec)

            elif choice == "4":
                pid = input("  Nhập patient_id cần đổi ưu tiên: ").strip()
                new_t = int(input("  Mức ưu tiên mới (1..5): ").strip())
                ok = engine.update_triage(pid, new_t)
                print("  -> Cập nhật thành công." if ok else "  -> Không thể cập nhật (không tồn tại hoặc không ở trạng thái WAITING).")

            elif choice == "5":
                pid = input("  Nhập patient_id cần hủy lượt chờ: ").strip()
                ok = engine.cancel_patient(pid)
                print("  -> Đã hủy lượt chờ." if ok else "  -> Không thể hủy (không tồn tại hoặc không ở trạng thái WAITING).")

            elif choice == "6":
                pid = input("  Nhập patient_id hoàn tất khám: ").strip()
                diag = input("  Ghi chú chẩn đoán: ").strip()
                ok = engine.complete_examination(pid, diagnosis_notes=diag)
                print("  -> Đã chốt hoàn tất ca khám." if ok else "  -> Không hợp lệ (chưa tiếp nhận hoặc đã hoàn tất/hủy).")

            elif choice == "7":
                k = int(input("  Nhập số lượng K ca gần nhất cần xem: ").strip())
                recent = engine.get_recent_completed(k)
                print(f"  -> Có {len(recent)} ca hoàn tất gần nhất:")
                for item in recent:
                    print_record(item)

            elif choice == "8":
                prefix = input("  Nhập tiền tố họ tên cần tìm: ").strip()
                if not prefix:
                    print("Hãy nhập phần đầu họ tên.")
                    continue
                matches = engine.search_by_name_prefix(prefix)
                if not matches:
                    print("Không tìm thấy bệnh nhân phù hợp.")
                    continue
                print(f"  -> Tìm thấy {len(matches)} hồ sơ khớp tiền tố '{prefix}':")
                for item in matches:
                    print_record(item)

            elif choice == "9":
                print("  -> Thống kê DSA Core:", engine.stats())

            elif choice == "0":
                storage.save_all(engine.patient_table.values())
                print("Đã lưu toàn bộ hồ sơ xuống tầng Persistence. Tạm biệt!")
                break
            else:
                print("  -> Lựa chọn không hợp lệ.")
        except ValueError as err:
            print(f"  [Lỗi dữ liệu]: {err}")


if __name__ == "__main__":
    run_cli()
