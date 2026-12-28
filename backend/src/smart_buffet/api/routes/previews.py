"""Reading a menu before storing it."""

from __future__ import annotations

from fastapi import APIRouter, UploadFile
from starlette.exceptions import HTTPException

from smart_buffet.api.schemas import CsvPreviewOut, ErrorOut
from smart_buffet.infrastructure.csv_menu import MAX_BYTES, parse_csv_menu

router = APIRouter(prefix="/menu-previews", tags=["Xem trước thực đơn"])

# Windows with Excel sends the second one for a .csv file.
CSV_TYPES = frozenset({"text/csv", "application/vnd.ms-excel", "application/csv", "text/plain"})


@router.post(
    "/csv",
    responses={413: {"model": ErrorOut}, 415: {"model": ErrorOut}},
    summary="Đọc thử file CSV, không lưu gì",
)
def preview_csv(file: UploadFile) -> CsvPreviewOut:
    """Cột: `ten_mon,nhom,gia_kg,gram_phan` và có thể thêm `ty_le_an_duoc`. Mã UTF-8, tối đa 2 MB
    và 500 món. Dòng sai được báo riêng, không chặn dòng đúng."""
    kind = (file.content_type or "").partition(";")[0].strip().lower()
    if kind not in CSV_TYPES and not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(415)
    content = file.file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(413)
    return CsvPreviewOut.of(parse_csv_menu(content))
