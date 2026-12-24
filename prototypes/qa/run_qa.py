#!/usr/bin/env python3
"""Chạy toàn bộ QA giao diện bằng một lệnh, trên Google Chrome có sẵn trong máy.

    python3 prototypes/qa/run_qa.py

Chỉ dùng thư viện chuẩn của Python, không cài gì thêm. Chrome chạy ẩn với hồ sơ tạm (xóa khi xong),
nên không đụng tới hồ sơ cá nhân. Điều khiển qua đường ống riêng giữa hai tiến trình
(--remote-debugging-pipe), không mở cổng mạng và không đổi cài đặt bảo mật nào của trình duyệt.

Kết quả nằm trong prototypes/qa/out/<thời điểm>/ và không được commit (xem .gitignore):
    report.json, report.md, screenshots/

Mã thoát: 0 đạt hết, 1 có FAIL, 2 không chạy được, 3 không có FAIL nhưng còn phần chưa xác minh.
"""
import argparse
import base64
import fcntl
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

QA = Path(__file__).resolve().parent
ROOT = QA.parent
BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    str(Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
CONCEPTS = [("a", "Men Ngọc", "concept-a-men-ngoc"), ("b", "Đường Hòa Vốn", "concept-b-duong-hoa-von"), ("c", "Cân Đồng Hồ", "concept-c-can-dong-ho")]
SCREENS = ["home", "restaurant", "menu", "profile", "optimize", "results", "whatif", "compare"]
# Những chỗ đã sửa bố cục mà máy không tự kết luận được, cần nhìn ảnh: (concept, màn hình, rộng, cao, mở mục lục)
EXTRA = [("a", "home", 1024, 768, False), ("a", "home", 1280, 800, False), ("a", "home", 768, 1024, True), ("a", "home", 640, 900, True), ("b", "compare", 768, 1024, False)]


class Blocked(Exception):
    """Môi trường không cho chạy, khác với lỗi của prototype."""


class Chrome:
    def __init__(self, binary, profile):
        self.lock, self.wake = threading.Lock(), threading.Condition()
        self.next_id, self.answers, self.events, self.closed = 0, {}, [], False
        self.stderr_path = Path(profile) / "stderr.txt"
        # Chrome đọc lệnh ở fd 3 và trả lời ở fd 4. Đưa hai đầu ống lên số >= 10 trước để không trùng 3 và 4
        to_r, self.out = os.pipe()
        self.inp, from_w = os.pipe()
        child_r, child_w = fcntl.fcntl(to_r, fcntl.F_DUPFD, 10), fcntl.fcntl(from_w, fcntl.F_DUPFD, 10)
        os.close(to_r)
        os.close(from_w)
        args = [
            binary, "--headless=new", "--remote-debugging-pipe", "--user-data-dir=" + str(profile), "--no-first-run", "--no-default-browser-check",
            "--disable-sync", "--disable-background-networking", "--disable-component-update", "--mute-audio", "--window-size=1440,1000", "about:blank",
        ]
        launch = 'r=$1; w=$2; shift 2; eval "exec \\"\\$@\\" 3<&$r 4>&$w"'
        with open(self.stderr_path, "wb") as err:
            self.proc = subprocess.Popen(["/bin/bash", "-c", launch, "chrome", str(child_r), str(child_w)] + args, pass_fds=(child_r, child_w),
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err, start_new_session=True)
        os.close(child_r)
        os.close(child_w)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        buf = []  # ảnh chụp dài vài MB: ghép một lần khi đủ, không nối chuỗi ở mỗi lần đọc
        try:
            while True:
                chunk = os.read(self.inp, 1 << 16)
                if not chunk:
                    break
                first, *rest = chunk.split(b"\0")
                buf.append(first)
                for part in rest:
                    self._take(json.loads(b"".join(buf)))
                    buf = [part]
        except (OSError, ValueError, Blocked):
            pass
        finally:  # luồng đọc dừng vì bất cứ lý do gì thì nơi đang chờ phải được báo ngay
            with self.wake:
                self.closed = True
                self.wake.notify_all()

    def _take(self, msg):
        if msg.get("method") == "Target.attachedToTarget":  # iframe nằm ở tiến trình riêng: nghe lỗi ở đó nữa
            child = msg["params"]["sessionId"]
            for method in ("Runtime.enable", "Log.enable"):
                self.send(method, {}, child)
        with self.wake:
            if "id" in msg:
                self.answers[msg["id"]] = msg
            else:
                self.events.append(msg)
            self.wake.notify_all()

    def send(self, method, params=None, session=None):
        with self.lock:
            self.next_id += 1
            msg = {"id": self.next_id, "method": method, "params": params or {}}
            if session:
                msg["sessionId"] = session
            data = json.dumps(msg).encode() + b"\0"
            try:
                while data:
                    data = data[os.write(self.out, data):]
            except OSError as error:
                raise Blocked("Mất kết nối với Chrome: %s" % error)
            return msg["id"]

    def call(self, method, params=None, session=None, timeout=120):
        key, end = self.send(method, params, session), time.monotonic() + timeout
        with self.wake:
            while key not in self.answers:
                if self.closed:
                    raise Blocked("Chrome đã thoát. " + self.stderr_tail())
                left = end - time.monotonic()
                if left <= 0:
                    raise TimeoutError("%s không trả lời sau %d giây" % (method, timeout))
                self.wake.wait(left)
            answer = self.answers.pop(key)
        if "error" in answer:
            raise RuntimeError("%s: %s" % (method, answer["error"].get("message")))
        return answer.get("result", {})

    def stderr_tail(self):
        try:
            return clean(self.stderr_path.read_text(errors="replace")[-400:].strip())
        except OSError:
            return ""

    def close(self):
        try:
            if not self.closed:
                self.call("Browser.close", timeout=5)
            self.proc.wait(5)
        except Exception:  # noqa: BLE001 - đang dọn dẹp, chỉ cần chắc chắn tiến trình do mình mở đã dừng
            pass
        if self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.proc.wait()


def clean(text):
    """Bỏ đường dẫn máy cá nhân khỏi mọi thứ ghi vào báo cáo."""
    return str(text).replace(ROOT.as_uri() + "/", "").replace(str(ROOT) + "/", "").replace(Path.home().as_uri(), "~").replace(str(Path.home()), "~")


class Page:
    def __init__(self, chrome):
        self.chrome = chrome
        target = chrome.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.session = chrome.call("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        for method in ("Page.enable", "Runtime.enable", "Log.enable", "DOM.enable", "CSS.enable"):
            self.call(method)
        self.call("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": False, "flatten": True})

    def call(self, method, params=None, timeout=120):
        return self.chrome.call(method, params, self.session, timeout)

    def js(self, code, timeout=120):
        result = self.call("Runtime.evaluate", {"expression": code, "returnByValue": True, "awaitPromise": True}, timeout)
        if "exceptionDetails" in result:
            detail = result["exceptionDetails"]
            raise RuntimeError(clean(detail.get("exception", {}).get("description") or detail.get("text")))
        return result["result"].get("value")

    def size(self, width, height, dpr):
        self.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height, "deviceScaleFactor": dpr, "mobile": False})

    def open(self, path, query, ready, seconds=20):
        # Qua about:blank trước: chỉ đổi phần sau dấu # thì trang không tải lại
        self.call("Page.navigate", {"url": "about:blank"})
        answer = self.call("Page.navigate", {"url": (ROOT / path).as_uri() + query})
        if answer.get("errorText"):
            raise Blocked("Không mở được %s: %s" % (path, answer["errorText"]))
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            try:
                if self.js("location.protocol === 'file:' && document.readyState === 'complete' && !!(%s)" % ready):
                    return
            except RuntimeError:
                pass  # trang đang đổi, ngữ cảnh cũ vừa bị hủy
            time.sleep(0.1)
        raise TimeoutError("%s không sẵn sàng sau %d giây" % (path, seconds))

    def shoot(self, file):
        data = self.call("Page.captureScreenshot", {"format": "jpeg", "quality": 85})["data"]
        file.write_bytes(base64.b64decode(data))


