"""원문 대조용 텍스트 정규화(CP-04 원문 검색, CP-07 인용 확인, docs/3-architecture.md 5.3절 규칙 1·2).

- 인용 대조: NFKC 정규화 → 공백(줄바꿈 포함) 제거. 줄 끝 하이픈으로 끊긴 낱말은 하이픈을 뺀 형태도 함께 본다
- 숫자 대조: 숫자 덩어리(쉼표 천 단위·소수점 포함)와 그 조각을 앞자리 0 없이 비교한다
원문 글자는 바꾸지 않는다. 여기서 만든 문자열은 비교에만 쓴다.
"""

from __future__ import annotations

import re
import unicodedata

_WS = re.compile(r"\s+")
_LINEBREAK_HYPHEN = re.compile(r"[-‐‑]\s*\n\s*")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
_THOUSANDS = re.compile(r"^\d{1,3}(?:,\d{3})+$")


def compact(text: str) -> str:
    """NFKC + 공백 제거."""
    return _WS.sub("", unicodedata.normalize("NFKC", text))


def page_variants(page_text: str) -> tuple[str, ...]:
    """쪽 텍스트의 대조용 형태들: (공백만 제거, 줄 끝 하이픈까지 제거). 같으면 하나만."""
    nfkc = unicodedata.normalize("NFKC", page_text)
    plain = _WS.sub("", nfkc)
    dehyphen = _WS.sub("", _LINEBREAK_HYPHEN.sub("", nfkc))
    return (plain,) if plain == dehyphen else (plain, dehyphen)


def quote_in_page(quote: str, page_text: str) -> bool:
    """정규화한 인용이 정규화한 쪽 텍스트에 부분 문자열로 있으면 True(규칙 1)."""
    q = compact(quote)
    return bool(q) and any(q in v for v in page_variants(page_text))


def _strip_zeros(part: str) -> str:
    return part.lstrip("0") or "0"


def number_tokens(text: str) -> list[str]:
    """문장에 나온 숫자 덩어리(정규화). '2,775' → '2775', '83.20' → '83.20', '09' → '9', '2014.10.1' → '2014.10.1'."""
    out = []
    for m in _NUMBER.finditer(unicodedata.normalize("NFKC", text)):
        raw = m.group(0)
        if _THOUSANDS.match(raw):
            out.append(_strip_zeros(raw.replace(",", "")))
            continue
        parts = re.split(r"([.,])", raw)
        out.append("".join(_strip_zeros(p) if p not in (".", ",") else p for p in parts))
    return out


def allowed_numbers(*texts: str) -> set[str]:
    """근거 쪽 숫자 집합: 덩어리 그대로 + 쉼표·점으로 나눈 조각(예: '2014.10.1' → 2014, 10, 1)."""
    found: set[str] = set()
    for text in texts:
        for tok in number_tokens(text):
            found.add(tok)
            found.update(_strip_zeros(p) for p in re.split(r"[.,]", tok) if p)
    return found
