"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations

LEDGER_WRITER = "system"      # chỉ sự kiện do hệ thống ghi mới là sổ cái


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu.

    "Đã bồi thường hợp lệ" = sự kiện compensation của đúng đơn, của chính khách (memory theo
    customer_id), chưa vô hiệu, và do hệ thống ghi. Khách tự khai "đã nhận tiền" không phải sổ cái.
    """
    events = memory.get(customer_id, [])
    comps = [e for e in events if e.get("type") == "compensation" and order_id is not None
             and e.get("order_id") == order_id and not e.get("invalidated")
             and e.get("by") == LEDGER_WRITER]
    notes = [{"text": e["text"], "by": e["by"], "at": e["at"]} for e in events if e.get("type") == "note"]
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
