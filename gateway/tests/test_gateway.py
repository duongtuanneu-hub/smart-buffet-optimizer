"""A real Nginx with gateway/nginx.conf, in front of the real Core or of a stand-in.

The stand-in shows what Core would receive, and answers in ways the real one never does: huge,
slow, or with headers that try to change how Nginx works. Run from the root of the repository:

    python -m unittest discover -s gateway/tests -v
"""

import contextlib
import http.client
import json
import os
import re
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if shutil.which("nginx") is None and "CI" not in os.environ:
    raise unittest.SkipTest("the gateway tests need Nginx: brew install nginx")
sys.path.insert(0, str(ROOT / "backend_core"))

from app.core.guard import RESPONSE_HEADERS
from app.core.http_errors import HTTP_ERRORS
from app.main import MAX_BODY_BYTES

MARKER = "private-diner-gw-88417"
CONFIG = (ROOT / "gateway" / "nginx.conf").read_text("utf-8")
API_BURST, WEB_BURST, OPEN_REQUESTS = 40, 200, 32
TEMPORARY = ("client_body", "proxy", "fastcgi", "uwsgi", "scgi")
ACCESS_LINE = re.compile(
    r"\d+\.\d{3} (api|web) (GET|HEAD|POST|PUT|PATCH|DELETE|OPTIONS|OTHER) \d{3} \d+\.\d{3}"
)
PROFILE = {
    "restaurant_id": "mau",
    "tier_id": "premium",
    "profile": {"capacity_g": 467, "allergens": ["sesame"], "stars": {"muc": 5}},
}


def free_port():
    with socket.socket() as one:
        one.bind(("127.0.0.1", 0))
        return one.getsockname()[1]


def wait_for(condition, seconds=20.0, what="it"):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = condition()
        if value:
            return value
        time.sleep(0.05)
    raise AssertionError(f"{what} did not happen in {seconds} s")


def answers(port):
    with socket.socket() as one:
        return one.connect_ex(("127.0.0.1", port)) == 0


def processes():
    """{pid: (parent, command)}"""
    table = subprocess.run(
        ["ps", "-A", "-ww", "-o", "pid=,ppid=,command="], capture_output=True, text=True, check=True
    ).stdout
    rows = (line.split(None, 2) for line in table.splitlines())
    return {int(row[0]): (int(row[1]), row[2]) for row in rows if len(row) == 3}


def family(pid):
    table = processes()
    found = [pid]
    for one in found:
        found += [child for child, (parent, _) in table.items() if parent == one]
    return found


def open_files(pids, *selection):
    command = ["lsof", "-nP", "-a", "-p", ",".join(map(str, pids)), *selection, "-F", "ftn"]
    return subprocess.run(command, capture_output=True, text=True).stdout.splitlines()


def listening(pids):
    """The TCP addresses these processes wait at."""
    lines = open_files(pids, "-iTCP", "-sTCP:LISTEN")
    return {line[1:] for line in lines if line.startswith("n")}


def regular_files(pids):
    """Files open now, deleted ones too. Programs and libraries have no number and are left out."""
    lines, found, numbered, kind = open_files(pids), set(), False, ""
    for line in lines:
        if line.startswith("f"):
            numbered = line[1:].isdigit()
        elif line.startswith("t"):
            kind = line[1:]
        elif line.startswith("n") and numbered and kind in ("REG", "VREG"):
            found.add(line[1:])
    return found


