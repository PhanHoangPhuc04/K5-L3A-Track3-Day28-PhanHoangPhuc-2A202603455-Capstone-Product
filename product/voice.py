"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm hay gặp. "không" KHÔNG nằm ở đây: trong mã đơn đọc bằng lời, "không" là số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_mentions(transcript: str) -> list[tuple[int, str | None, str]]:
    """Mỗi lần khách đọc "đê hát ..." -> (vị trí, mã nếu đủ 3 chữ số hoặc None, đoạn bằng chứng)."""
    out = []
    for m in _SPOKEN.finditer(transcript):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(transcript, m.end()):
            w = tok.group(0).lower()
            if w in WORD2DIGIT:
                digits.append(WORD2DIGIT[w])
                end = tok.end()
            elif w in FILLERS:
                continue
            else:
                break
            if len(digits) == 3:
                break
        oid = "DH-" + "".join(digits) if len(digits) == 3 else None   # đọc dở -> không tự đoán
        out.append((m.start(), oid, transcript[m.start():end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể tự sửa mã trong cùng cuộc gọi: lấy lần nhắc mã SAU CÙNG. Lần nhắc sau cùng mà
    đọc dở (chưa đủ 3 chữ số) thì không đoán, trả order_id = None để hỏi lại.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    mentions = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    mentions += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_mentions(transcript)]
    if not mentions:
        return out
    _, oid, ev, conf = max(mentions, key=lambda x: x[0])
    if oid is None:
        return out
    if len({m[1] for m in mentions if m[1]}) > 1:
        conf = round(conf - 0.1, 2)              # khách đã đổi mã giữa chừng: kém chắc hơn một chút
    out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out