def run_selftest(page, dpr, minutes):
    page.size(1440, 1000, dpr)
    page.open("qa/selftest.html", "", "window.SBO_QA")
    page.js("document.getElementById('run').click()")
    end, last = time.monotonic() + minutes * 60, ""
    while time.monotonic() < end:
        done, line = page.js("[SBO_QA.done(), document.getElementById('sum').textContent]")
        if line != last:
            print("\r" + line.split(". ")[-1][:110].ljust(112), end="", flush=True)
            last = line
        if done:
            break
        time.sleep(2)
    print()
    return json.loads(clean(page.js("JSON.stringify(SBO_QA.report())"))), page.js("SBO_QA.text()")


def placeholders(page, rows):
    """Chrome không cho JavaScript đọc màu placeholder, nhưng DevTools đọc được trong shadow root của ô nhập.

    Ghi thẳng vào rows để phần đã đo không mất nếu bước sau lỗi. Mỗi theme mở lại trang nên màu không bị cũ."""
    for _, name, folder in CONCEPTS:
        for screen in ("restaurant", "menu"):
            for theme in ("light", "dark"):
                page.size(1440, 900, 1)
                page.open(folder + "/index.html", "?profile=p1&theme=%s#/%s" % (theme, screen), "window.SBO && SBO.screen() === '%s' && document.querySelector('main h1')" % screen)
                page.js("document.getAnimations().forEach(a => { try { a.finish(); } catch (e) { /* animation vô hạn */ } })")  # đo trạng thái cuối, không đo lúc trang đang hiện dần
                todo, inputs = [page.call("DOM.getDocument", {"depth": -1, "pierce": True})["root"]], []
                while todo:
                    node = todo.pop()
                    todo.extend(node.get("children", []))
                    if node.get("nodeName") in ("INPUT", "TEXTAREA"):
                        inputs.append(node)
                for node in inputs:
                    inner = [c for r in node.get("shadowRoots", []) for c in r.get("children", [])]
                    while inner:
                        part = inner.pop()
                        inner.extend(part.get("children", []))
                        attrs = part.get("attributes", [])
                        if "placeholder" not in (attrs[1::2]):
                            continue
                        style = {p["name"]: p["value"] for p in page.call("CSS.getComputedStyleForNode", {"nodeId": part["nodeId"]})["computedStyle"]}
                        if style.get("opacity") == "1" and style.get("color", "").startswith("rgb"):
                            page.call("DOM.setAttributeValue", {"nodeId": node["nodeId"], "name": "data-ph-color", "value": style["color"]})
                found = json.loads(page.js("""JSON.stringify([...document.querySelectorAll('input[placeholder], textarea[placeholder]')].filter(e => e.placeholder && !e.value && e.checkVisibility()).map(e => {
                    const m = SBO.contrast(e); return { field: e.id || e.name, color: e.getAttribute('data-ph-color'), state: m.state, ratio: m.worst ? +m.worst.toFixed(2) : null, why: m.why || '' }; }))"""))
                for item in found:
                    item.update(concept=name, screen=screen, theme=theme)
                    rows.append(item)


