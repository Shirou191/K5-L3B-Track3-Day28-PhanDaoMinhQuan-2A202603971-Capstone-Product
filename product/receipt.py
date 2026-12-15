"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")
# Các dạng ngày đọc được trên phiếu. Đầu ra LUÔN là ISO YYYY-MM-DD (hợp đồng anh_phieu):
# phần sau (tri thức) so ngày theo thứ tự từ điển, "28-11-2026" <= "2026-11-01" là sai nghĩa (B5).
_DATE_FORMATS = ((re.compile(r"^\d{2}/\d{2}/\d{4}$"), "%d/%m/%Y"),
                 (re.compile(r"^\d{2}-\d{2}-\d{4}$"), "%d-%m-%Y"),
                 (re.compile(r"^\d{4}-\d{2}-\d{2}$"), "%Y-%m-%d"))


def to_iso(raw: str) -> str | None:
    """Chuẩn hoá ngày về ISO; dạng lạ hoặc ngày không có thật -> None (để hỏi lại, không đoán)."""
    for shape, fmt in _DATE_FORMATS:
        if shape.match(raw):
            try:
                return datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md). """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.search(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), list(b["bbox"])
        d = _DATE.search(b["text"])
        if d and out["delivered_date"] is None:
            value = to_iso(d.group(1).rstrip(".,;"))
            if value is None:
                continue                         # ngày nhoè / sai dạng: không tự điền
            out["delivered_date"], out["date_bbox"] = value, list(b["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
