"""Exercise the deployable files over loopback, not a cloud endpoint."""

import http.client
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"


class StaticSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = partial(SimpleHTTPRequestHandler, directory=str(PUBLIC))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.addClassCleanup(server.server_close)
        cls.address = server.server_address
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        cls.addClassCleanup(worker.join)
        cls.addClassCleanup(server.shutdown)

    def get(self, path):
        client = http.client.HTTPConnection(*self.address, timeout=3)
        try:
            client.request("GET", path)
            response = client.getresponse()
            return response.status, response.headers.get_content_type(), response.read()
        finally:
            client.close()

    def test_home_is_korean_html_with_health_path(self):
        status, mime, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertEqual(mime, "text/html")
        page = body.decode("utf-8")
        self.assertIn('lang="ko"', page)
        self.assertIn("/health", page)
        self.assertNotIn("Directory listing", page)

    def test_health_is_exact_and_repeatable(self):
        for _ in range(2):
            status, _, body = self.get("/health")
            self.assertEqual(status, 200)
            self.assertEqual(body, b"OK")

    def test_unknown_and_internal_paths_are_not_published(self):
        for path in ("/missing", "/README.md", "/.git/config",
                     "/docs/cleanup-checklist.md", "/%2e%2e/README.md"):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], 404)

    def test_only_two_regular_files_are_in_the_web_root(self):
        self.assertTrue(PUBLIC.is_dir(), "public/ is missing")
        self.assertFalse(PUBLIC.is_symlink())
        files = list(PUBLIC.iterdir())
        self.assertCountEqual([p.name for p in files], ["index.html", "health"])
        self.assertTrue(all(p.is_file() and not p.is_symlink() for p in files))


if __name__ == "__main__":
    unittest.main()
