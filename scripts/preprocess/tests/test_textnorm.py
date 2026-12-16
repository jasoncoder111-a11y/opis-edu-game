"""CP-07 규칙 1·2 와 CP-04 원문 검색에 쓰는 정규화."""

from scripts.preprocess import textnorm as tn


def test_compact_removes_whitespace_and_applies_nfkc():
    assert tn.compact(" 원전 사고 \n ․고장 ") == "원전사고.고장"
    assert tn.compact("ＡＢＣ　１") == "ABC1"


def test_quote_found_across_layout_spaces_and_line_breaks():
    page = "발 생 호 기 : 한빛 1,2호기\n  2014년 10월 1일(수), 13시   57분"
    assert tn.quote_in_page("발생호기 : 한빛 1,2호기", page)
    assert tn.quote_in_page("1일(수), 13시 57분", page)
    assert not tn.quote_in_page("13시 58분", page)
    assert not tn.quote_in_page("   ", page)


def test_line_break_hyphen_is_removed_only_as_alternative():
    page = "증기발생기 급수 밸브를 수동으로 전-\n환하여"
    assert tn.quote_in_page("수동으로 전환하여", page)
    page2 = "터빈-\n발전기 정지"
    assert tn.quote_in_page("터빈-발전기 정지", page2)
    assert tn.page_variants("하이픈 없음") == ("하이픈없음",)


def test_number_tokens_normalize_leading_zeros_and_thousands():
    assert tn.number_tokens("09시 05분, 2,775 MWth, 83.20 %, 2014.10.01") == ["9", "5", "2775", "83.20", "2014.10.1"]
    assert tn.number_tokens("숫자 없음") == []
    assert tn.number_tokens("0 %") == ["0"]


def test_allowed_numbers_include_parts():
    allowed = tn.allowed_numbers("2014. 10. 1", "2014.10.01 13:57", "1,2호기")
    assert {"2014", "10", "1", "13", "57", "2014.10.1", "2"} <= allowed