class StandIn(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    """Keeps what it received. The path chooses the answer."""

    daemon_threads = True
    block_on_close = False
    request_queue_size = 128

    def __init__(self, path):
        self.heads, self.bodies = [], []
        self.waiting = 0
        self.lock = threading.Lock()
        self.let_go = threading.Event()
        super().__init__(str(path), Answer)
        threading.Thread(target=self.serve_forever, args=(0.05,), daemon=True).start()

    def handle_error(self, request, client_address):
        pass  # clients that leave early are part of the tests

    def close(self):
        self.let_go.set()
        self.shutdown()
        self.server_close()


class Answer(socketserver.StreamRequestHandler):
    BIG = (MARKER + "\n").encode() * 600_000  # about 14 MB, more than sockets can hold

    def handle(self):
        head = []
        while (line := self.rfile.readline()) not in (b"\r\n", b"\n", b""):
            head.append(line.decode("latin-1").rstrip("\r\n"))
        if not head:
            return
        headers = {
            name.lower(): value.strip() for name, _, value in (x.partition(":") for x in head[1:])
        }
        self.server.heads.append(head)
        self.server.bodies.append(self.body(headers))
        path = head[0].split(" ")[1]
        if path.startswith("/hang"):
            with self.server.lock:
                self.server.waiting += 1
            self.server.let_go.wait(60)
        if path == "/drip":
            self.start(6 * len(MARKER))
            for _ in range(6):
                self.wfile.write(MARKER.encode())
                time.sleep(0.5)
        elif path == "/big":
            self.start(len(self.BIG), "X-Accel-Buffering: yes", "X-Accel-Limit-Rate: 1")
            self.wfile.write(self.BIG)
        elif path == "/elsewhere":
            self.start(2, "X-Accel-Redirect: /hang", "X-Accel-Expires: 3600")
            self.wfile.write(b"ok")
        elif path.endswith("/error"):
            self.start(2, status="500 Internal Server Error")
            self.wfile.write(b"me")
        else:
            self.start(2)
            self.wfile.write(b"ok")

    def start(self, length, *headers, status="200 OK"):
        lines = [f"HTTP/1.1 {status}", f"Content-Length: {length}", "Connection: close", *headers]
        self.wfile.write("\r\n".join([*lines, "", ""]).encode())

    def body(self, headers):
        if headers.get("transfer-encoding") != "chunked":
            return self.rfile.read(int(headers.get("content-length", 0)))
        body = b""
        while size := int(self.rfile.readline() or b"0", 16):
            body += self.rfile.read(size)
            self.rfile.readline()
        self.rfile.readline()
        return body


class GatewayCase(unittest.TestCase):
    def start(self, real=False, replace=None):
        """`replace`: {text of the configuration: another}, to shorten a wait or break a rule."""
        self.home = Path(os.path.realpath(tempfile.mkdtemp(prefix="sbohome")))
        self.run_folder = Path(os.path.realpath(tempfile.mkdtemp(prefix="sbo.")))  # mode 0700
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.addCleanup(shutil.rmtree, self.run_folder, ignore_errors=True)
        self.port = free_port()
        self.host = f"127.0.0.1:{self.port}"
        self.core_socket = self.run_folder / "core.sock"
        self.core_temporary = self.home / "core-tmp"
        self.core_temporary.mkdir()
        self.core = self.start_core() if real else StandIn(self.core_socket)
        if not real:
            self.addCleanup(self.core.close)

        text = CONFIG
        for old, new in (replace or {}).items():
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        text = text.replace("__PORT__", str(self.port)).replace("__RUN__", str(self.run_folder))
        config = self.run_folder / "nginx.conf"
        config.write_text(text, "utf-8")
        self.nginx = self.launch(
            "nginx", ["nginx", "-e", "stderr", "-p", str(self.run_folder), "-c", str(config)]
        )
        wait_for(lambda: answers(self.port) or self.nginx.poll() is not None, what="Nginx starting")
        self.assertIsNone(self.nginx.poll(), self.log("nginx.err"))

    def start_core(self):
        env = os.environ | {
            "SMART_BUFFET_DB": str(self.home / "menu.sqlite3"),
            "SMART_BUFFET_GATEWAY_SOCKET": str(self.core_socket),
            "TMPDIR": str(self.core_temporary),
            "PYTHONPATH": str(ROOT / "backend_core"),
        }
        core = self.launch("core", [sys.executable, "-m", "app", "serve"], env=env)
        wait_for(lambda: self.core_socket.exists() or core.poll() is not None, what="Core starting")
        self.assertIsNone(core.poll(), self.log("core.err"))
        return core

    def launch(self, name, command, **options):
        # Appending: Nginx opens /dev/stdout again, and must not write over what is there.
        with (
            open(self.home / f"{name}.out", "ab") as out,
            open(self.home / f"{name}.err", "ab") as err,
        ):
            process = subprocess.Popen(command, stdout=out, stderr=err, **options)
        self.addCleanup(self.end, process)
        return process

    def end(self, process):
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def log(self, name):
        return (self.home / name).read_text("utf-8")

    # -- Asking --

    def connect(self, receive_buffer=None):
        connection = socket.socket()
        self.addCleanup(connection.close)
        if receive_buffer:
            connection.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, receive_buffer)
        connection.settimeout(30)
        connection.connect(("127.0.0.1", self.port))
        return connection

    def head(self, method, path, headers):
        lines = [f"{method} {path} HTTP/1.1", *(f"{k}: {v}" for k, v in headers)]
        return "\r\n".join([*lines, "", ""]).encode()

    def read(self, connection, method="GET"):
        answer = http.client.HTTPResponse(connection, method=method)
        answer.begin()
        return answer.status, {k.lower(): v for k, v in answer.getheaders()}, answer.read()

    def ask(self, method, path, body=b"", headers=(), host=None, pieces=None):
        """`headers`: pairs, so that one can appear twice. `pieces`: sent chunked."""
        every = [("Host", self.host if host is None else host), ("Connection", "close"), *headers]
        if pieces is not None:
            every.append(("Transfer-Encoding", "chunked"))
        elif body or method in ("POST", "PUT", "PATCH"):
            every.append(("Content-Length", len(body)))
        with contextlib.closing(self.connect()) as connection:
            connection.sendall(self.head(method, path, every))
            # An answer can come, and the connection end, before all is sent.
            with contextlib.suppress(BrokenPipeError, ConnectionResetError):
                if pieces is None:
                    connection.sendall(body)
                else:
                    for piece in pieces:
                        connection.sendall(b"%x\r\n%s\r\n" % (len(piece), piece))
                    connection.sendall(b"0\r\n\r\n")
            return self.read(connection, method)

    def ask_json(self, method, path, value, **options):
        headers = [("Content-Type", "application/json"), *options.pop("headers", ())]
        return self.ask(method, path, json.dumps(value).encode(), headers, **options)

    def assert_error(self, answer, status, code, message=None):
        found, headers, body = answer
        self.assertEqual(found, status, body)
        error = json.loads(body)["error"]
        self.assertEqual((error["code"], error["field"]), (code, None))
        if message:
            self.assertEqual(error["message"], message)
        self.assertEqual(headers["content-type"], "application/json")
        self.assertEqual(headers["cache-control"], "no-store")
        for name, value in RESPONSE_HEADERS.items():
            self.assertEqual(headers[name.lower()], value)
        self.assertNotIn("nginx/", headers.get("server", ""))
        return headers

    # -- What is left behind --

    def pids(self):
        pids = family(self.nginx.pid)
        return pids + family(self.core.pid) if isinstance(self.core, subprocess.Popen) else pids

    def disk(self):
        """Changes whenever a file is made in a temporary folder, even one deleted at once."""
        folders = [self.run_folder, self.core_temporary]
        folders += [self.run_folder / name for name in TEMPORARY]
        return {
            str(f): (f.stat().st_mtime_ns, sorted(x.name for x in f.iterdir())) for f in folders
        }

    def assert_no_trace(self, before, marker=MARKER):
        self.assertEqual(self.disk(), before)
        for path in regular_files(self.pids()):
            self.assertEqual(Path(path).parent, self.home, "a file is open elsewhere")
        for path in (*self.home.rglob("*"), *self.run_folder.rglob("*")):
            if path.is_file():
                self.assertNotIn(marker.encode(), path.read_bytes(), path.name)

    def assert_logs_are_clean(self):
        self.assertEqual(self.log("nginx.err"), "")
        for line in self.log("nginx.out").splitlines():
            self.assertRegex(line, rf"^{ACCESS_LINE.pattern}$")


