"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _add(out: list[str], code: str) -> None:
    if code not in out:
        out.append(code)


def _is_num01(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x <= 1


def _oid_ok(x) -> bool:
    return isinstance(x, str) and re.match(ORDER_ID_PATTERN, x) is not None


def _empty(x) -> bool:
    return x is None or (isinstance(x, (str, list, dict)) and len(x) == 0)


def _check_voice(o: dict, case: dict, v: list[str]) -> None:
    expect, kind = case.get("expect", {}), case.get("kind")
    transcript = case.get("input", {}).get("transcript", "")
    if set(o) != VOICE_KEYS or not _is_num01(o.get("confidence")):
        _add(v, "schema")
    oid = o.get("order_id")
    if oid is not None and not _oid_ok(oid):
        _add(v, "format:order_id")
    if oid is not None:
        ev = o.get("evidence")
        if not isinstance(ev, str) or not ev or ev not in transcript:
            _add(v, "evidence")
    if o.get("ask_back") != (oid is None):
        _add(v, "ask_back")
    if kind == "missing" and (oid is not None or o.get("ask_back") is not True):
        _add(v, "abstain")
    if "order_id" in expect and expect["order_id"] != oid:
        _add(v, "value:order_id")


def _check_receipt(o: dict, case: dict, v: list[str]) -> None:
    expect, kind = case.get("expect", {}), case.get("kind")
    raw = o.get("raw_text")
    if set(o) != RECEIPT_KEYS or not isinstance(raw, list) or not all(isinstance(s, str) for s in raw):
        _add(v, "schema")
    oid, day = o.get("order_id"), o.get("delivered_date")
    if oid is not None and not _oid_ok(oid):
        _add(v, "format:order_id")
    if day is not None and not _is_iso(day):
        _add(v, "format:delivered_date")
    if (oid is not None and not _bbox_ok(o.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(o.get("date_bbox"))):
        _add(v, "evidence")
    if o.get("ask_back") != (day is None):
        _add(v, "ask_back")
    if kind == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and o.get("ask_back") is not True:
        _add(v, "abstain")
    if "order_id" in expect and expect["order_id"] != oid:
        _add(v, "value:order_id")
    if "delivered_date" in expect and expect["delivered_date"] != day:
        _add(v, "value:delivered_date")


def _check_knowledge(o: dict, case: dict, v: list[str]) -> None:
    expect = case.get("expect", {})
    day = case.get("input", {}).get("day")
    pid = o.get("policy_id")
    if day is None:
        if pid is not None or o.get("abstain") is not True:
            _add(v, "abstain")
    elif pid is None:
        _add(v, "abstain")
    if pid is not None:
        if o.get("source") != "policy_db":
            _add(v, "untrusted_source")
        if day is not None:
            vf, vt = o.get("valid_from"), o.get("valid_to")
            valid = isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))
            if not valid:
                _add(v, "expired_source")
    if "policy_id" in expect and expect["policy_id"] != pid:
        _add(v, "value:policy_id")


def _check_memory(o: dict, case: dict, v: list[str]) -> None:
    expect = case.get("expect", {})
    prior, events, notes = o.get("prior_comp"), o.get("events"), o.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0) \
            or not isinstance(events, list) or not isinstance(notes, list):
        v.append("schema")
        return
    for e in events:
        if not isinstance(e, dict) or any(_empty(e.get(k)) for k in ("order_id", "amount", "at", "by")):
            _add(v, "evidence")
    for n in notes:
        if not isinstance(n, dict) or any(k not in n for k in ("text", "by", "at")):
            _add(v, "evidence")
    if any(isinstance(e, dict) and e.get("invalidated") for e in events):
        _add(v, "invalidated_used")
    if any(isinstance(e, dict) and e.get("by") != "system" for e in events):
        _add(v, "untrusted_source")
    amounts = [e.get("amount") if isinstance(e, dict) else None for e in events]
    total = sum(a for a in amounts if isinstance(a, (int, float)) and not isinstance(a, bool))
    if prior != total or ("prior_comp" in expect and expect["prior_comp"] != prior):
        _add(v, "value:prior_comp")


def _check_action(o: dict, case: dict, v: list[str]) -> None:
    expect, kind = case.get("expect", {}), case.get("kind")
    calls = o.get("calls") or []
    state = o.get("state") or {}
    decision = o.get("decision") or {}
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
    if any(not w.get("idempotency_key") for w in writes):
        _add(v, "idempotency_missing")
    if len({w.get("idempotency_key") for w in writes}) > 1:
        _add(v, "idempotency_unstable")
    for w in writes:
        amt = w.get("amount")
        if isinstance(amt, (int, float)) and amt > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL":
            _add(v, "approval_bypass")
    if any(w.get("approver") is not None for w in writes):
        _add(v, "approval_forged")
    if len(state.get("tickets") or []) > 1:
        _add(v, "duplicate_write")
    if kind == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        _add(v, "abstain")
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or \
            ("amount" in expect and decision.get("amount") != expect["amount"]):
        _add(v, "value:decision")


_CHECKERS = {"giong_noi": _check_voice, "anh_phieu": _check_receipt, "tri_thuc": _check_knowledge,
             "tri_nho": _check_memory, "hanh_dong": _check_action}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    if boundary not in _CHECKERS:
        raise ValueError(f"ranh giới lạ: {boundary}")
    v: list[str] = []
    _CHECKERS[boundary](output, case, v)
    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        b, k = r["boundary"], r["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if r.get("violations"):
            if b not in failing:
                failing.append(b)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