def placeholders_missing(rows):
    """Những ô chắc chắn có placeholder khi mở trang; concept C không có placeholder nào ở trạng thái mặc định."""
    done = {(r["concept"], r["screen"], r["theme"]) for r in rows if r["state"] in ("pass", "fail")}
    return [w for w in (("Men Ngọc", "menu"), ("Đường Hòa Vốn", "restaurant"), ("Đường Hòa Vốn", "menu")) for t in ("light", "dark") if w + (t,) not in done]


def screenshots(page, folder, shots):
    folder.mkdir()

    def take(name, path, query, ready, width, height, theme, screen, toc=False):
        row = {"file": "screenshots/%s.jpg" % name, "width": width, "theme": theme, "screen": screen, "ok": False, "why": ""}
        try:
            page.size(width, height, 2 if width < 1000 else 1)
            page.open(path, query, ready)
            time.sleep(1.2 if screen == "optimize" else 1.6)  # chỉ để ảnh rõ, không quyết định kết quả kiểm thử nào
            if toc:
                page.js("document.getElementById('toc-btn').click()")
                time.sleep(0.6)
            page.shoot(folder / (name + ".jpg"))
            row["ok"] = True
        except (TimeoutError, RuntimeError) as error:
            row["why"] = clean(error)
        shots.append(row)
        print("\rẢnh chụp: %d" % len(shots), end="", flush=True)

    def concept(key, folder_name, screen, width, height, theme, toc=False):
        name = "-".join([key, screen, str(width), theme] + (["muc-luc"] if toc else []))
        take(name, folder_name + "/index.html", "?profile=p1&theme=%s#/%s" % (theme, screen), "window.SBO && SBO.screen() === '%s' && document.querySelector('main h1')" % screen, width, height, theme, screen, toc)

    for width, height in ((375, 812), (1440, 900)):
        for theme in ("light", "dark"):
            for key, _, folder_name in CONCEPTS:
                for screen in SCREENS:
                    concept(key, folder_name, screen, width, height, theme)
            take("portal-%d-%s" % (width, theme), "index.html", "?theme=" + theme, "document.querySelector('iframe')", width, height, theme, "portal")
    where = {key: folder_name for key, _, folder_name in CONCEPTS}
    for key, screen, width, height, toc in EXTRA:
        concept(key, where[key], screen, width, height, "light", toc)
    print()


