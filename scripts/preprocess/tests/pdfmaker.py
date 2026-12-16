"""테스트용 작은 PDF 만들기(외부 라이브러리 없이 손으로 쓴 PDF 1.4).

한글을 담으려고 Type0(Identity-H) 글꼴 + ToUnicode CMap 을 쓴다. 글꼴 파일은 넣지 않는다(화면 표시용이 아니라
pdftotext·pypdf 가 텍스트를 뽑을 수 있으면 충분하다). 빈 문자열 쪽은 글자가 없는 쪽(스캔본 흉내)이 된다.
"""

from __future__ import annotations

# ToUnicode 범위: 기본 라틴(0000–00FF), 한글 음절(AC00–D7FF), 일반 문장부호(2000–20FF)
_RANGES = [0x00, 0x20] + list(range(0xAC, 0xD8))


def _cmap() -> bytes:
    lines = [
        "/CIDInit /ProcSet findresource begin",
        "12 dict begin",
        "begincmap",
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
        "/CMapName /Adobe-Identity-UCS def",
        "/CMapType 2 def",
        "1 begincodespacerange",
        "<0000> <FFFF>",
        "endcodespacerange",
        f"{len(_RANGES)} beginbfrange",
    ]
    for hi in _RANGES:
        lines.append(f"<{hi << 8:04X}> <{(hi << 8) | 0xFF:04X}> <{hi << 8:04X}>")
    lines += ["endbfrange", "endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end"]
    return "\n".join(lines).encode("ascii")


def make_pdf(pages: list[str]) -> bytes:
    """쪽별 문자열 목록 → PDF 바이트. 줄바꿈(\\n)은 다음 줄로 쓴다."""
    objs: list[bytes] = [b"", b""]  # 1 Catalog, 2 Pages (마지막에 채움)

    def add(body: bytes) -> int:
        objs.append(body)
        return len(objs)

    def stream(data: bytes) -> bytes:
        return b"<< /Length %d >>\nstream\n" % len(data) + data + b"\nendstream"

    to_unicode = add(stream(_cmap()))
    descriptor = add(
        b"<< /Type /FontDescriptor /FontName /FixtureFont /Flags 4 /FontBBox [0 0 1000 1000] /ItalicAngle 0 "
        b"/Ascent 880 /Descent -120 /CapHeight 700 /StemV 80 >>"
    )
    cid_font = add(
        b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /FixtureFont /CIDSystemInfo << /Registry (Adobe) "
        b"/Ordering (Identity) /Supplement 0 >> /FontDescriptor %d 0 R /DW 1000 /CIDToGIDMap /Identity >>" % descriptor
    )
    font = add(
        b"<< /Type /Font /Subtype /Type0 /BaseFont /FixtureFont /Encoding /Identity-H /DescendantFonts [%d 0 R] "
        b"/ToUnicode %d 0 R >>" % (cid_font, to_unicode)
    )
    kids = []
    for text in pages:
        ops = []
        y = 800
        for line in text.split("\n") if text else []:
            code = "".join(f"{ord(ch):04X}" for ch in line)
            ops.append(f"BT /F1 10 Tf 40 {y} Td <{code}> Tj ET")
            y -= 14
        content = add(stream("\n".join(ops).encode("ascii")))
        kids.append(
            add(
                b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 %d 0 R >> >> "
                b"/Contents %d 0 R >>" % (font, content)
            )
        )
    objs[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objs[1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % k for k in kids), len(kids))
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    return bytes(out)
