"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

import re
from datetime import date

from logix.world import DATE_PATTERN

TRUSTED_SOURCE = "policy_db"


def _iso(day) -> bool:
    if not isinstance(day, str) or not re.match(DATE_PATTERN, day):
        return False
    try:
        date.fromisoformat(day)
        return True
    except ValueError:
        return False


def _valid_on(p: dict, day: str) -> bool:
    """Có hiệu lực cần HAI mốc: valid_from ≤ ngày ≤ valid_to (valid_to = None là chưa hết) (B3)."""
    vf, vt = p.get("valid_from"), p.get("valid_to")
    return isinstance(vf, str) and vf <= day and (vt is None or day <= vt)


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md).

    Chỉ nguồn policy_db là nguồn sự thật; không phụ thuộc thứ tự danh sách. Nếu nhiều điều khoản
    cùng hiệu lực thì lấy điều khoản bắt đầu muộn nhất (bản mới nhất).
    """
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    if not _iso(day):
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không đúng dạng ISO"}
    live = [p for p in policies if p.get("source") == TRUSTED_SOURCE and _valid_on(p, day)]
    if not live:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    best = max(live, key=lambda p: p["valid_from"])
    return {**best, "abstain": False}