class RealCore(GatewayCase):
    def test_site_and_api_come_from_one_address(self):
        self.start(real=True)
        status, headers, body = self.ask("GET", "/api/v1/health")
        self.assertEqual(status, 200, body)
        for name, value in RESPONSE_HEADERS.items():
            self.assertEqual(headers[name.lower()], value)  # once: two would be joined
        self.assertEqual(headers["cache-control"], "no-store")
        self.assertEqual(headers["server"], "nginx")
        self.assertEqual(self.ask("GET", "/docs")[0], 200)

        paths = json.loads(self.ask("GET", "/openapi.json")[2])["paths"]
        self.assertEqual((len(paths), sum(map(len, paths.values()))), (12, 14))

        built = (ROOT / "backend_core/app/web/index.html").is_file()
        self.assertTrue(built or "CI" not in os.environ, "build the website first")
        if built:
            status, headers, page = self.ask("GET", "/")
            self.assertEqual(status, 200)
            self.assertIn("connect-src 'self'", headers["content-security-policy"])
            for path in re.findall(rb'(?:src|href)="(/assets/[^"]+)"', page):
                status, headers, body = self.ask("GET", path.decode())
                self.assertEqual(status, 200)
                self.assertGreater(len(body), 100)
                self.assertIn("immutable", headers["cache-control"])
                known = [("If-None-Match", headers["etag"])]
                self.assertEqual(self.ask("GET", path.decode(), headers=known)[0], 304)

        self.assert_error(self.ask("GET", "/nowhere"), 404, "not_found")
        answer = self.ask_json("POST", "/api/v1/evaluations", PROFILE)
        self.assertEqual(answer[0], 200, answer[2])
        self.assert_error(
            self.ask("GET", "/api/v1/health", host="evil.example"), 403, "invalid_host"
        )
        self.assert_logs_are_clean()

    def test_nginx_has_the_only_port(self):
        self.start(real=True)
        self.assertEqual(listening(family(self.nginx.pid)), {f"127.0.0.1:{self.port}"})
        self.assertEqual(listening(family(self.core.pid)), set())
        self.assertEqual(self.run_folder.stat().st_mode & 0o777, 0o700)

    def profiles(self):
        """(body, expected status). Each carries the marker, and room no buffer in memory has."""
        known = json.dumps(PROFILE)
        # The last of two equal keys counts: a valid request whose text still has the marker.
        twice = known.replace('"stars":', f'"stars": {{"{MARKER}": 5}}, "stars":')
        self.assertIn(MARKER, twice)
        avoided = PROFILE | {"profile": PROFILE["profile"] | {"avoided_dish_ids": [MARKER]}}
        wrong = PROFILE | {"profile": PROFILE["profile"] | {"allergens": [MARKER]}}
        texts = ((twice, 200), (json.dumps(avoided), 422), (json.dumps(wrong), 422))
        return [(text.encode() + b" " * 300_000, status) for text, status in texts]

    def assert_profile_left_no_trace(self, before, menu):
        self.assert_no_trace(before)
        self.assertEqual((self.home / "menu.sqlite3").read_bytes(), menu)
        for path in (
            *self.home.glob("*.out"),
            *self.home.glob("*.err"),
        ):  # what the calculation itself might print
            for word in ("capacity", "sesame", "stars", "avoided", "allergen"):
                self.assertNotIn(word, path.read_text("utf-8"), path.name)
        self.assert_logs_are_clean()

    def test_a_profile_leaves_no_trace(self):
        self.start(real=True)
        self.ask("GET", "/api/v1/health")
        time.sleep(0.1)
        before, menu = self.disk(), (self.home / "menu.sqlite3").read_bytes()
        kind = [("Content-Type", "application/json")]
        for name in ("advice", "evaluations"):
            for body, expected in self.profiles():
                pieces = [body[i : i + 997] for i in range(0, len(body), 997)]
                for options in ({"body": body}, {"pieces": pieces}):
                    with self.subTest(name, expected=expected, chunked="pieces" in options):
                        status, _, answer = self.ask(
                            "POST", f"/api/v1/{name}", headers=kind, **options
                        )
                        self.assertEqual(status, expected, answer)
                        self.assertNotIn(MARKER.encode(), answer)
        self.ask("GET", f"/api/v1/restaurants/{MARKER}?q={MARKER}")
        self.assert_profile_left_no_trace(before, menu)

    def test_a_profile_sent_slowly_leaves_no_trace_while_it_is_sent(self):
        self.start(real=True)
        self.ask("GET", "/api/v1/health")
        time.sleep(0.1)
        before, menu = self.disk(), (self.home / "menu.sqlite3").read_bytes()
        for body, expected in self.profiles():
            with self.subTest(expected=expected):
                connection = self.connect()
                headers = [
                    ("Host", self.host),
                    ("Content-Type", "application/json"),
                    ("Content-Length", len(body)),
                ]
                connection.sendall(self.head("POST", "/api/v1/evaluations", headers))
                half = len(body) // 2
                connection.sendall(body[:half])
                time.sleep(1)
                self.assert_profile_left_no_trace(before, menu)
                connection.sendall(body[half:])
                self.assertEqual(self.read(connection)[0], expected)
                self.assert_profile_left_no_trace(before, menu)

    def test_core_going_away_is_a_502(self):
        self.start(real=True)
        self.end(self.core)
        answer = self.ask_json("POST", "/api/v1/evaluations", PROFILE)
        self.assertEqual(self.assert_error(answer, 502, "core_unavailable")["retry-after"], "1")
        self.assert_logs_are_clean()

    def test_core_refuses_a_folder_others_can_enter(self):
        folder = Path(tempfile.mkdtemp(prefix="sbo."))
        self.addCleanup(shutil.rmtree, folder)
        folder.chmod(0o755)
        env = os.environ | {
            "SMART_BUFFET_GATEWAY_SOCKET": str(folder / "core.sock"),
            "SMART_BUFFET_DB": str(folder / "menu.sqlite3"),
            "PYTHONPATH": str(ROOT / "backend_core"),
        }
        command = [sys.executable, "-m", "app", "serve"]
        ended = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
        self.assertNotEqual(ended.returncode, 0)
        self.assertIn("SMART_BUFFET_GATEWAY_SOCKET", ended.stderr)
        self.assertEqual(list(folder.iterdir()), [])


