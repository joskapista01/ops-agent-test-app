import contextlib
import http.server
import io
import os
import sys
import threading
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import app


class AppTest(unittest.TestCase):
    def run_main(self, **env):
        """Runs main() with a server that returns at once. Gives back the log."""
        out = io.StringIO()
        with (mock.patch.dict(os.environ, env, clear=True), mock.patch("time.sleep"),
              mock.patch("http.server.ThreadingHTTPServer"), contextlib.redirect_stdout(out)):
            app.main()
        return out.getvalue()

    def test_starts_and_listens(self):
        log = self.run_main(CACHE_MB="8")
        self.assertIn("cache 8/8 MB", log)
        self.assertIn("listening on :8080", log)
        self.assertNotIn("customer note", log)

    def test_cache_holds_the_configured_size(self):
        with mock.patch("time.sleep"), contextlib.redirect_stdout(io.StringIO()):
            cache = app.warm_cache(16)
        self.assertEqual(sum(map(len, cache)), 16 * 1024 * 1024)

    def test_cache_size_must_be_a_number(self):
        with self.assertRaises(ValueError):
            self.run_main(CACHE_MB="8MB")

    def test_order_note_is_logged(self):
        self.assertIn("customer note: leave at the door", self.run_main(CACHE_MB="8", ORDER_NOTE="leave at the door"))

    def test_answers_requests(self):
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(f"http://127.0.0.1:{server.server_port}/", timeout=5) as reply:
                self.assertEqual((reply.status, reply.read()), (200, b"ok\n"))
            server.shutdown()


if __name__ == "__main__":
    unittest.main()