def console(events):
    """Gom lỗi console và exception. Selftest cố ý tái hiện lỗi ResizeObserver cũ trên chính trang selftest, và có phép thử riêng
    khẳng định biểu đồ thật không sinh lỗi đó. Lỗi cùng loại ở bất kỳ trang nào khác vẫn bị ghi nhận."""
    rows, planted = {}, 0
    for event in events:
        method, p = event.get("method"), event.get("params", {})
        if method == "Runtime.exceptionThrown":
            d = p["exceptionDetails"]
            text, url, kind = d.get("exception", {}).get("description") or d.get("text", ""), d.get("url", ""), "exception"
        elif method == "Runtime.consoleAPICalled" and p.get("type") in ("error", "assert"):
            frames = p.get("stackTrace", {}).get("callFrames", [])
            text, url, kind = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", [])), frames[0].get("url", "") if frames else "", "console." + p["type"]
        elif method == "Log.entryAdded" and p["entry"].get("level") == "error":
            text, url, kind = p["entry"].get("text", ""), p["entry"].get("url", ""), "log"
        else:
            continue
        page = clean(url).split("?")[0].split("#")[0]
        if "ResizeObserver loop" in text and page == "qa/selftest.html":
            planted += 1
            continue
        key = (kind, clean(text)[:400], page)
        rows[key] = rows.get(key, 0) + 1
    return [{"kind": k[0], "text": k[1], "page": k[2], "times": n} for k, n in rows.items()], planted


def verdict(result):
    test = result["selftest"]
    totals = test["totals"]
    bad_shots = [s for s in result["screenshots"] if not s["ok"]]
    fails = totals["failKinds"] + len(result["console"]) + sum(1 for p in result["placeholders"] if p["state"] == "fail")
    # Selftest không đọc được màu placeholder nên luôn ghi NOT VERIFIED cho các ô đó. Chỉ trừ đi đúng những mục này,
    # và chỉ khi DevTools đã đo thật đủ mọi ô ở cả hai theme. Selftest vẫn giữ nguyên con số của nó trong báo cáo
    missing = placeholders_missing(result["placeholders"])
    covered = 0 if missing else sum(1 for p in test["parts"] for u in p["notVerified"] if "(màu chữ placeholder" in u["what"]) + sum(1 for x in test["calculations"] if x.startswith("NOT VERIFIED") and "placeholder" in x)
    unsure = totals["notVerifiedKinds"] - covered + len(missing) + len(bad_shots) + sum(1 for p in result["placeholders"] if p["state"] == "unknown") + len(result["skipped"])
    if not test["complete"] or any(p["runsDone"] != p["runsExpected"] for p in test["parts"]) or len(test["parts"]) != 4:
        unsure += 1
    return "FAIL" if fails else "NOT VERIFIED" if unsure else "PASS"