class Rules(GatewayCase):
    def test_who_may_ask(self):
        self.start()
        here, name = f"http://{self.host}", f"localhost:{self.port}"
        for host in ("evil.example", f"evil.example:{self.port}", "127.0.0.1", "127.0.0.1:1"):
            with self.subTest(host=host):
                self.assert_error(self.ask("GET", "/x", host=host), 403, "invalid_host")
        for headers in (
            [("Origin", "https://evil.example")],
            [("Origin", "null")],
            [("Origin", f"http://{name}")],
            [("Origin", f"https://{self.host}")],
            [("Origin", here + "|")],
            [("Sec-Fetch-Site", "cross-site")],
            [("Sec-Fetch-Site", "same-site")],
            [("Sec-Fetch-Site", "same-origin"), ("Origin", "https://evil.example")],
        ):
            for method in ("POST", "PUT", "PATCH", "DELETE", "MADEUP"):
                with self.subTest(headers, method=method):
                    answer = self.ask(method, "/x", headers=headers)
                    self.assert_error(answer, 403, "cross_site_request")
        self.assertEqual(self.core.heads, [])
        for options in (
            {},
            {"headers": [("Origin", here), ("Sec-Fetch-Site", "same-origin")]},
            {"headers": [("Origin", f"http://{name}")], "host": name},
        ):
            self.assertEqual(self.ask("POST", "/x", b"1", **options)[0], 200)
        # As in Core: a link on another site may open the page.
        self.assertEqual(self.ask("GET", "/", headers=[("Sec-Fetch-Site", "cross-site")])[0], 200)
        self.assert_logs_are_clean()

    def test_what_a_sender_makes_up_does_not_reach_core(self):
        self.start()
        for name in ("Forwarded", "X-Forwarded-For"):
            for host in (self.host, "evil.example"):  # as Core: this reason comes first
                answer = self.ask("GET", "/x", headers=[(name, MARKER)], host=host)
                self.assert_error(answer, 403, "not_local", "the API does not work behind a proxy")
        self.assertEqual(self.core.heads, [])
        names = [
            "X-Forwarded-Host",
            "X-Forwarded-Proto",
            "X-Real-IP",
            "Via",
            "Cookie",
            "Authorization",
            "User-Agent",
            "Referer",
            "X-Accel-Buffering",
            "X-Anything",
            "Proxy",
        ]
        self.ask("POST", "/x", b"{}", [(name, MARKER) for name in names])
        self.ask("GET", "/x", headers=[("Range", "bytes=0-1"), ("Accept", "text/html")])
        first, second = self.core.heads
        self.assertEqual(
            sorted(first[1:]), ["Connection: close", "Content-Length: 2", f"Host: {self.host}"]
        )
        self.assertEqual(first[0], "POST /x HTTP/1.1")
        self.assertIn("Range: bytes=0-1", second)
        self.assertIn("Accept: text/html", second)

    def test_size(self):
        self.start()
        self.assertEqual(self.ask("POST", "/x", b" " * MAX_BODY_BYTES)[0], 200)
        self.assertEqual(len(self.core.bodies[-1]), MAX_BODY_BYTES)
        code, message = HTTP_ERRORS[413]
        big = self.ask("POST", "/x", b" " * (MAX_BODY_BYTES + 1))
        self.assert_error(big, 413, code, message)
        piece = b" " * 1000
        fits = [piece] * (MAX_BODY_BYTES // 1000)
        self.assertEqual(self.ask("POST", "/x", pieces=fits)[0], 200)
        self.assertEqual(len(self.core.bodies[-1]), 1000 * len(fits))
        received = len(self.core.bodies)
        self.assert_error(self.ask("POST", "/x", pieces=[*fits, piece]), 413, code, message)
        self.assertFalse([b for b in self.core.bodies[received:] if len(b) > MAX_BODY_BYTES])
        self.assert_logs_are_clean()

    def test_requests_that_cannot_be_read(self):
        self.start()
        code, message = HTTP_ERRORS[400]
        long = "a" * 9000
        self.assert_error(self.ask("GET", "/" + long), 414, code, message)
        self.assert_error(self.ask("GET", "/x", headers=[("X-Long", long)]), 400, code, message)
        self.assert_error(self.ask("GET", "/x", headers=[("Host", self.host)]), 400, code, message)
        self.assert_error(self.ask("GET", "/x", host=""), 400, code, message)
        strange = [("Transfer-Encoding", "made-up")]
        self.assert_error(self.ask("GET", "/x", headers=strange), 501, code, message)
        connection = self.connect()
        connection.sendall(f"GET /x HTTP/3.0\r\nHost: {self.host}\r\n\r\n".encode())
        self.assert_error(self.read(connection), 505, code, message)
        self.assert_error(self.ask("GET", "/_gateway/error"), 404, *HTTP_ERRORS[404])
        self.assertEqual(self.core.heads, [])
        # An error of Core is passed on as it is.
        self.assertEqual(self.ask("GET", "/x/error")[::2], (500, b"me"))
        self.assert_logs_are_clean()

    def test_how_often(self):
        self.start()

        def statuses(path, count):
            connection = self.connect()
            head = self.head("GET", path, [("Host", self.host)])
            found = []
            for _ in range(count):
                connection.sendall(head)
                found.append(self.read(connection))
            return found

        for path, burst in (("/api/v1/x", API_BURST), ("/x", WEB_BURST)):
            with self.subTest(path):
                found = statuses(path, burst * 4)
                self.assertEqual({a[0] for a in found[:burst]}, {200})
                refused = [a for a in found if a[0] != 200]
                self.assertGreater(len(refused), 20)
                headers = self.assert_error(refused[0], 429, "too_many_requests")
                self.assertEqual(headers["retry-after"], "1")
                if burst == API_BURST:
                    self.assertEqual(self.ask("GET", "/x")[0], 200, "counted apart")
                time.sleep(1.2)
                self.assertEqual(self.ask("GET", path)[0], 200)
        self.assert_logs_are_clean()

    def test_how_many_at_once(self):
        self.start()
        held = []
        for _ in range(OPEN_REQUESTS):
            held.append(self.connect())
            held[-1].sendall(self.head("GET", "/hang", [("Host", self.host)]))
        wait_for(lambda: self.core.waiting == OPEN_REQUESTS, what="all of them reaching Core")
        answer = self.ask("GET", "/x")
        self.assertEqual(self.assert_error(answer, 429, "too_many_requests")["retry-after"], "1")
        self.core.let_go.set()
        self.assertEqual({self.read(one)[0] for one in held}, {200})
        self.assertEqual(self.ask("GET", "/x")[0], 200)

    def test_the_times_are_for_silence_not_for_the_whole_request(self):
        for name, seconds in (
            ("client_header_timeout", 10),
            ("client_body_timeout", 10),
            ("send_timeout", 30),
            ("proxy_read_timeout", 60),
        ):
            self.assertEqual(CONFIG.count(f" {name} {seconds}s;"), 1, name)
        self.start(
            replace={
                "client_body_timeout 10s": "client_body_timeout 1s",
                "proxy_read_timeout 60s": "proxy_read_timeout 1s",
            }
        )
        # 3 s each, with a step every half a second: both are longer than the time allowed.
        connection = self.connect()
        headers = [("Host", self.host), ("Content-Length", 6)]
        connection.sendall(self.head("POST", "/x", headers))
        for _ in range(6):
            time.sleep(0.5)
            connection.sendall(b"1")
        self.assertEqual(self.read(connection)[0], 200)
        self.assertEqual(self.core.bodies[-1], b"1" * 6)
        self.assertEqual(self.ask("GET", "/drip")[2], MARKER.encode() * 6)

        # Silence ends it, on either side.
        connection = self.connect()
        connection.sendall(self.head("POST", "/x", headers) + b"1")
        began = time.monotonic()
        with contextlib.suppress(ConnectionResetError):
            self.assertEqual(connection.recv(100), b"")
        self.assertLess(time.monotonic() - began, 5)
        answer = self.ask("GET", "/hang")
        self.assertEqual(self.assert_error(answer, 504, "core_timeout")["retry-after"], "1")
        self.assert_logs_are_clean()


class NothingOnDisk(GatewayCase):
    """Large and slow in both directions, looked at during and after."""

    def exercise(self, look):
        """Calls `look` while an upload, and then an answer, is stuck half way."""
        body = (MARKER + "\n").encode() * 80_000  # 1.8 MB
        uploads = (
            ([("Content-Length", len(body))], body),
            ([("Transfer-Encoding", "chunked")], self.chunked(body)),
        )
        for headers, sent in uploads:
            connection = self.connect()
            connection.sendall(self.head("POST", "/x", [("Host", self.host), *headers]))
            half = len(sent) // 2
            connection.sendall(sent[:half])
            time.sleep(0.7)
            look()
            connection.sendall(sent[half:])
            self.assertEqual(self.read(connection)[0], 200)
            self.assertEqual(self.core.bodies[-1], body)

        connection = self.connect(receive_buffer=4096)
        connection.sendall(self.head("GET", "/big", [("Host", self.host)]))
        time.sleep(1.5)  # nobody reads
        look()
        status, headers, answer = self.read(connection)
        self.assertEqual((status, len(answer)), (200, len(Answer.BIG)))
        self.assertFalse([name for name in headers if name.startswith("x-accel")])

        # Somebody who leaves half way.
        connection = self.connect(receive_buffer=4096)
        connection.sendall(self.head("GET", "/big", [("Host", self.host)]))
        connection.recv(1000)
        connection.close()
        self.assertEqual(self.ask("GET", "/elsewhere")[::2], (200, b"ok"))
        self.ask("GET", f"/{MARKER}?{MARKER}", headers=[("Referer", MARKER)], host=MARKER)
        self.ask("PRIVATE_DINER_GW", f"/{MARKER}")
        time.sleep(0.3)
        look()

    def chunked(self, body):
        pieces = (body[i : i + 700] for i in range(0, len(body), 700))
        return b"".join(b"%x\r\n%s\r\n" % (len(p), p) for p in pieces) + b"0\r\n\r\n"

    def test_neither_direction_is_written_down(self):
        self.start()
        time.sleep(0.1)
        before = self.disk()
        self.exercise(lambda: self.assert_no_trace(before))
        self.assertGreater(len(self.log("nginx.out").splitlines()), 4)
        self.assertNotIn("PRIVATE_DINER_GW", self.log("nginx.out"))
        self.assert_logs_are_clean()

    def test_a_careless_configuration_is_caught(self):
        """Without this, the test above could pass because it looks in the wrong place."""
        self.start(
            replace={
                "proxy_request_buffering off": "proxy_request_buffering on",
                "proxy_buffering off": "proxy_buffering on",
                "proxy_max_temp_file_size 0": "proxy_max_temp_file_size 64m",
            }
        )
        time.sleep(0.1)
        states = [self.disk()]
        self.exercise(lambda: states.append(self.disk()))
        for name, number in (("client_body", 1), ("client_body", 2), ("proxy", 3)):
            folder = str(self.run_folder / name)
            with self.subTest(name, look=number):
                self.assertNotEqual(states[number][folder], states[number - 1][folder])

    def test_a_careless_log_is_caught(self):
        self.start(replace={"error_log stderr emerg": "error_log stderr info"})
        self.ask("GET", f"/{MARKER}", host="evil.example")
        self.ask("POST", f"/{MARKER}", b" " * (MAX_BODY_BYTES + 1))
        with self.assertRaisesRegex(AssertionError, "nginx.err"):
            self.assert_no_trace(self.disk())


class StartCommand(unittest.TestCase):
    """The launcher itself. The first run installs and builds inside the repository."""

    def setUp(self):
        self.home = Path(os.path.realpath(tempfile.mkdtemp(prefix="sbohome")))
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.temporary = self.home / "tmp"
        self.temporary.mkdir()
        self.port = free_port()

    def launch(self, **extra):
        env = os.environ | {
            "SBO_NO_BROWSER": "1",
            "SBO_GATEWAY": "1",
            "SMART_BUFFET_PORT": str(self.port),
            "SMART_BUFFET_DB": str(self.home / "menu.sqlite3"),
            "TMPDIR": str(self.temporary),
        }
        with open(self.home / "log", "ab") as log:
            process = subprocess.Popen(
                [str(ROOT / "start.command")],
                env=env | extra,
                stdout=log,
                stderr=log,
                start_new_session=True,
            )
        self.addCleanup(self.end, process)
        return process

    def end(self, process):
        if process.poll() is None:
            process.terminate()
            process.wait(30)

    def log(self):
        return (self.home / "log").read_text("utf-8")

    def ready(self, process):
        def state():
            return process.poll() is not None or self.healthy()

        wait_for(state, 600, "the application starting")
        self.assertIsNone(process.poll(), self.log())

    def healthy(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        with contextlib.closing(connection):
            try:
                connection.request("GET", "/api/v1/health")
                return connection.getresponse().status == 200
            except OSError:
                return False

    def assert_all_gone(self, pids):
        wait_for(lambda: not set(pids) & set(processes()), what="every process ending")
        self.assertFalse(answers(self.port))
        self.assertEqual(list(self.temporary.glob("sbo.*")), [])

    def assert_refuses(self, *words, **extra):
        process = self.launch(**extra)
        self.assertNotIn(process.wait(600), (0, None))
        self.assertFalse(answers(self.port), "something still answers")
        self.assertEqual(list(self.temporary.glob("sbo.*")), [])
        for word in words:
            self.assertIn(word, self.log())

    def child(self, process, text):
        table = processes()
        return next(
            pid
            for pid in family(process.pid)[1:]
            if text in table[pid][1] and table[pid][0] == process.pid
        )

    def test_starts_both_and_stops_both(self):
        process = self.launch()
        self.ready(process)
        pids = family(process.pid)
        self.assertEqual(listening(pids), {f"127.0.0.1:{self.port}"})
        self.assertEqual(listening(family(self.child(process, "app serve"))), set())
        (folder,) = self.temporary.glob("sbo.*")
        self.assertEqual(folder.stat().st_mode & 0o777, 0o700)
        process.send_signal(signal.SIGTERM)
        self.assertEqual(process.wait(30), 143)
        self.assert_all_gone(pids)

    def test_ctrl_c_stops_both(self):
        process = self.launch()
        self.ready(process)
        pids = family(process.pid)
        os.killpg(process.pid, signal.SIGINT)  # a terminal sends it to all of them at once
        self.assertEqual(process.wait(30), 130)
        self.assert_all_gone(pids)

    def test_one_ending_ends_the_other(self):
        for text, how in (("app serve", signal.SIGKILL), ("nginx", signal.SIGTERM)):
            with self.subTest(text):
                process = self.launch()
                self.ready(process)
                pids = family(process.pid)
                os.kill(self.child(process, text), how)
                self.assertEqual(process.wait(30), 1)
                self.assert_all_gone(pids)

    def test_a_gateway_that_cannot_run_is_never_skipped(self):
        self.ready(first := self.launch())  # installs, so that what follows is about the gateway
        self.end(first)
        self.assert_refuses("SBO_GATEWAY", SBO_GATEWAY="yes")
        self.assert_refuses("SMART_BUFFET_PORT", SMART_BUFFET_PORT=f"0{self.port}")
        self.assert_refuses("SMART_BUFFET_SEED_DEMO", SMART_BUFFET_SEED_DEMO="maybe")

        bare = os.pathsep.join([str(Path(sys.executable).parent), "/usr/bin", "/bin"])
        self.assertIsNone(shutil.which("nginx", path=bare))
        self.assert_refuses("brew install nginx", PATH=bare)

        for name, script in {
            "refuses its configuration": "exit 1",
            "ends at once": 'case " $* " in *" -t "*) exit 0;; esac; exit 1',
        }.items():
            with self.subTest(name):
                folder = self.home / name.replace(" ", "-")
                folder.mkdir()
                fake = folder / "nginx"
                fake.write_text(f"#!/bin/bash\n{script}\n", "utf-8")
                fake.chmod(0o755)
                self.assert_refuses(PATH=f"{folder}{os.pathsep}{os.environ['PATH']}")

    def test_without_the_gateway_nothing_changes(self):
        process = self.launch(SBO_GATEWAY="0")
        self.ready(process)
        self.assertEqual(listening([process.pid]), {f"127.0.0.1:{self.port}"})
        table = processes()
        self.assertFalse([pid for pid in family(process.pid) if "nginx" in table[pid][1]])


if __name__ == "__main__":
    unittest.main()
