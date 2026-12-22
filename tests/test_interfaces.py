"""Tách tệp thử khỏi dữ liệu demo. Chỉ lắng nghe trên loopback."""
import contextlib
import io
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode
from urllib.request import urlopen

from dsa_core.clinic_engine import ClinicEngine
from persistence.storage import FilePersistence
from presentation import cli_app


class Interfaces(unittest.TestCase):
    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            store = FilePersistence(Path(folder) / "demo.json")
            out = io.StringIO()
            keys = ["1", "b", "Võ An", "2", "", "", "8", "võ", "8", " ", "0"]
            with patch.object(cli_app, "FilePersistence", return_value=store), \
                 patch("builtins.input", side_effect=keys), contextlib.redirect_stdout(out):
                cli_app.run_cli()
            self.assertIn("Tìm thấy 1 hồ sơ", out.getvalue())
            self.assertIn("Hãy nhập", out.getvalue())
            self.assertEqual(store.load_all()[0].patient_id, "B")

    def test_web(self):
        from presentation import web_visualizer as web
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(web, "STORAGE", FilePersistence(Path(folder) / "web.json")), \
             patch.object(web, "ENGINE", ClinicEngine()), \
             patch.object(web.VisualizerHandler, "log_message"), \
             web.HTTPServer(("127.0.0.1", 0), web.VisualizerHandler) as srv:
            worker = threading.Thread(target=srv.serve_forever, daemon=True)
            worker.start()
            def request(action=None, **kw):
                body = urlencode(dict(action=action, **kw)).encode() if action else None
                with urlopen(f"http://127.0.0.1:{srv.server_port}/", body, timeout=5) as r:
                    return r.read().decode()
            try:
                self.assertIn("<title>Clinic DSA Visualizer</title>", request())
                for pid in ("A", "B", "C"):
                    self.assertIn("Đã tiếp nhận", request("add", pid=pid, name="Võ An", triage=3))
                self.assertIn("Trùng mã bệnh nhân: B", request("add", pid="b", name="An", triage=2))
                self.assertIn("Võ An", request("lookup", pid="b"))
                self.assertIn("3 hồ sơ", request("prefix", prefix="võ"))
                request("update", pid="C", triage=1)
                request("cancel", pid="A")
                self.assertIn("Gọi khám: C", request("call"))
                request("complete", pid="c", diag="Hoàn tất thử")
                self.assertIn("Hoàn tất thử", request("recent", k=1))
                request("save")
                request("cancel", pid="B")
                request("load")
                self.assertIn("Gọi khám: B", request("call"))
            finally:
                srv.shutdown()
                worker.join()