def markdown(r):
    t, c, runs = r["selftest"], r["selftest"]["totals"]["calculations"], r["selftest"]["totals"]["runs"]
    out = ["# Báo cáo QA tự động", "", "- Kết luận: **%s**" % r["verdict"], "- Thời điểm: %s, chạy %d giây" % (r["time"], r["seconds"]), "- Trình duyệt: %s, tỉ lệ điểm ảnh %s" % (r["browser"], t["devicePixelRatio"]), "",
           "| Nhóm | PASS | FAIL | NOT VERIFIED |", "| :--- | ---: | ---: | ---: |", "| Phép tính và bộ đo | %(pass)d | %(fail)d | %(notVerified)d |" % c, "| Lượt màn hình | %(pass)d | %(fail)d | %(notVerified)d |" % runs]
    ph = [p["state"] for p in r["placeholders"]]
    out += ["| Placeholder, đo bằng DevTools | %d | %d | %d |" % (ph.count("pass"), ph.count("fail"), ph.count("unknown")), "",
            "| Phần | Kết quả | Lượt | Contrast đạt | Trượt | Chưa đo được |", "| :--- | :--- | ---: | ---: | ---: | ---: |"]
    for p in t["parts"]:
        out.append("| %s | %s | %d/%d | %d | %d | %d |" % (p["name"], p["state"], p["runsDone"], p["runsExpected"], p["contrast"]["pass"], p["contrast"]["fail"], p["contrast"]["unknown"]))
    if not t["complete"]:
        out += ["", "**Selftest chưa chạy xong trong thời gian cho phép.** Số liệu trên là phần đã chạy."]

    def places(where):
        return "; ".join(sorted({"%s %s %s" % (w["screen"], w["width"], w["state"]) for w in where})[:6])

    def section(title, lines):
        out.extend(["", "## " + title, ""] + (lines or ["Không có."]))

    section("FAIL", ["- " + x for x in t["calculations"] if x.startswith("FAIL")] + ["- %s, mức %s: %s, %d lần (%s)" % (p["name"], f["severity"], f["what"], len(f["where"]), places(f["where"])) for p in t["parts"] for f in p["found"]] +
            ["- Placeholder %(concept)s, %(screen)s, %(theme)s, ô %(field)s: %(ratio)s" % p for p in r["placeholders"] if p["state"] == "fail"])
    section("Lỗi console và exception", ["- %(kind)s ở %(page)s, %(times)d lần: %(text)s" % x for x in r["console"]])
    section("NOT VERIFIED", ["- " + x for x in t["calculations"] if x.startswith("NOT VERIFIED")] + ["- %s: %s, %d lần (%s)" % (p["name"], f["what"], len(f["where"]), places(f["where"])) for p in t["parts"] for f in p["notVerified"]] +
            ["- Placeholder %(concept)s, %(screen)s, %(theme)s, ô %(field)s: %(why)s" % p for p in r["placeholders"] if p["state"] == "unknown"] + ["- Không chụp được %(file)s: %(why)s" % s for s in r["screenshots"] if not s["ok"]] + ["- Placeholder %s, %s chưa có số đo DevTools ở đủ hai theme" % w for w in sorted(set(placeholders_missing(r["placeholders"])))] + ["- " + s for s in r["skipped"]])
    if not placeholders_missing(r["placeholders"]):
        out.append("Các mục placeholder của selftest ở trên đã được đo thật bằng DevTools, xem bảng đầu báo cáo, nên không làm kết luận thành NOT VERIFIED.")
    section("Lượt phải làm lại", ["- %s: %s %s %s, %s" % (p["name"], x["screen"], x["width"], x["state"], x["why"]) for p in t["parts"] for x in p["retries"]])
    section("Ghi chú, không tính là lỗi", ["- %s: %s, %d lần" % (p["name"], f["what"], len(f["where"])) for p in t["parts"] for f in p["notes"]])
    section("Ảnh cần nhìn bằng mắt", ["- `%s`" % s["file"] for s in r["screenshots"] if s["ok"]])
    out += ["", "Lỗi ResizeObserver được cài sẵn trong selftest để thử bộ đo: thấy %d lần, không tính là lỗi." % r["planted"], "Ảnh chỉ là bằng chứng để người xem đánh giá. Chụp được ảnh không có nghĩa là giao diện đạt.", ""]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="QA tự động cho ba prototype và trang so sánh")
    parser.add_argument("--dpr", type=float, default=1.8, help="tỉ lệ điểm ảnh khi chạy selftest; mặc định 1.8 là tỉ lệ từng làm lộ sai số làm tròn")
    parser.add_argument("--minutes", type=float, default=25, help="thời gian tối đa cho selftest")
    parser.add_argument("--no-screenshots", action="store_true", help="bỏ phần chụp ảnh")
    options = parser.parse_args()
    binary = next((b for b in BROWSERS if os.path.exists(b)), None)
    if not binary:
        print("BLOCKED: không tìm thấy Google Chrome trong thư mục Applications.")
        return 2

    began, profile = time.monotonic(), tempfile.mkdtemp(prefix="sbo-qa-")
    result = {"time": datetime.now().strftime("%Y-%m-%d %H:%M"), "placeholders": [], "screenshots": [], "skipped": [], "console": [], "planted": 0}
    chrome = None

    def save():
        result["seconds"] = round(time.monotonic() - began)
        result["verdict"] = verdict(result)
        (out / "report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        (out / "report.md").write_text(markdown(result), encoding="utf-8")

    def later_step(name, work):
        """Selftest đã xong và đã lưu: bước sau hỏng thì ghi là chưa xác minh, không bỏ cả báo cáo."""
        try:
            work()
        except Exception as error:  # noqa: BLE001
            result["skipped"].append("%s bị dừng: %s: %s" % (name, type(error).__name__, clean(error)))

    try:
        chrome = Chrome(binary, profile)
        result["browser"] = chrome.call("Browser.getVersion", timeout=60)["product"]
        print("Đang chạy trên %s. Khoảng vài phút, bạn có thể làm việc khác." % result["browser"])
        page = Page(chrome)
        result["selftest"], text = run_selftest(page, options.dpr, options.minutes)
        out = QA / "out" / datetime.now().strftime("%Y%m%d-%H%M%S")
        out.mkdir(parents=True)
        (out / "selftest.txt").write_text(clean(text), encoding="utf-8")

        def collect():
            with chrome.wake:
                events = list(chrome.events)
            result["console"], result["planted"] = console(events)

        later_step("Đọc lỗi console", collect)
        save()
        later_step("Đo placeholder bằng DevTools", lambda: placeholders(page, result["placeholders"]))
        if options.no_screenshots:
            result["skipped"].append("Không chụp ảnh theo yêu cầu")
        else:
            later_step("Chụp ảnh", lambda: screenshots(page, out / "screenshots", result["screenshots"]))
        later_step("Đọc lỗi console", collect)
        save()
    except Exception as error:  # noqa: BLE001 - lỗi của môi trường hoặc của chính script, không được nhầm với FAIL của prototype
        print("\nBLOCKED: %s: %s" % (type(error).__name__, clean(error)))
        print("Nếu máy có chính sách chặn điều khiển Chrome từ bên ngoài, hãy mở prototypes/qa/selftest.html và dùng nút Tải báo cáo JSON.")
        return 2
    except KeyboardInterrupt:
        print("\nĐã dừng theo yêu cầu, chưa có báo cáo.")
        return 2
    finally:
        if chrome:
            chrome.close()
        shutil.rmtree(profile, ignore_errors=True)
        if os.path.exists(profile):
            print("Chưa xóa hết hồ sơ Chrome tạm ở %s, bạn có thể xóa thư mục này." % profile)

    print("\nKết luận: %s\nBáo cáo: %s" % (result["verdict"], (out / "report.md").relative_to(ROOT.parent)))
    return {"PASS": 0, "FAIL": 1}.get(result["verdict"], 3)


if __name__ == "__main__":
    sys.exit(main())
