"""The whole product through its API, with made-up data and a database of its own.

    PYTHONPATH=src python -m examples.api_demo

Every step checks its own result, so the test suite runs this file too. It talks to the real
application in this process: no network port is opened.
"""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from smart_buffet.api.app import create_app
from smart_buffet.modules.optimizer.presentation import exact_money, money
from smart_buffet.settings import Settings

MENU = """ten_mon,nhom,gia_kg,gram_phan,ty_le_an_duoc
Ghẹ hấp,giap_xac,769000,125,35
Mực nướng,nhuyen_the,320000,90,95
Ba chỉ bò,thit,365000,60,100
Sườn nướng,thit,210000,80,70
Cá hồi áp chảo,ca,520000,70,100
Rau muống xào,rau,40000,80,100
Nấm nướng,rau,120000,60,100
Há cảo,dimsum,180000,75,100
Món sai,khong_co_nhom,1,1,1
"""
ONLY_PREMIUM = {"Ghẹ hấp", "Cá hồi áp chảo"}


def client_for(database: Path) -> TestClient:
    return TestClient(
        create_app(Settings(database=database, seed_demo=False)),
        base_url="http://127.0.0.1:8000/api/v1/",
        client=("127.0.0.1", 50000),
    )


def run_demo(database: Path, say: Callable[[str], None] = print) -> None:
    def call(method: str, path: str, expected: int = 200, **options: Any) -> Any:
        response = api.request(method, path, **options)
        if response.status_code != expected:
            raise RuntimeError(f"{method} {path}: {response.status_code} {response.text}")
        return response.json() if response.content else None

    def check(condition: bool, what: str) -> None:
        if not condition:
            raise RuntimeError(f"không đúng như mong đợi: {what}")

    with client_for(database) as api:
        say(f"1-2. Ứng dụng và SQLite: {call('GET', 'health')['status']}")

        restaurant = call("POST", "restaurants", 201, json={"name": "Buffet Ví Dụ"})
        home = f"restaurants/{restaurant['id']}"
        say(f"3. Tạo nhà hàng {restaurant['name']}")

        standard, premium = (
            call("POST", f"{home}/tiers", 201, json=tier)
            for tier in (
                {"name": "Standard", "list_price": 249000, "tax_percent": 8},
                {"name": "Premium", "list_price": 399000, "tax_percent": 8},
            )
        )
        prices = [exact_money(tier["payable_price"]) for tier in (standard, premium)]
        say(f"4. Hai vé: {prices[0]} và {prices[1]}")

        preview = call(
            "POST", "menu-previews/csv", files={"file": ("menu.csv", MENU.encode(), "text/csv")}
        )
        check(len(preview["dishes"]) == 8 and len(preview["errors"]) == 1, "xem trước CSV")
        check(call("GET", home)["dishes"] == [], "xem trước không lưu gì")
        say(f"5. Xem trước CSV: 8 món, dòng {preview['errors'][0]['line']} sai")

        dishes = [
            {
                **{key: value for key, value in dish.items() if key != "line"},
                "tier_ids": [premium["id"]]
                + ([] if dish["name"] in ONLY_PREMIUM else [standard["id"]]),
            }
            for dish in preview["dishes"]
        ]
        saved = call("POST", f"{home}/dishes", json={"dishes": dishes})["results"]
        ids = {d["name"]: r["dish_id"] for d, r in zip(dishes, saved, strict=True)}
        conflicts = call("POST", f"{home}/dishes", 409, json={"dishes": dishes})["error"]
        check(len(conflicts["conflicts"]) == 8, "nhập lại phải báo trùng")
        say("6. Đã lưu 8 món; gửi lại lần nữa thì báo trùng, không ghi đè")

        ticket: dict[str, Any] = {
            "restaurant_id": restaurant["id"],
            "tier_id": premium["id"],
            "profile": {"capacity_g": 450, "stars": {ids["Mực nướng"]: 5}},
        }
        styles = call("POST", "evaluations", json=ticket)["evaluations"]
        check([s["style"] for s in styles] == ["balanced", "max_value", "personalized"], "3 cách")
        say("7-8. Không dị ứng, 450 g:")
        for style in styles:
            value = money(style["reference_value"]["base"])
            say(f"     {style['style']}: {style['verdict_label']}, giá trị khoảng {value}")

        versus = call("POST", "comparisons", json={**ticket, "other_tier_id": standard["id"]})
        say(f"9. Premium so với Standard: {versus['outcome']}")

        before = call("GET", home)
        changes = {"capacity_g": 300, "payable_price": 350000}
        tried = call("POST", "what-ifs", json={**ticket, "changes": changes})
        check(tried["after"]["capacity_g"] == 300, "what-if")
        check(call("GET", home) == before, "what-if không sửa dữ liệu gốc")
        say(f"10. Ăn 300 g, giá 350.000đ: {tried['after']['verdict_label']}")

        ticket["profile"]["allergens"] = ["crustaceans"]
        advice = call("POST", "advice", json=ticket)
        check(advice["evaluation"]["menu"] == [], "món chưa hỏi không được gợi ý")
        say(f"11. Dị ứng giáp xác: {advice['evaluation']['verdict_label']}")
        say(f"    Nên hỏi: {advice['questions'][0]['text']}")

        crab = f"{home}/dishes/{ids['Ghẹ hấp']}/allergens/crustaceans"
        call("PUT", crab, 409, json={"status": "not_reported"})
        answers = 0
        names = {dish_id: name for name, dish_id in ids.items()}
        while advice["questions"][0]["topic"] == "allergens":
            dish_id = advice["questions"][0]["dish_ids"][0]
            answer = "contains" if dish_id == ids["Há cảo"] else "not_reported"
            address = f"{home}/dishes/{dish_id}/allergens/crustaceans"
            call("PUT", address, json={"status": answer, "asked_name": names[dish_id]})
            answers += 1
            advice = call("POST", "advice", json=ticket)
        shown = {item["dish_id"] for item in advice["evaluation"]["menu"]}
        check(bool(shown), "đã hỏi xong thì có thực đơn")
        check(not shown & {ids["Ghẹ hấp"], ids["Há cảo"]}, "món có giáp xác không được gợi ý")
        say(f"12. Sau {answers} câu trả lời: {advice['evaluation']['verdict_label']}")

        rib = f"{home}/dishes/{ids['Sườn nướng']}"
        renamed = call("PATCH", rib, json={"name": "Sườn sốt đặc biệt", "price_per_kg": 230000})
        check("crustaceans" not in renamed["allergens"], "đổi tên phải hỏi lại dị ứng")
        call("DELETE", f"{home}/dishes/{ids['Nấm nướng']}", 204)
        say("13. Đổi tên một món (phải hỏi lại dị ứng), xóa một món")
        last = call("GET", home)

    with client_for(database) as api:
        check(call("GET", home) == last, "dữ liệu còn nguyên sau khi khởi động lại")
        say(f"14. Khởi động lại: còn đủ {len(last['dishes'])} món và 2 hạng vé")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        run_demo(Path(folder) / "demo.sqlite3")
    print("Demo chạy trọn vẹn.")
