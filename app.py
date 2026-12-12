"""Loopback storefront, Brew Buddy and benchmark results. Python 3.9+."""
import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.parse import urlsplit
import baseline
import buddy

PUBLIC = baseline.ROOT / "public"


class Handler(SimpleHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urlsplit(self.path).path == "/api/results":
            path = baseline.ROOT / "eval/report.json"
            if path.is_file():
                self.send_json(200, json.loads(path.read_text(encoding="utf-8")))
            else:
                self.send_json(503, {"error":"The benchmark has not been graded yet."})
            return
        super().do_GET()

    def list_directory(self, path):
        self.send_error(404)
        return None

    def do_POST(self):
        if self.path != "/api/ask":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError()
            data = json.loads(self.rfile.read(length))
            question = data.get("question") if isinstance(data,dict) else None
            if not isinstance(question, str) or not 1 <= len(question.strip()) <= 500:
                raise ValueError()
        except (ValueError, UnicodeError):
            self.send_json(400, {"error":"Enter a question of 1 to 500 characters."})
            return
        try:
            self.send_json(200, buddy.answer(question.strip()))
        except (URLError, TimeoutError, OSError, KeyError, ValueError):
            self.send_json(503, {"error":"The local model is unavailable. Start it using the README, or inspect the recorded answers in Benchmark."})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(PUBLIC)))
    print(f"Daily Brew is running at http://127.0.0.1:{args.port}/", flush=True)
    server.serve_forever()
