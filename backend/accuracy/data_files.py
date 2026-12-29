"""Where the observed prices are, and whether they are the original ones, made up or something else.

Prices as read from shops are to live outside the public repository (D-84). Every command reads
them from the folder in SMART_BUFFET_ACCURACY_DATA, which has the same layout as the repository;
without it, from the repository itself.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
VARIABLE = "SMART_BUFFET_ACCURACY_DATA"
DATA_ROOT = Path(os.environ.get(VARIABLE) or ROOT).expanduser().resolve()
DATA, REFERENCE = "docs/accuracy/data", "docs/sprint/data/food_reference.csv"
PINS = ROOT / DATA / "private_data.json"
MADE_UP = "DU_LIEU_GIA_LAP.txt"  # a folder with this file holds no real price


@dataclass(frozen=True)
class Pins:
    """What the original files were, so that a copy can be checked once they are gone from here.

    `inputs` are read by the benchmark; `documents` only quote prices. Both map a path to a hash.
    The next three say what happens to them. `stays` names files a person has read and left as they
    are: why, and on how many lines an amount equals an observed price. More lines are reported.
    """

    inputs: Mapping[str, str]
    documents: Mapping[str, str]
    removed: Sequence[str]
    summarised: Sequence[str]
    edited: Sequence[str]
    stays: Mapping[str, Mapping[str, Any]]
    observations: int
    results: Mapping[str, Any]

    @property
    def files(self) -> dict[str, str]:
        return {**self.inputs, **self.documents}


def read_pins(path: Path = PINS) -> Pins:
    return Pins(**json.loads(path.read_text("utf-8")))


def sha256(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def is_linked(root: Path, name: str) -> bool:
    """Whether the file or a folder on the way to it from `root` is a symbolic link."""
    parts = Path(name).parts
    return any((root / Path(*parts[:n])).is_symlink() for n in range(1, len(parts) + 1))


def differences(root: Path, expected: Mapping[str, str]) -> list[str]:
    """One line for each file that is not there or is not the original. A link is neither: what it
    leads to can disappear without the folder changing."""
    found = []
    for name, digest in expected.items():
        path = root / name
        if is_linked(root, name):
            found.append(f"chỉ là liên kết: {name}")
        elif not path.is_file():
            found.append(f"thiếu {name}")
        elif sha256(path) != digest:
            found.append(f"khác bản gốc: {name}")
    return found


def origin(folder: Path) -> str:
    """The first line of every report: figures from made-up prices must never pass for accuracy."""
    folder = folder.resolve()
    if any((above / MADE_UP).is_file() for above in (folder, *folder.parents)):
        return "DỮ LIỆU GIẢ LẬP: chỉ chứng minh cách tính đúng, KHÔNG phải accuracy."
    if folder not in (DATA_ROOT / DATA, DATA_ROOT / DATA / "v2"):
        return "DỮ LIỆU: thư mục do người chạy chọn, không đối chiếu với bản gốc."
    wrong = differences(DATA_ROOT, read_pins().inputs)
    if not wrong:
        return "DỮ LIỆU GỐC: khớp SHA-256 của mọi file đầu vào."
    return (
        f"DỮ LIỆU KHÔNG PHẢI BẢN GỐC ({'; '.join(wrong)}). Giá thô nằm ngoài repo (D-84): đặt "
        f"{VARIABLE} là thư mục chứa chúng."
    )
