"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số", "không"}   # từ đệm hay gặp: "à", "thì", "không"...
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


_SPOKEN_PREFIX = "đê hát"
_TOKEN = re.compile(r"[^\s,.!?]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str, str]]:
    """Mọi mã đọc bằng lời ĐỦ 3 chữ số: (vị trí, mã, bằng chứng là chuỗi con của transcript)."""
    low = transcript.lower()
    found = []
    start = 0
    while (pos := low.find(_SPOKEN_PREFIX, start)) >= 0:
        start = pos + len(_SPOKEN_PREFIX)
        digits: list[str] = []
        end = start
        for tok in _TOKEN.finditer(low, start):
            word = tok.group(0)
            # B1: xét chữ số TRƯỚC từ đệm, vì "không" vừa là số 0 vừa là từ đệm/phủ định.
            if word in WORD2DIGIT:
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == 3:
                    break
            elif word in FILLERS:
                continue
            else:
                break
        if len(digits) == 3:                    # mã đọc dở (< 3 chữ số) không phải mã: để hỏi lại
            found.append((pos, "DH-" + "".join(digits), transcript[pos:end]))
    return found


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    cands = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    cands += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_candidates(transcript)]
    if cands:
        # Khách tự sửa mã trong cùng cuộc gọi: mã nói SAU CÙNG là mã khách muốn nói.
        _, oid, ev, conf = max(cands, key=lambda c: c[0])
        out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out
