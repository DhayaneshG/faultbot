import json

import pytest
from pypdf.errors import PdfReadError

from ingest import Page, clean, extract, save

from ingest import Page, clean, extract, remove_repeated, save

def test_empty_text():
    assert clean("", 1) == ""


def test_extra_spaces_and_blank_lines():
    assert clean("SA    -     11\n \n\nFMI  -  3", 1) == "SA - 11\nFMI - 3"


def test_lone_page_number_is_removed():
    assert clean("10\n628 Program Memory", 10) == "628 Program Memory"


def test_line_starting_with_page_number_is_kept():
    assert clean("10 Fuel Pressure", 10) == "10 Fuel Pressure"


def test_bad_file_raises(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"this is not a pdf")
    with pytest.raises(PdfReadError):
        extract(bad)


def test_save_writes_one_json_line_per_page(tmp_path):
    output = tmp_path / "pages.jsonl"
    save([Page("a.pdf", 1, "x"), Page("a.pdf", 2, "y")], output)
    lines = output.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[1]) == {"source": "a.pdf", "page": 2, "text": "y"}


def test_repeated_header_and_footer_are_removed():
    pages = [
        Page("a.pdf", n, f"Service Manual\n{body}\n{n} All rights reserved")
        for n, body in enumerate(["alpha", "beta", "gamma"], start=1)
    ]
    assert [p.text for p in remove_repeated(pages)] == ["alpha", "beta", "gamma"]


def test_repeated_fault_code_header_is_kept():
    pages = [Page("a.pdf", n, f"SPN 4364/FMI 17\nstep {n}") for n in (1, 2, 3)]
    assert remove_repeated(pages)[0].text.startswith("SPN 4364/FMI 17")