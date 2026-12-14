"""Localhost-only HTTP bridge so ANY browser (including Firefox!) can control KT02H20 safely.

No WebHID needed — all USB HID traffic happens inside Python via kt_core/kt_hid_win
with hard safety allowlists, 0x66 byte1=0x02 lock, readback verification, and backups.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import sys
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, Tuple

from kt_core import BACKUP_DIR, BASE_DIR, KTManager
from kt_safety import SafetyError

WEB_DIR = BASE_DIR / "web"
MAX_BODY_BYTES = 2 * 1024 * 1024  # 2 MB cap for backup JSON uploads


def _make_handler(mgr: KTManager, port: int):
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    allowed_origins = {f"http://127.0.0.1:{port}", f"http://localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args) -> None:
            sys.stdout.write(f"[HTTP] {fmt % args}\n")
            sys.stdout.flush()

        def _check_local_guard(self, is_post: bool = False) -> bool:
            host = (self.headers.get("Host") or "").strip().lower()
            if host not in allowed_hosts:
                self._send_json(403, {"ok": False, "error": f"拒绝非本机 Host：{host}"})
                return False
            origin = (self.headers.get("Origin") or "").strip().lower()
            if is_post and origin and origin not in allowed_origins:
                self._send_json(403, {"ok": False, "error": f"拒绝跨站 Origin：{origin}"})
                return False
            return True

        def _send_json(self, code: int, payload: Dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> Dict:
            length = int(self.headers.get("Content-Length") or "0")
            if length < 0 or length > MAX_BODY_BYTES:
                raise SafetyError(f"请求体大小异常：{length}")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise SafetyError("JSON 顶层必须是对象")
            return data

        def _serve_static(self, req_path: str) -> None:
            clean = urllib.parse.unquote(req_path.split("?", 1)[0])
            if clean in ("/", ""):
                clean = "/index.html"
            rel = clean.lstrip("/")
            if ".." in rel.split("/") or "\\" in rel:
                self._send_json(403, {"ok": False, "error": "路径越界拦截"})
                return
            target = (WEB_DIR / rel).resolve()
            if not str(target).startswith(str(WEB_DIR.resolve())) or not target.is_file():
                self._send_json(404, {"ok": False, "error": "未找到文件"})
                return
            ctype, _ = mimetypes.guess_type(str(target))
            if target.suffix == ".js":
                ctype = "application/javascript; charset=utf-8"
            elif target.suffix == ".css":
                ctype = "text/css; charset=utf-8"
            elif target.suffix == ".html":
                ctype = "text/html; charset=utf-8"
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self';",
            )
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            if not self._check_local_guard(is_post=False):
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            try:
                if path == "/api/status":
                    self._send_json(200, {"ok": True, "data": mgr.get_status()})
                elif path == "/api/raw":
                    qs = urllib.parse.parse_qs(parsed.query)
                    lang = "en" if (qs.get("lang") or ["zh"])[0].lower() == "en" else "zh"
                    self._send_json(200, {"ok": True, "data": mgr.get_raw_256(lang=lang)})
                elif path == "/api/backups":
                    self._send_json(200, {"ok": True, "data": mgr.list_backups()})
                elif path == "/api/backups/download":
                    qs = urllib.parse.parse_qs(parsed.query)
                    fname = (qs.get("file") or [""])[0]
                    rec = mgr.load_backup(fname)
                    raw = json.dumps(rec, indent=2, ensure_ascii=False).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                else:
                    self._serve_static(path)
            except SafetyError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            except ConnectionError as exc:
                self._send_json(503, {"ok": False, "error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(404, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})

        def do_POST(self) -> None:
            if not self._check_local_guard(is_post=True):
                return
            path = urllib.parse.urlparse(self.path).path
            try:
                body = self._read_json()
                if path == "/api/apply":
                    res = mgr.apply_patch(body)
                    self._send_json(200, {"ok": True, "data": res})
                elif path == "/api/commit":
                    if body.get("confirm") != "COMMIT":
                        raise SafetyError("缺少显式固化确认令牌 confirm=COMMIT")
                    res = mgr.hid.commit_nvram()
                    self._send_json(200, {"ok": True, "data": res})
                elif path == "/api/backup":
                    res = mgr.create_backup(
                        label=str(body.get("label") or ""),
                        note=str(body.get("note") or ""),
                        locked=False,
                    )
                    self._send_json(200, {"ok": True, "data": res})
                elif path == "/api/backup/factory":
                    res = mgr.create_factory_backup_pair(
                        dual_copy=bool(body.get("dual_copy", True)),
                        note=str(body.get("note") or ""),
                    )
                    self._send_json(200, {"ok": True, "data": res})
                elif path == "/api/backups/import":
                    rec = body.get("record")
                    if not isinstance(rec, dict):
                        raise SafetyError("缺少 record JSON 对象")
                    res = mgr.import_backup_json(rec, label=body.get("label"))
                    self._send_json(200, {"ok": True, "data": res})
                elif path == "/api/backups/delete":
                    fname = str(body.get("filename") or "")
                    res = mgr.delete_backup(fname)
                    self._send_json(200, {"ok": True, "data": res})
                elif path == "/api/restore":
                    fname = str(body.get("filename") or "")
                    commit = bool(body.get("commit", False))
                    if commit and body.get("confirm") != "COMMIT":
                        raise SafetyError("固化还原需要显式确认 confirm=COMMIT")
                    res = mgr.restore_backup(fname, commit=commit)
                    self._send_json(200, {"ok": True, "data": res})
                else:
                    self._send_json(404, {"ok": False, "error": f"未知接口：{path}"})
            except SafetyError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            except ConnectionError as exc:
                self._send_json(503, {"ok": False, "error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(404, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})

    return Handler


def find_free_port(preferred: int) -> int:
    import socket

    for p in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                continue
    return preferred


def main() -> None:
    ap = argparse.ArgumentParser(description="KT02H20 安全本地控制台（兼容 Firefox / Chrome / Edge）")
    ap.add_argument("--port", type=int, default=8765, help="监听端口（仅绑定 127.0.0.1）")
    ap.add_argument("--open", action="store_true", help="启动后自动打开浏览器")
    args = ap.parse_args()

    port = find_free_port(args.port)
    mgr = KTManager()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), _make_handler(mgr, port))
    url = f"http://127.0.0.1:{port}/"
    print("=" * 60)
    print("  KT02H20 安全 DSP 控制台已启动（兼容 Firefox / Chrome / Edge）")
    print(f"  打开地址: {url}")
    print(f"  备份目录: {BACKUP_DIR}")
    print("  安全锁: 仅监听 127.0.0.1 | 禁用 0x54 / 0x43 / 0x40..0x5B | 锁死 0x66 byte1=0x02")
    print("  按 Ctrl+C 退出")
    print("=" * 60)
    if args.open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n正在关闭服务...")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
