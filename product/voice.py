"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm chỉ được bỏ qua khi KHÔNG phải chữ số. "không" là số 0 khi đứng trong dãy số (B1),
# nên nó không nằm ở đây.
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
DIGITS_NEEDED = 3
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_HEAD = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str, str]]:
    """Mọi mã đọc bằng lời ĐỦ 3 chữ số: (vị trí, mã, đoạn transcript làm bằng chứng).

    Mã đọc dở (thiếu chữ số) không thành ứng viên: thà hỏi lại còn hơn tự điền.
    """
    out = []
    for head in _SPOKEN_HEAD.finditer(transcript):
        digits: list[str] = []
        end = head.end()
        for tok in _TOKEN.finditer(transcript, head.end()):
            word = tok.group(0).lower()
            if word in WORD2DIGIT:              # kiểm chữ số TRƯỚC từ đệm
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == DIGITS_NEEDED:
                    break
            elif word in FILLERS:
                continue
            else:
                break
        if len(digits) == DIGITS_NEEDED:
            out.append((head.start(), "DH-" + "".join(digits), transcript[head.start():end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể nói nhầm rồi tự sửa trong cùng câu ("đơn DH-123, à nhầm, DH-321"):
    mã nhắc SAU CÙNG là mã khách muốn nói.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    cands = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    cands += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_candidates(transcript)]
    if not cands:
        return out
    _, oid, evidence, conf = max(cands, key=lambda c: c[0])
    if len({c[1] for c in cands}) > 1:
        conf = min(conf, 0.7)                   # có tự sửa: vẫn lấy mã sau cùng, nhưng bớt chắc
    out.update(order_id=oid, confidence=conf, evidence=evidence, ask_back=False)
    return out
