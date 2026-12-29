"""Checks the observation files: `python -m accuracy.validate_data [--folder PATH]`."""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from accuracy.data_files import origin
from accuracy.observations import DATA_DIR, dish_ids, is_counted, read_prices, read_yields
from smart_buffet.infrastructure.json_catalog import load_demo_catalog


def main(arguments: Sequence[str] | None = None) -> int:
    """1 when anything is wrong, a missing file included: nothing was validated then."""
    parser = argparse.ArgumentParser(description="Kiểm tra dữ liệu quan sát giá và tỷ lệ ăn được.")
    parser.add_argument("--folder", type=Path, default=DATA_DIR)
    folder = parser.parse_args(arguments).folder

    known = {dish.id for place in load_demo_catalog().restaurants for dish in place.dishes}
    errors = 0
    print(origin(folder))
    for name, table in (("Giá", read_prices(folder)), ("Tỷ lệ", read_yields(folder))):
        for problem in table.problems:
            print(problem)
        errors += sum(problem.is_error for problem in table.problems)
        split = Counter(row["collection"] for row in table.rows)
        print(f"{name}: đọc {table.read} dòng, hợp lệ {len(table.rows)}, theo tập {dict(split)}")
        print(f"  ghi KHÔNG TÍNH: {sum(not is_counted(row) for row in table.rows)} dòng")
        mentioned = {dish_id for row in table.rows for dish_id in dish_ids(row)}
        if unknown := sorted(mentioned - known):
            print(f"  LỖI dish_ids không có trong dữ liệu mẫu: {', '.join(unknown)}")
            errors += 1
    print(f"Tổng: {errors} lỗi.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
