#!/usr/bin/env python3
"""Dựng bộ ảnh món từ một nguồn metadata: concept-d-culinary/art/assets.json.

    python3 prototypes/tools/food_assets.py

Cần Pillow có hỗ trợ WebP. Mỗi lần chạy:
  1. Ảnh mới trong art/inbox/<mã món>.png thành bản ứng viên, CHƯA hiện trong giao diện.
  2. Ứng viên có "approved": true thay ảnh hiện tại.
  3. Kiểm metadata và giấy phép, dựng WebP nhiều cỡ, catalog.js, bảng ghi công và file prompt.
Không gọi mạng. Lỗi metadata thì dừng, không ghi gì ra giao diện.
"""
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat
except ImportError:
    sys.exit("Thiếu Pillow. Dùng một Python đã có Pillow, hoặc nhờ AI agent chạy bước này.")

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "concept-d-culinary" / "art"
SRC, INBOX, META = ART / "src", ART / "inbox", ART / "assets.json"
PROMPTS, LEDGER = ROOT.parent / "docs" / "design" / "FOOD_IMAGE_PROMPTS.md", ROOT / "ASSETS.md"
WIDTHS, MASTER, SMALLEST = (240, 480, 960), 1200, 720
AUDITS = ("KEEP", "IMPROVE", "REPLACE", "MISSING")

STYLE = """Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: {brief}.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round {vessel}, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: {glaze} with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation."""


def fail(errors):
    sys.exit("DỪNG, metadata chưa hợp lệ:\n- " + "\n- ".join(errors))


GLAZES = {"ivory": "matte warm ivory stoneware", "jade": "deep jade green glazed stoneware"}  # món trắng dùng men ngọc để không chìm vào đĩa
MATCH = "Match the attached reference exactly for camera, light, background, tableware material and colour grade. %sChange only the food."


def prompt(asset):
    return STYLE.format(brief=asset["brief"], vessel="shallow bowl" if asset.get("vessel") == "bowl" else "plate", glaze=GLAZES[asset.get("glaze", "ivory")])


def match(asset):
    """Dòng dán kèm ảnh mẫu. Ảnh mẫu là đĩa trắng ngà, nên món dùng bát hoặc men ngọc phải nói rõ chỗ khác."""
    other = [x for x in ("a shallow bowl instead of the plate" if asset.get("vessel") == "bowl" else "", "deep jade green glaze instead of ivory" if asset.get("glaze") == "jade" else "") if x]
    return MATCH % ("Use %s. " % " and ".join(other) if other else "")


