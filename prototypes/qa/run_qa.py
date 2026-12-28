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
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path

QA = Path(__file__).resolve().parent
ROOT = QA.parent
BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    str(Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
CONCEPTS = [("a", "Men Ngọc", "concept-a-men-ngoc"), ("b", "Đường Hòa Vốn", "concept-b-duong-hoa-von"), ("c", "Cân Đồng Hồ", "concept-c-can-dong-ho"), ("d", "Concept D", "concept-d-culinary")]
SCREENS = ["home", "restaurant", "menu", "profile", "optimize", "results", "whatif", "compare"]
ONLY = {"d": ["results"]}  # concept chỉ có một phần màn hình
D_RUNS = 120  # Concept D: 4 cỡ × 2 nền × (9 trạng thái + 2 hộp thoại mở + 2 hộp thoại đóng + 1 thanh kéo + 1 lượt ghi câu trả lời)
STYLE_CHECKS = 31  # A, B, C: 2 trường hợp × (1 kiểm dữ liệu thử + 2 lần đổi × 2 phép thử); D: 1
# Những chỗ đã sửa bố cục mà máy không tự kết luận được, cần nhìn ảnh: (concept, màn hình, rộng, cao, mở mục lục)
EXTRA = [("c", "compare", 390, 844, False), ("c", "compare", 768, 1024, False), ("a", "home", 1024, 768, False), ("a", "home", 1280, 800, False), ("a", "home", 768, 1024, True), ("a", "home", 640, 900, True), ("b", "compare", 768, 1024, False)]


def screens_of(key, wanted=None):
    return [s for s in wanted or SCREENS if s in ONLY.get(key, SCREENS)]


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

    Đo đúng các màn hình, bề rộng, theme và trạng thái dữ liệu mà selftest đi qua, để số đo thật sự thay được cho lượt selftest không đo được.
    Ghi thẳng vào rows để phần đã đo không mất nếu bước sau lỗi. Mỗi trạng thái mở lại trang nên màu không bị cũ."""
    states = [(w, t, t, "&profile=p1", False) for w in (375, 390, 768, 1024, 1440) for t in ("light", "dark")]
    states += [(w, "dark", "dark, chưa đủ dữ liệu", "&profile=p2&restaurant=chua-hoi", False) for w in (390, 1440)]
    states += [(w, "light", "light, ăn cân bằng", "&profile=p1&mode=balanced", False) for w in (375, 1440)]
    states += [(1440, "light", "light, sau khi đổi cỡ", "&profile=p1", True)]
    for name, folder, screen in (("Men Ngọc", "concept-a-men-ngoc", "menu"), ("Đường Hòa Vốn", "concept-b-duong-hoa-von", "restaurant"), ("Đường Hòa Vốn", "concept-b-duong-hoa-von", "menu")):
        for width, theme, state, query, resize in states:
                page.size(width, 900, 1)
                page.open(folder + "/index.html", "?theme=%s%s#/%s" % (theme, query, screen), "window.SBO && SBO.screen() === '%s' && document.querySelector('main h1')" % screen)
                if resize:
                    for step in (700, 375, 900, 1440):
                        page.size(step, 900, 1)
                        page.js("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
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
                    item.update(concept=name, screen=screen, width=width, at=state)
                    rows.append(item)


def fonts(page, rows, checked):
    """Tìm chữ bị vá: một đoạn chữ mà Chrome phải lấy ký tự từ hai font. Tiếng Việt lộ lỗi này ngay ở ư, ơ, ế, ạ.

    Chỉ xét đoạn gồm chữ, số và dấu câu thường, vì ký hiệu đặc biệt mượn font khác là bình thường. Đoạn chữ nằm xen giữa các thẻ
    được bọc bằng thẻ lạ x-f để đo riêng; trang này mở lại từ đầu ở lần đo sau nên việc bọc không ảnh hưởng phép đo khác."""
    for key, name, folder in CONCEPTS:  # mo=1: Concept D mở sẵn các phần giải thích, concept khác bỏ qua tham số này
        for screen, query in [(s, "?profile=p1&mo=1") for s in screens_of(key)] + [(s, "?profile=p2&restaurant=chua-hoi&mo=1") for s in screens_of(key, ["menu", "results", "compare"])]:
            page.size(1440, 900, 1)
            page.open(folder + "/index.html", query + "&theme=light#/%s" % screen, "window.SBO && SBO.screen() === '%s' && document.querySelector('main h1')" % screen)
            page.js("document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true)))))")
            page.js("""(() => { for (const p of document.body.querySelectorAll('*')) if (p.childElementCount && !p.closest('svg, select, script, style'))
                for (const t of [...p.childNodes]) if (t.nodeType === 3 && t.data.trim()) { const x = document.createElement('x-f'); t.replaceWith(x); x.append(t); } })()""")
            page.js("""(() => { for (const e of document.body.querySelectorAll('*')) if (!e.childElementCount && e.checkVisibility() && !e.closest('script, style, option, template')
                && /^[\\p{L}\\p{N}\\s.,:;%()\\/“”?!+-]+$/u.test(e.textContent.trim())) e.setAttribute('data-font-check', ''); })()""")
            root = page.call("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
            for node in page.call("DOM.querySelectorAll", {"nodeId": root, "selector": "[data-font-check]"})["nodeIds"]:
                used = sorted({f["familyName"] for f in page.call("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]})
                checked[name] = checked.get(name, 0) + 1
                if len(used) > 1:
                    text = page.call("DOM.getOuterHTML", {"nodeId": node})["outerHTML"]
                    rows.append({"concept": name, "screen": screen, "text": re.sub(r"<[^>]+>", "", text).strip()[:60], "fonts": used})
    for _, name, _ in CONCEPTS:
        if not checked.get(name):
            raise RuntimeError("Không đọc được font của " + name)


def styles(page, rows):
    """Đổi phong cách ăn ngay trên màn Kết quả (D-46), gồm ca một phong cách kết luận được còn phong cách kia chưa đủ dữ liệu.

    Trang phải hiện đúng kết luận của phong cách vừa chọn, chỗ chọn vẫn còn và giữ focus. Concept D có phép thử riêng ở concept-d.js."""
    for key, name, folder in CONCEPTS:
        page.size(1440, 900, 1)
        page.open(folder + "/index.html", "?profile=p1&tier=premium&mode=%s&theme=light#/results" % ("personalized" if key == "d" else "max_value"), "window.SBO && SBO.screen() === 'results' && document.querySelector('main h1')")
        if key == "d":  # không có chỗ đánh dấu món thích nên phải về phong cách mặc định
            rows.append({"ok": bool(page.js("SBO.store.get().mode === SBO.data.settings.defaultMode")), "what": name + ": Theo sở thích mà chưa có món thích thì về phong cách mặc định"})
            continue
        for case, allergies, capacity in (("đủ dữ liệu", "[]", 450), ("một phong cách chưa đủ dữ liệu", "['nhuyen_the']", 480)):
            for ok, what in page.js("""(async () => {
                const wait = () => new Promise(r => setTimeout(r, 400)), out = [], S = SBO.store;
                const pick = id => document.querySelector(`main [name="rmode"][value="${id}"], main [name="mode-store"][value="${id}"], main [data-act="mode"][data-id="${id}"]`);
                S.set({ mode: 'max_value', allergies: %s, capacity: %d }); SBO.go('home'); await wait(); SBO.go('results'); await wait();
                out.push([S.result().known && S.result().modes.balanced.known === !S.get().allergies.length, 'dữ liệu thử đúng như dự kiến']);
                for (const id of ['balanced', 'max_value']) {
                    const el = pick(id); if (!el) { out.push([false, 'không có chỗ chọn ' + id]); break; }
                    el.focus(); el.click(); await wait();
                    const now = pick(id), label = S.result().verdict.label, h1 = document.querySelector('main h1').textContent;
                    out.push([S.get().mode === id && h1.includes(label), id + ': tiêu đề “' + h1 + '” phải có “' + label + '”']);
                    out.push([!!now && (now.checked || now.getAttribute('aria-pressed') === 'true') && document.activeElement === now, id + ': chỗ chọn còn đó, đúng mục và giữ focus']);
                }
                return out; })()""" % (allergies, capacity)):
                rows.append({"ok": bool(ok), "what": "%s, %s, %s" % (name, case, what)})


def concept_d(page, folder, out):
    """Concept D ở đủ các mức kết luận, hai hộp thoại và thanh kéo, trên trang mở trực tiếp. Phép đo là SBO.audit(), cùng bộ với selftest.

    Ghi thẳng vào out để phần đã đo không mất nếu bước sau lỗi; thiếu lượt thì verdict() không cho PASS."""
    folder.mkdir(parents=True, exist_ok=True)
    out.update(checks=[], problems=[], unknown=[], text={"pass": 0, "fail": 0, "unknown": 0}, runs=0, images=[])
    code = (QA / "concept-d.js").read_text(encoding="utf-8")

    def keep(answer, where):
        report = answer["audit"]
        out["runs"] += 1
        out["checks"] += [{"ok": ok, "what": what, "where": where} for ok, what in answer["checks"]]
        out["problems"] += [{"what": p, "where": where} for p in report["problems"] + ["Lỗi JS: " + e["text"] for e in report["errors"]]]
        out["unknown"] += [{"what": u, "where": where} for u in report["unknown"]]
        for k in out["text"]:
            out["text"][k] += report["text"][k]

    def shot(name):
        page.shoot(folder / (name + ".jpg"))
        out["images"].append(name)

    def key(name, number):
        for kind in ("keyDown", "keyUp"):
            page.call("Input.dispatchKeyEvent", {"type": kind, "key": name, "code": name, "windowsVirtualKeyCode": number})

    for width, height in ((375, 812), (600, 900), (768, 1024), (1440, 900)):  # 600: cán cân hẹp nhưng dài nhất, nơi thanh dễ cắt qua nhãn
        for theme in ("light", "dark"):
            where = "%d %s" % (width, theme)
            page.size(width, height, 2 if width < 1000 else 1)
            page.open("concept-d-culinary/index.html", "?mo=1&profile=p1&theme=%s#/results" % theme, "window.SBO && document.querySelector('main h1')")
            page.js(code + "; true")
            for number, name in enumerate(page.js("SBO_D.names"), 1):
                keep(page.js("SBO_D.state(%s)" % json.dumps(name)), where)
                page.js("window.scrollTo({top: 0, behavior: 'instant'})")
                time.sleep(0.2)  # chỉ để ảnh rõ
                shot("d-trang-thai-%d-%d-%s" % (number, width, theme))
            # Cả trang với mọi phần giải thích đang mở và bữa cân bằng: ảnh để người xem đánh giá, không cộng vào số lượt đo
            page.js("SBO_D.wide()")
            for number in range(1, 13):
                time.sleep(0.35)  # ảnh món nạp khi cuộn tới
                shot("d-mo-het-%d-%s-p%d" % (width, theme, number))
                before, after = page.js("(() => { const y = scrollY; window.scrollTo({ top: y + innerHeight * 0.85, behavior: 'instant' }); return [y, scrollY]; })()")
                if after <= before + 1:
                    break
            for act in ("setup", "dish"):
                keep(page.js("SBO_D.dialog('%s')" % act), where)
                shot("d-hop-thoai-%s-%d-%s" % (act, width, theme))
                key("Escape", 27)
                time.sleep(0.2)
                keep(page.js("SBO_D.closed('%s')" % act), where)
            start = page.js("SBO_D.ready()")
            for _ in range(20):
                key("ArrowLeft", 37)
            keep(page.js("SBO_D.slid(%d, %d)" % (start, start - 100)), where)
            keep(page.js("SBO_D.answers()"), where)  # đổi dữ liệu dị ứng của trang nên phải chạy cuối
            page.js("SBO_D.recorded()")
            time.sleep(0.4)
            shot("d-cau-tra-loi-da-ghi-%d-%s" % (width, theme))


def reconcile(result):
    """Đối chiếu từng chỗ selftest không đọc được placeholder với số đo DevTools của đúng ô, màn hình, bề rộng và trạng thái đó.

    Chỉ khớp hoàn toàn mới được coi là đã có phép đo độc lập. Dòng ghi chung của selftest (trình duyệt không cho đọc màu placeholder)
    được coi là đã trả lời khi mọi chỗ đều khớp, nhưng không phải một chỗ đo nên không cộng vào số chỗ. Trả về (số chỗ đã đo bù, các mục còn lại chưa xác minh, số lượt chuyển từ
    chưa xác minh sang đã đo bù). Số liệu gốc của selftest không bị sửa."""
    measured = {(p["concept"], p["field"], p["screen"], p["width"], p["at"]) for p in result["placeholders"] if p["state"] == "pass"}
    solved, open_items, runs = 0, [], 0
    for part in result["selftest"]["parts"]:
        blocked = set()  # lượt còn ít nhất một thứ chưa đo được
        for item in part["notVerified"]:
            field = item["what"].split("#", 1)[1].split(" ")[0].split(".")[0] if "(màu chữ placeholder" in item["what"] and "#" in item["what"] else None
            left = [w for w in item["where"] if field is None or (part["name"], field, w["screen"], w["width"], w["state"]) not in measured]
            solved += len(item["where"]) - len(left)
            blocked.update((w["screen"], w["width"], w["state"]) for w in left)
            if left:
                open_items.append({"part": part["name"], "what": item["what"], "where": left})
        runs += sum(1 for r in part["runs"] if r["result"] == "NOT VERIFIED" and not r.get("cut") and (r["screen"], r["width"], r["state"]) not in blocked)
    for line in result["selftest"]["calculations"]:
        if line.startswith("NOT VERIFIED"):
            if not ("placeholder" in line and solved and not any("(màu chữ placeholder" in i["what"] for i in open_items)):
                open_items.append({"part": "Phép tính và bộ đo", "what": line[len("NOT VERIFIED "):], "where": []})
    return solved, open_items, runs


def git_state():
    """Commit được kiểm tra. Có thay đổi chưa commit thì phải nói rõ, để không lấy báo cáo này nghiệm thu cho mã khác."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT)] + list(args), capture_output=True, text=True, timeout=20, check=True).stdout.strip()
    try:
        changed = git("status", "--porcelain", "-uall", "--", ".").splitlines()
        # File đã sửa sẵn trước khi chạy mà bị sửa tiếp thì git status không đổi, nên giữ thêm giờ sửa cuối của mọi file nguồn
        stamp = max(p.stat().st_mtime_ns for p in ROOT.rglob("*") if p.is_file() and QA / "out" not in p.parents and "__pycache__" not in p.parts and p.name != ".DS_Store")
        return {"commit": git("rev-parse", "HEAD"), "changed": changed, "stamp": stamp}
    except (OSError, subprocess.SubprocessError):
        return {"commit": "không xác định", "changed": [], "stamp": 0}


def screenshots(page, folder, shots):
    folder.mkdir()

    def take(name, path, query, ready, width, height, theme, screen, toc=False, most=1):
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
            row["pages"] = 1
            # Cuộn thật từng đoạn thay vì phóng cao cửa sổ: thấy đúng thứ người dùng thấy, kể cả khung dính đè lên nội dung
            for number in range(2, most + 1):
                before, after = page.js("(() => { const y = scrollY; window.scrollTo({ top: y + innerHeight * 0.8, behavior: 'instant' }); return [y, scrollY]; })()")
                if after <= before + 1:
                    break
                time.sleep(0.35)
                page.shoot(folder / ("%s-p%d.jpg" % (name, number)))
                row["pages"] = number
            row["cut"] = bool(page.js("scrollY + innerHeight < document.documentElement.scrollHeight - 2")) if most > 1 else None
        except (TimeoutError, RuntimeError) as error:
            row["ok"], row["why"] = False, clean(error)
        shots.append(row)
        print("\rẢnh chụp: %d" % sum(s.get("pages", 0) for s in shots), end="", flush=True)

    def concept(key, folder_name, screen, width, height, theme, toc=False):
        name = "-".join([key, screen, str(width), theme] + (["muc-luc"] if toc else []))
        take(name, folder_name + "/index.html", "?profile=p1&theme=%s#/%s" % (theme, screen), "window.SBO && SBO.screen() === '%s' && document.querySelector('main h1')" % screen, width, height, theme, screen, toc,
             1 if toc or screen == "optimize" else 8 if theme == "light" else 3)  # Đường Hòa Vốn tự rời màn Tính toán nên chỉ chụp một ảnh

    for width, height in ((375, 812), (1440, 900)):
        for theme in ("light", "dark"):
            for key, _, folder_name in CONCEPTS:
                for screen in screens_of(key):
                    concept(key, folder_name, screen, width, height, theme)
            take("portal-%d-%s" % (width, theme), "index.html", "?theme=" + theme, "document.querySelector('iframe')", width, height, theme, "portal", most=4)
    take("portal-so-ket-qua", "index.html", "?theme=light&screen=results", "document.querySelectorAll('iframe').length === %d" % len(CONCEPTS), 1440, 1000, "light", "portal", most=2)
    where = {key: folder_name for key, _, folder_name in CONCEPTS}
    for key, screen, width, height, toc in EXTRA:
        concept(key, where[key], screen, width, height, "light", toc)
    # Hồ sơ dị ứng và nhà hàng chưa trả lời: nơi giao diện phải giải thích món bị loại và lý do chưa kết luận
    for key, _, folder_name in CONCEPTS:
        for screen in screens_of(key, ["menu", "results"]):
            for width, height in ((375, 812), (1440, 900)):
                take("%s-%s-%d-light-di-ung" % (key, screen, width), folder_name + "/index.html", "?profile=p2&restaurant=chua-hoi&theme=light#/" + screen, "window.SBO && SBO.screen() === '%s' && document.querySelector('main h1')" % screen, width, height, "light", screen, most=3)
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
    bad_shots = [s for s in result["screenshots"] if not s["ok"]]
    d = result["conceptD"]
    fails = test["totals"]["failKinds"] + len(result["console"]) + len(result["fonts"]) + sum(1 for p in result["placeholders"] if p["state"] == "fail") + sum(1 for s in result["styles"] if not s["ok"])
    fails += len(d.get("problems", [])) + sum(1 for c in d.get("checks", []) if not c["ok"])
    unsure = len(d.get("unknown", [])) + len(reconcile(result)[1]) + len(bad_shots) + sum(1 for p in result["placeholders"] if p["state"] == "unknown") + len(result["skipped"])
    if not test["complete"] or any(p["runsDone"] != p["runsExpected"] for p in test["parts"]) or len(test["parts"]) != len(CONCEPTS) + 1 or d.get("runs") != D_RUNS or len(result["styles"]) != STYLE_CHECKS:
        unsure += 1
    return "FAIL" if fails else "NOT VERIFIED" if unsure else "PASS"


def markdown(r):
    t, c, runs = r["selftest"], r["selftest"]["totals"]["calculations"], r["selftest"]["totals"]["runs"]
    solved, open_items, solved_runs = reconcile(r)
    changed = r["git"]["changed"]
    out = ["# Báo cáo QA tự động", "", "- Kết luận: **%s**" % r["verdict"], "- Commit được kiểm tra: `%s`%s" % (r["git"]["commit"], ", **kèm %d file chưa commit trong prototypes/**" % len(changed) if changed else ""),
           "- Thời điểm: %s, chạy %d giây" % (r["time"], r["seconds"]), "- Trình duyệt: %s, tỉ lệ điểm ảnh %s" % (r["browser"], t["devicePixelRatio"]), "",
           "| Loại kết quả | Lượt màn hình |", "| :--- | ---: |", "| Đạt khi chạy | %d |" % runs["pass"], "| Trượt khi chạy | %d |" % runs["fail"], "| Selftest không đo được, đã có phép đo độc lập đạt | %d |" % solved_runs,
           "| Chưa đo được bằng máy | %d |" % (runs["notVerified"] - solved_runs), "", "Mọi ảnh chụp đều cần người xem. Máy không chấm thẩm mỹ.", "",
           "| Nhóm, số liệu gốc | PASS | FAIL | NOT VERIFIED |", "| :--- | ---: | ---: | ---: |", "| Phép tính và bộ đo | %(pass)d | %(fail)d | %(notVerified)d |" % c, "| Lượt màn hình | %(pass)d | %(fail)d | %(notVerified)d |" % runs]
    ph = [p["state"] for p in r["placeholders"]]
    d = r["conceptD"]
    good, bad = [c for c in d.get("checks", []) if c["ok"]], [c for c in d.get("checks", []) if not c["ok"]] + d.get("problems", [])
    out += ["| Placeholder, đo bằng DevTools | %d | %d | %d |" % (ph.count("pass"), ph.count("fail"), ph.count("unknown")),
            "| Concept D, trạng thái và thao tác | %d | %d | %d |" % (len(good), len(bad), len(d.get("unknown", []))),
            "| Đổi phong cách ăn ở màn Kết quả | %d | %d | %d |" % (sum(s["ok"] for s in r["styles"]), sum(not s["ok"] for s in r["styles"]), max(0, STYLE_CHECKS - len(r["styles"]))), "",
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
            ["- Placeholder %(concept)s, %(screen)s, %(width)s, %(at)s, ô %(field)s: %(ratio)s" % p for p in r["placeholders"] if p["state"] == "fail"] +
            ["- Concept D, %(where)s: %(what)s" % x for x in bad] + ["- Đổi phong cách ăn, %(what)s" % s for s in r["styles"] if not s["ok"]] + ["- Chữ bị vá bằng font khác: %s, %s, “%s” dùng %s" % (f["concept"], f["screen"], f["text"], " và ".join(f["fonts"])) for f in r["fonts"]])
    section("Font tiếng Việt", ["- %s: đã kiểm %d đoạn chữ" % item for item in r["fontsChecked"].items()] + ["", "Phạm vi: mọi màn hình với hồ sơ mẫu, thêm thực đơn, kết quả và so sánh với hồ sơ dị ứng, 1440px, nền sáng. Chưa gồm hộp thoại. Dấu đặt lệch trong cùng một font phải nhìn ảnh."])
    section("Concept D", ["- %d/%d lượt ở 4 cỡ màn hình và 2 nền: 9 trạng thái kết luận, 2 hộp thoại, thanh kéo bằng phím, ghi câu trả lời dị ứng, đổi phong cách ăn và đổi vé" % (d["runs"], D_RUNS), "- Contrast đạt %(pass)d, trượt %(fail)d, chưa đo được %(unknown)d" % d["text"], "- %d ảnh trong thư mục `concept-d/`, cần nhìn bằng mắt" % len(d["images"])] if d.get("text") else [])
    section("Lỗi console và exception", ["- %(kind)s ở %(page)s, %(times)d lần: %(text)s" % x for x in r["console"]])
    section("Chưa đo được bằng máy", ["- %s: %s%s" % (i["part"], i["what"], ", %d lần (%s)" % (len(i["where"]), places(i["where"])) if i["where"] else "") for i in open_items] +
            ["- Placeholder %(concept)s, %(screen)s, %(width)s, %(at)s, ô %(field)s: %(why)s" % p for p in r["placeholders"] if p["state"] == "unknown"] + ["- Concept D, %(where)s: %(what)s" % x for x in d.get("unknown", [])] + ["- Không chụp được %(file)s: %(why)s" % s for s in r["screenshots"] if not s["ok"]] + ["- " + s for s in r["skipped"]])
    section("Đã giải quyết bằng phép đo độc lập", ["- %d chỗ selftest không đọc được placeholder khớp với số đo DevTools của đúng ô, màn hình, bề rộng và trạng thái." % solved] if solved else [])
    section("Lượt phải làm lại", ["- %s: %s %s %s, %s" % (p["name"], x["screen"], x["width"], x["state"], x["why"]) for p in t["parts"] for x in p["retries"]])
    section("Ghi chú, không tính là lỗi", ["- %s: %s, %d lần" % (p["name"], f["what"], len(f["where"])) for p in t["parts"] for f in p["notes"]])
    section("Ảnh cần nhìn bằng mắt", ["- `%s`%s%s" % (s["file"], ", %d đoạn cuộn (-p2 trở đi)" % s["pages"] if s["pages"] > 1 else "", ", trang còn dài hơn phần đã chụp" if s.get("cut") else "") for s in r["screenshots"] if s["ok"]])
    out += ["", "Lỗi ResizeObserver được cài sẵn trong selftest để thử bộ đo: thấy %d lần, không tính là lỗi." % r["planted"], "Ảnh chỉ là bằng chứng để người xem đánh giá. Chụp được ảnh không có nghĩa là giao diện đạt.", ""]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="QA tự động cho bốn prototype và trang so sánh")
    parser.add_argument("--open", action="store_true", help="chạy xong thì mở trang so sánh ở màn Kết quả bằng trình duyệt mặc định")
    parser.add_argument("--dpr", type=float, default=1.8, help="tỉ lệ điểm ảnh khi chạy selftest; mặc định 1.8 là tỉ lệ từng làm lộ sai số làm tròn")
    parser.add_argument("--minutes", type=float, default=25, help="thời gian tối đa cho selftest")
    parser.add_argument("--no-screenshots", action="store_true", help="bỏ phần chụp ảnh")
    options = parser.parse_args()
    binary = next((b for b in BROWSERS if os.path.exists(b)), None)
    if not binary:
        print("BLOCKED: không tìm thấy Google Chrome trong thư mục Applications.")
        return 2

    began, clock, profile = time.monotonic(), time.time(), tempfile.mkdtemp(prefix="sbo-qa-")
    result = {"time": datetime.now().strftime("%Y-%m-%d %H:%M"), "placeholders": [], "screenshots": [], "skipped": [], "console": [], "planted": 0, "fonts": [], "fontsChecked": {}, "conceptD": {}, "styles": [], "git": git_state()}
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
        print("Đang chạy trên %s, khoảng 10 phút. Bạn có thể làm việc khác, nhưng đừng gập máy: máy ngủ thì phải chạy lại." % result["browser"])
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
        later_step("Kiểm tra font", lambda: fonts(page, result["fonts"], result["fontsChecked"]))
        later_step("Thử đổi phong cách ăn", lambda: styles(page, result["styles"]))
        later_step("Thử Concept D", lambda: concept_d(page, out / "concept-d", result["conceptD"]))
        if options.no_screenshots:
            result["skipped"].append("Không chụp ảnh theo yêu cầu")
        else:
            later_step("Chụp ảnh", lambda: screenshots(page, out / "screenshots", result["screenshots"]))
        later_step("Đọc lỗi console", collect)
        # Đồng hồ monotonic của macOS đứng khi máy ngủ, đồng hồ thường thì không. Chỉ thêm lời giải thích: FAIL đã ghi vẫn là FAIL
        asleep = (time.time() - clock) - (time.monotonic() - began)
        if asleep > 20:
            result["skipped"].append("Máy ngủ khoảng %d phút trong lúc chạy, nên mọi số đo của lần này không đủ tin cậy. Hãy mở nắp máy, cắm sạc rồi chạy lại" % max(1, round(asleep / 60)))
        if git_state() != result["git"]:
            result["skipped"].append("Mã trong prototypes/ đổi trong lúc chạy, nên báo cáo không gắn được với một phiên bản. Hãy chạy lại")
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
    if options.open:
        preview = (ROOT / "index.html").as_uri() + "?theme=light&screen=results"
        print("Bản xem thử (nếu trình duyệt không tự mở, dán dòng này vào thanh địa chỉ):\n" + preview)
        webbrowser.open(preview)
    return {"PASS": 0, "FAIL": 1}.get(result["verdict"], 3)


if __name__ == "__main__":
    sys.exit(main())
