import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from dsa_core.clinic_engine import ClinicEngine
from persistence.storage import FilePersistence

STORAGE = FilePersistence("data/clinic_records.json")
ENGINE = ClinicEngine()

# Nạp dữ liệu từ Persistence nếu có; ngược lại tạo sẵn dữ liệu mẫu để demo trực quan
_loaded = STORAGE.load_all()
if _loaded:
    ENGINE.bulk_load(_loaded)
else:
    ENGINE.add_patient("BN001", "Lê Hồng Bảo Ân", 3, arrival_timestamp=1001, diagnosis_notes="Sốt nhẹ")
    ENGINE.add_patient("BN002", "Phùng Quang Thanh", 1, arrival_timestamp=1005, diagnosis_notes="Đau ngực cấp")
    ENGINE.add_patient("BN003", "Phạm Tấn Dũng", 3, arrival_timestamp=1002, diagnosis_notes="Đau họng")
    ENGINE.add_patient("BN004", "Võ Lê Duy", 2, arrival_timestamp=1008, diagnosis_notes="Gãy tay")


class VisualizerHandler(BaseHTTPRequestHandler):
    def _render_page(
        self,
        message: str = "",
        recent_k: int = 5,
        search_result: str = "",
    ) -> str:
        stats = ENGINE.stats()
        heap_items = ENGINE.triage_heap.raw_entries()
        heap_rows = ""
        for idx, entry in enumerate(heap_items):
            rec = ENGINE.get_patient(entry.patient_id)
            is_stale = (rec is None or rec.status != "WAITING" or rec.version != entry.version)
            badge = (
                "<span style='color:#dc2626;font-weight:bold'>STALE (Rác Lazy Deletion)</span>"
                if is_stale
                else "<span style='color:#16a34a;font-weight:bold'>ACTIVE</span>"
            )
            heap_rows += (
                f"<tr><td>{idx}</td><td>{html.escape(entry.patient_id)}</td>"
                f"<td>Triage {entry.triage_level}</td><td>{entry.arrival_timestamp}</td>"
                f"<td>v{entry.version}</td><td>{badge}</td></tr>"
            )

        # REQ-4: Hiển thị K ca khám hoàn tất gần nhất từ RecentHistoryBuffer
        recent_items = ENGINE.get_recent_completed(recent_k)
        history_rows = ""
        for rank, rec in enumerate(recent_items, start=1):
            history_rows += (
                f"<tr><td>#{rank} (Mới)</td><td>{html.escape(rec.patient_id)}</td>"
                f"<td>{html.escape(rec.full_name)}</td><td>Triage {rec.triage_level}</td>"
                f"<td>{rec.completed_timestamp}</td><td>{html.escape(rec.diagnosis_notes)}</td></tr>"
            )
        if not history_rows:
            history_rows = "<tr><td colspan='6'>Chưa có ca khám nào hoàn tất.</td></tr>"

        search_block = (
            f"<div class='card'><b>Kết quả tra cứu / tìm tiền tố:</b><pre>{html.escape(search_result)}</pre></div>"
            if search_result
            else ""
        )

        return f"""<!DOCTYPE html>
<html lang="vi">
<head><meta charset="utf-8"><title>Clinic DSA Visualizer</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 24px; background: #f8fafc; color: #0f172a; }}
.card {{ background: white; padding: 16px; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.1); margin-bottom: 16px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #cbd5e1; padding: 8px; text-align: left; font-size: 14px; }}
th {{ background: #e2e8f0; }}
input, select, button {{ padding: 6px 10px; margin: 4px; }}
form {{ margin-bottom: 6px; }}
pre {{ background: #f1f5f9; padding: 10px; border-radius: 6px; overflow-x: auto; }}
</style></head>
<body>
<h2>Clinic Records &amp; Decision Engine — DSA Core Visualizer</h2>
<div class="card"><b>Thông báo:</b> {html.escape(message or "Sẵn sàng thao tác.")}<br/>
<b>Thống kê RAM:</b> Tổng HS: {stats['total_records']} | Đang chờ: {stats['waiting_patients']} |
Đã hoàn tất (REQ-4): {stats['completed_count']} |
Kích thước mảng Heap: {stats['heap_physical_size']} | Bản ghi Stale trong Heap: {stats['stale_entries_in_heap']}</div>

{search_block}

<div class="card">
<h3>Thao tác nghiệp vụ (Gọi trực tiếp DSA Core &amp; Persistence)</h3>
<form method="post">
  <input type="hidden" name="action" value="add">
  ID: <input name="pid" required placeholder="BN005">
  Tên: <input name="name" required placeholder="Phạm Văn Em">
  Triage: <select name="triage"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select>
  <button type="submit">Tiếp nhận mới</button>
</form>
<form method="post">
  <input type="hidden" name="action" value="lookup">
  ID: <input name="pid" required placeholder="BN001">
  <button type="submit">[MC1] Tra cứu theo ID</button>
</form>
<form method="post">
  <input type="hidden" name="action" value="call">
  <button type="submit">[MC2] Gọi bệnh nhân ưu tiên cao nhất</button>
</form>
<form method="post">
  <input type="hidden" name="action" value="update">
  ID: <input name="pid" required placeholder="BN001">
  Triage mới: <select name="triage"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select>
  <button type="submit">[REQ-3] Đổi mức ưu tiên</button>
</form>
<form method="post">
  <input type="hidden" name="action" value="cancel">
  ID: <input name="pid" required placeholder="BN003">
  <button type="submit">[REQ-3] Hủy lượt chờ</button>
</form>
<form method="post">
  <input type="hidden" name="action" value="complete">
  ID: <input name="pid" required placeholder="BN002">
  Chẩn đoán: <input name="diag" placeholder="Đã kê đơn">
  <button type="submit">[REQ-4] Hoàn tất ca khám</button>
</form>
<form method="post">
  <input type="hidden" name="action" value="prefix">
  Tiền tố tên: <input name="prefix" required placeholder="Nguyễn">
  <button type="submit">[REQ-5] Tìm theo tiền tố</button>
</form>
<form method="post" style="display:inline-block;">
  <input type="hidden" name="action" value="save">
  <button type="submit">[Persistence] Lưu JSON</button>
</form>
<form method="post" style="display:inline-block;">
  <input type="hidden" name="action" value="load">
  <button type="submit">[Persistence] Nạp lại JSON</button>
</form>
</div>

<div class="card">
<h3>[REQ-4] Lịch sử K ca khám hoàn tất gần nhất — RecentHistoryBuffer (O(1) append / O(K) query)</h3>
<form method="post">
  <input type="hidden" name="action" value="recent">
  Số lượng K: <input name="k" type="number" min="0" value="{recent_k}" style="width:70px;">
  <button type="submit">Xem K ca gần nhất</button>
</form>
<table><tr><th>Thứ tự</th><th>Patient ID</th><th>Họ tên</th><th>Triage</th><th>Completed TS</th><th>Chẩn đoán</th></tr>
{history_rows}</table>
</div>

<div class="card">
<h3>Trạng thái mảng nội bộ CustomMinHeap (Quan sát Lazy Deletion &amp; Versioning)</h3>
<table><tr><th>Index</th><th>Patient ID</th><th>Triage</th><th>Arrival TS</th><th>Entry Version</th><th>Trạng thái đối chiếu Hash Table</th></tr>
{heap_rows}</table>
</div>
</body></html>"""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(self._render_page().encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(length).decode("utf-8"))
        action = data.get("action", [""])[0]
        msg = ""
        recent_k = 5
        search_result = ""
        try:
            if action == "add":
                rec = ENGINE.add_patient(data["pid"][0], data["name"][0], int(data["triage"][0]))
                msg = f"Đã tiếp nhận {rec.patient_id} ({rec.full_name}) mức {rec.triage_level}"
            elif action == "lookup":
                rec = ENGINE.get_patient(data["pid"][0])
                search_result = str(rec.to_dict()) if rec else f"Không tìm thấy ID '{data['pid'][0]}'."
                msg = "Đã tra cứu MC1 qua CustomHashTable."
            elif action == "call":
                rec = ENGINE.call_next_patient()
                msg = (
                    f"Gọi khám: {rec.patient_id} - {rec.full_name} (Triage {rec.triage_level})"
                    if rec
                    else "Hàng đợi rỗng!"
                )
            elif action == "update":
                ok = ENGINE.update_triage(data["pid"][0], int(data["triage"][0]))
                msg = "Đã cập nhật mức ưu tiên (tăng version + push entry mới)." if ok else "Không thể cập nhật."
            elif action == "cancel":
                ok = ENGINE.cancel_patient(data["pid"][0])
                msg = "Đã hủy lượt chờ (Lazy Deletion)." if ok else "Không thể hủy."
            elif action == "complete":
                diag = data.get("diag", [""])[0]
                ok = ENGINE.complete_examination(data["pid"][0], diagnosis_notes=diag)
                msg = "Đã hoàn tất ca khám và ghi vào RecentHistoryBuffer (REQ-4)." if ok else "Không thể hoàn tất."
            elif action == "recent":
                recent_k = int(data.get("k", ["5"])[0])
                msg = f"Đang hiển thị tối đa {recent_k} ca khám hoàn tất gần nhất."
            elif action == "prefix":
                prefix = data.get("prefix", [""])[0]
                matches = ENGINE.search_by_name_prefix(prefix, limit=20)
                search_result = (
                    "\n".join(f"{r.patient_id} | {r.full_name} | {r.status}" for r in matches)
                    if matches
                    else f"Không có hồ sơ nào bắt đầu bằng '{prefix}'."
                )
                msg = f"Tìm thấy {len(matches)} hồ sơ khớp tiền tố '{prefix}'."
            elif action == "save":
                STORAGE.save_all(ENGINE.patient_table.values())
                msg = f"Đã lưu {len(ENGINE.patient_table)} hồ sơ xuống {STORAGE.filepath}."
            elif action == "load":
                records = STORAGE.load_all()
                ENGINE.bulk_load(records)
                msg = f"Đã nạp {len(records)} hồ sơ từ {STORAGE.filepath} vào DSA Core."
        except Exception as exc:
            msg = f"Lỗi: {exc}"

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(
            self._render_page(msg, recent_k=recent_k, search_result=search_result).encode("utf-8")
        )


if __name__ == "__main__":
    print("Đang chạy DSA Visualizer tại http://127.0.0.1:8080 ...")
    HTTPServer(("127.0.0.1", 8080), VisualizerHandler).serve_forever()
