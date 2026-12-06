"""
助力计数服务 - 超轻量，单文件，零依赖
启动: nohup python counter_server.py &
端口: 9876
存储: counter.json
"""
import json, os
from http.server import HTTPServer, BaseHTTPRequestHandler

PORT = 9876
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "counter.json")

def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False)

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        data = load()
        key = self.path.lstrip("/") or "sca-story"
        count = data.get(key, 0)
        body = json.dumps({"key": key, "count": count}, ensure_ascii=False)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body.encode())))
        self.end_headers()
        self.wfile.write(body.encode())

    def do_POST(self):
        data = load()
        key = self.path.lstrip("/") or "sca-story"
        data[key] = data.get(key, 0) + 1
        save(data)
        body = json.dumps({"key": key, "count": data[key]}, ensure_ascii=False)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body.encode())))
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass

HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
