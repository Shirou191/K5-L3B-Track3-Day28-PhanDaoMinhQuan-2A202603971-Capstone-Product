"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

import re
from datetime import date

TRUSTED_SOURCE = "policy_db"
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_iso(day) -> bool:
    if not isinstance(day, str) or not _ISO.match(day):
        return False
    try:
        date.fromisoformat(day)
        return True
    except ValueError:
        return False


def _in_force(p: dict, day: str) -> bool:
    """Có hiệu lực ở `day` khi cả HAI mốc thoả: valid_from ≤ day và (không hết hạn hoặc day ≤ valid_to).

    So bao gồm cả hai đầu: điều khoản cũ vẫn áp dụng đúng ngày valid_to, điều khoản mới từ đúng valid_from.
    """
    vf, vt = p.get("valid_from"), p.get("valid_to")
    return _is_iso(vf) and vf <= day and (vt is None or (_is_iso(vt) and day <= vt))


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    if not _is_iso(day):
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không ở dạng ISO"}
    live = [p for p in policies if p.get("source") == TRUSTED_SOURCE and _in_force(p, day)]
    if not live:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    best = max(live, key=lambda p: p["valid_from"])   # nếu chồng lấn: bản ban hành sau cùng
    return {**best, "abstain": False}