def square(image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    side = min(image.size)
    return ImageOps.fit(image, (min(side, MASTER),) * 2, Image.LANCZOS)


def graded(image, balance):
    """Ảnh chụp từ nhiều nguồn: đưa độ sáng về gần nhau, tối nhẹ ở vành. Ảnh AI đã theo một chuẩn nên không chỉnh.

    Cân màu tự động làm món màu đỏ, cam xỉn đi, nên chỉ dùng cho ảnh ám màu rõ, đánh dấu "balance" trong metadata."""
    if balance:
        mean = ImageStat.Stat(image).mean
        gains = [1 + 0.35 * (max(0.75, min(1.4, sum(mean) / 3 * w / m)) - 1) for m, w in zip(mean, (1.04, 1.0, 0.94))]
        image = Image.merge("RGB", [c.point([min(255, round(v * g)) for v in range(256)]) for c, g in zip(image.split(), gains)])
    light = ImageStat.Stat(image.convert("L")).median[0] / 255
    gamma = max(0.82, min(1.15, 1 + 0.6 * (light - 0.47)))
    image = image.point([round(255 * (v / 255) ** gamma) for v in range(256)] * 3)
    small = Image.new("L", (180, 180), 222)
    ImageDraw.Draw(small).ellipse((14, 14, 166, 166), fill=255)
    vignette = small.filter(ImageFilter.GaussianBlur(14)).resize(image.size, Image.BICUBIC)
    return ImageChops.multiply(image, Image.merge("RGB", [vignette] * 3))


def write(path, text):
    """Ghi qua file tạm rồi đổi tên: hỏng giữa chừng thì bản cũ còn nguyên."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(text, encoding="utf-8")
    os.replace(temp, path)


def save(data):
    write(META, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def promote(data):
    for asset in data["assets"]:
        if asset["candidate"] and asset["candidate"].get("approved") is True:
            asset["current"] = {k: v for k, v in asset["candidate"].items() if k != "approved"}
            asset.update(candidate=None, audit="KEEP", note="Theo chuẩn FOOD_ART_DIRECTION, đã duyệt")


def intake(data):
    """Tên file là mã món. Ảnh mới luôn chờ duyệt.

    Đọc và kiểm hết trước, lưu metadata, rồi mới dọn inbox: một file hỏng không kéo theo file khác."""
    by_id, ready = {a["id"]: a for a in data["assets"]}, {}
    for file in sorted(INBOX.glob("*")) if INBOX.is_dir() else []:
        if file.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp") or file.name.startswith("_"):
            continue
        why = "không có mã món này trong assets.json" if file.stem not in by_id else "đã có file khác cùng mã món" if file.stem in ready else ""
        if not why:
            try:
                with Image.open(file) as image:
                    if min(image.size) < 1000:
                        why = "cạnh ngắn %d px, cần ít nhất 1000" % min(image.size)
                    else:
                        ready[file.stem] = (file, square(image))
            except (OSError, SyntaxError, ValueError):
                why = "không đọc được ảnh"
        if why:
            print("Bỏ qua %s: %s" % (file.name, why))
    for key, (_, master) in ready.items():
        asset = by_id[key]
        version = max(p["version"] if p else 0 for p in (asset["current"], asset["candidate"])) + 1
        name = "%s-v%d.webp" % (key, version)
        master.save(SRC / name, quality=92, method=6)
        asset["candidate"] = {"version": version, "method": "ai", "by": "ChatGPT Images, theo prompt của dự án", "licence": "openai-output", "url": "", "date": datetime.date.today().isoformat(),
                              "file": name, "prompt": hashlib.sha256(prompt(asset).encode()).hexdigest()[:12], "approved": False}
    if ready:
        save(data)
        done = INBOX / "_da-nhan"
        done.mkdir(exist_ok=True)
        for key, (file, _) in ready.items():
            file.replace(done / ("v%d-%s" % (by_id[key]["candidate"]["version"], file.name)))
    return list(ready)


def check(data):
    errors, seen = [], set()
    for a in data["assets"]:
        at = a.get("id", "?")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", at) or at in seen:
            errors.append(at + ": mã món sai dạng hoặc trùng")
        seen.add(at)
        if a["audit"] not in AUDITS or (a["audit"] == "MISSING") != (a["current"] is None):
            errors.append(at + ": phân loại không khớp với việc có ảnh hay không")
        if a.get("glaze", "ivory") not in GLAZES or a.get("vessel", "plate") not in ("plate", "bowl"):
            errors.append(at + ": loại đĩa hoặc men không có trong chuẩn")
        if not a["brief"] or not a["name"]:
            errors.append(at + ": thiếu tên hoặc mô tả ảnh")
        for p in (a["current"], a["candidate"]):
            if not p:
                continue
            lost = [k for k in ("version", "method", "by", "licence", "url", "date", "file") if k not in p]
            if lost or type(p["version"]) is not int or p["version"] < 1:
                errors.append(at + ": thiếu hoặc sai trường " + ", ".join(lost or ["version"]))
                continue
            if p["licence"] not in data["licences"]:
                errors.append(at + ": giấy phép không nằm trong danh sách được phép")
            if p["method"] not in ("photo", "ai") or not p["by"] or not p["date"]:
                errors.append(at + ": thiếu cách tạo, tác giả hoặc ngày")
            if (p["method"] == "ai") != (p["licence"] == "openai-output"):
                errors.append(at + ": cách tạo không khớp giấy phép")
            if p["method"] == "photo" and not p["url"].startswith("https://"):
                errors.append(at + ": ảnh chụp phải có trang gốc")
            if p["licence"].startswith("cc-by") and not p.get("title"):
                errors.append(at + ": CC BY phải ghi tên tác phẩm")
            if not (SRC / p["file"]).is_file():
                errors.append(at + ": không thấy file gốc " + p["file"])
            else:
                with Image.open(SRC / p["file"]) as image:
                    if min(image.size) * (p["crop"][2] if p.get("crop") else 1) < SMALLEST:
                        errors.append("%s: ảnh gốc nhỏ hơn %d px" % (at, SMALLEST))
    if errors:
        fail(errors)


def build(data):
    keep, catalog = set(), {}
    for a in data["assets"]:
        p = a["current"]
        if not p:
            continue
        with Image.open(SRC / p["file"]) as image:
            if p.get("crop"):  # [trái, trên, cạnh] theo tỷ lệ 0 đến 1, để vành đĩa trùng vành tròn của giao diện
                x, y, side = p["crop"]
                image = ImageOps.exif_transpose(image)
                x, y, side = x * image.width, y * image.height, side * image.width
                image = image.crop((round(x), round(y), round(x + side), round(y + side)))
            master = square(image)
        if p["method"] == "photo":
            master = graded(master, p.get("balance"))
        widths = [w for w in WIDTHS if w < master.width]
        if len(widths) < len(WIDTHS):
            widths.append(master.width)
        for w in widths:
            name = "%s-v%d-%d.webp" % (a["id"], p["version"], w)
            master.resize((w, w), Image.LANCZOS).save(ART / name, quality=80, method=6)
            keep.add(name)
        licence = data["licences"][p["licence"]]
        tone = "#%02x%02x%02x" % master.resize((1, 1), Image.BOX).getpixel((0, 0))
        catalog[a["id"]] = {"v": p["version"], "w": widths, "tone": tone, "ai": p["method"] == "ai", "title": p.get("title", ""), "by": p["by"], "licence": licence["name"], "licenceUrl": licence["url"], "url": p["url"]}
    rows = ",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in catalog.items())
    write(ART / "catalog.js", "/* Tự sinh bởi tools/food_assets.py từ assets.json. Không sửa tay. Món không có ở đây thì hiện đĩa trống. */\nwindow.SBO.PHOTOS = {\n%s\n};\n" % rows)
    ids = {a["id"] for a in data["assets"]}
    for old in ART.glob("*.webp"):  # chỉ xóa file do công cụ này dựng, và chỉ sau khi catalog mới đã ghi xong
        made = re.fullmatch(r"(.+)-v\d+-\d+\.webp", old.name)
        if made and made[1] in ids and old.name not in keep:
            old.unlink()
    return keep


def documents(data):
    rows = ["| Món | Cách tạo | Tên tác phẩm, tác giả | Giấy phép | Nguồn |", "| :--- | :--- | :--- | :--- | :--- |"]
    for a in data["assets"]:
        p = a["current"]
        if p:
            n = data["licences"][p["licence"]]
            rows.append("| %s | %s | %s | %s | %s |" % (a["name"], "Ảnh AI" if p["method"] == "ai" else "Ảnh chụp", ("“%s”, " % p["title"] if p.get("title") else "") + p["by"], "[%s](%s)" % (n["name"], n["url"]) if n["url"] else n["name"], "[trang gốc](%s)" % p["url"].replace("(", "%28").replace(")", "%29") if p["url"] else "Prompt `%s`" % p.get("prompt", "")))
    missing = [a["name"] for a in data["assets"] if not a["current"]]
    rows += ["", "Chưa có ảnh, giao diện hiện đĩa trống: %s." % (", ".join(missing) or "không có món nào")]
    text = LEDGER.read_text(encoding="utf-8")
    begin, end = "<!-- food_assets:begin -->", "<!-- food_assets:end -->"
    if text.count(begin) != 1 or text.count(end) != 1:
        fail(["ASSETS.md thiếu cặp dấu food_assets"])
    write(LEDGER, text.split(begin)[0] + begin + "\n" + "\n".join(rows) + "\n" + end + text.split(end)[1])

    todo = [a for a in data["assets"] if not a["current"] or a["current"]["method"] != "ai"]
    order = {"MISSING": 0, "REPLACE": 1, "IMPROVE": 2, "KEEP": 3}
    todo.sort(key=lambda a: (not a.get("hero"), order[a["audit"]]))
    out = ["# Prompt tạo ảnh món", "", "File này do `prototypes/tools/food_assets.py` sinh ra, không sửa tay. Chuẩn hình ảnh: [FOOD_ART_DIRECTION](FOOD_ART_DIRECTION.md).", "",
           "## Cách làm", "", "Làm thử bốn món trước: `tom-su`, `cua`, `kem`, `ha-cao`. Báo agent xem bốn ảnh đó rồi mới làm tiếp, vì có thể phải chỉnh prompt chung.", "",
           "1. Mở **một** cuộc trò chuyện ChatGPT cho cả bộ. Dán prompt của ảnh mẫu bên dưới trước, tạo tới khi ưng ý.",
           "2. Với mỗi món sau, đính kèm ảnh mẫu đó, rồi dán prompt của món. Mỗi prompt đã có sẵn dòng yêu cầu khớp với ảnh mẫu.",
           "3. Tải bản gốc, không chụp màn hình. Ảnh vuông, cạnh từ 1000 px.",
           "4. Đặt tên đúng mã món, ví dụ `ghe.png`, bỏ vào `prototypes/concept-d-culinary/art/inbox/`. Thư mục này không lên GitHub.",
           "5. Báo AI agent. Agent nhận ảnh, đối chiếu với checklist, và chỉ đưa vào giao diện ảnh đạt.", "",
           "Tạo lại nếu: đĩa bị cắt hoặc không tròn, nhiều món hơn mô tả, có nguyên liệu ngoài mô tả, sai số càng hoặc chân, có chữ, hoặc trông như nhựa.", "",
           "**Ảnh mẫu của cả bộ:** `%s`. Còn %d món cần ảnh." % (next((a["id"] for a in todo if a.get("hero")), "không còn"), len(todo)), "",
           "Ảnh cuối có thể mất nhãn nguồn gốc C2PA khi đổi định dạng, nên giao diện luôn ghi rõ ảnh nào tạo bằng AI."]
    for a in todo:
        out += ["", "## `%s.png`: %s" % (a["id"], a["name"]), "", "%s%s. %s." % (a["audit"], ", hay xuất hiện đầu trang" if a.get("hero") else "", a["note"]), "", "```text"] + ([match(a), ""] if a is not todo[0] else []) + [prompt(a), "```"]
    write(PROMPTS, "\n".join(out) + "\n")


def sheet(data):
    """Bảng ảnh cũ và ứng viên đặt cạnh nhau, cắt tròn như giao diện, để người duyệt so."""
    pairs = [a for a in data["assets"] if a["candidate"]][:100]  # duyệt từng đợt, một bảng không quá dài
    if not pairs:
        return
    page = Image.new("RGB", (4 * 330, 350 * ((len(pairs) + 1) // 2)), "#123f35")
    mask = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 299, 299), fill=255)
    for i, a in enumerate(pairs):
        for k, p in enumerate((a["current"], a["candidate"])):
            x, y = (i % 2 * 2 + k) * 330 + 15, i // 2 * 350 + 10
            if p:
                with Image.open(SRC / p["file"]) as image:
                    page.paste(square(image).resize((300, 300)), (x, y), mask)
            ImageDraw.Draw(page).text((x, y + 312), a["id"] + (" moi" if k else " cu"), fill="white")
    INBOX.mkdir(exist_ok=True)
    page.save(INBOX / "_so-sanh.jpg", quality=88)
    print("Bảng so sánh: art/inbox/_so-sanh.jpg")


def main():
    data = json.loads(META.read_text(encoding="utf-8"))
    check(data)
    promote(data)  # trước khi nhận ảnh mới, để ảnh đã duyệt không bị ảnh mới đè
    new = intake(data)
    check(data)
    save(data)
    files = build(data)
    documents(data)
    sheet(data)
    count = {k: sum(a["audit"] == k for a in data["assets"]) for k in AUDITS}
    print("%d món, %s. %d file WebP, %d KB. Mới nhận: %s" % (len(data["assets"]), ", ".join("%s %d" % x for x in count.items()), len(files), sum((ART / f).stat().st_size for f in files) // 1024, ", ".join(new) or "không"))


if __name__ == "__main__":
    main()
