import json

import re
from collections import Counter

from dataclasses import asdict, dataclass
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

DATA_DIR = Path("data")
OUTPUT = DATA_DIR / "pages.jsonl"


@dataclass
class Page:
    source: str
    page: int
    text: str


def clean(text: str, page_number: int) -> str:
    lines = []
    for line in text.split("\n"):
        line = " ".join(line.split())
        if line and line != str(page_number):
            lines.append(line)
    return "\n".join(lines)


def extract(pdf: Path) -> list[Page]:
    pages = []
    for number, page in enumerate(PdfReader(pdf).pages, start=1):
        text = clean(page.extract_text(), number)
        if text:
            pages.append(Page(pdf.name, number, text))
    return pages


CODE = re.compile(r"SPN|FMI|DTC|\b[PBCU]\d{4}\b")


def line_key(line: str, page_number: int) -> str:
    """Ignore the page number, so '3 All rights' matches '4 All rights'."""
    return re.sub(rf"^{page_number}\s+|\s+{page_number}$", "", line)


def remove_repeated(pages: list[Page], edge: int = 3) -> list[Page]:
    if len(pages) < 3:
        return pages

    counts = Counter()
    for page in pages:
        lines = page.text.split("\n")
        counts.update({line_key(l, page.page) for l in lines[:edge] + lines[-edge:]})

    repeated = {
        key for key, n in counts.items()
        if n > len(pages) / 2 and not CODE.search(key)
    }

    result = []
    for page in pages:
        lines = page.text.split("\n")
        kept = [
            line for i, line in enumerate(lines)
            if not ((i < edge or i >= len(lines) - edge)
                    and line_key(line, page.page) in repeated)
        ]
        if kept:
            result.append(Page(page.source, page.page, "\n".join(kept)))
    return result


def save(pages: list[Page], output: Path) -> None:
    with output.open("w", encoding="utf-8") as out:
        for page in pages:
            out.write(json.dumps(asdict(page)) + "\n")


def main() -> None:
    all_pages = []
    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        try:
            pages = remove_repeated(extract(pdf))
        except PdfReadError as error:
            print(f"Skipped {pdf.name}: {error}")
            continue
        print(f"{pdf.name}: {len(pages)} pages")
        all_pages.extend(pages)
    save(all_pages, OUTPUT)
    print("Total pages saved:", len(all_pages))


if __name__ == "__main__":
    main()