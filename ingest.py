import json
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


def save(pages: list[Page], output: Path) -> None:
    with output.open("w", encoding="utf-8") as out:
        for page in pages:
            out.write(json.dumps(asdict(page)) + "\n")


def main() -> None:
    all_pages = []
    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        try:
            pages = extract(pdf)
        except PdfReadError as error:
            print(f"Skipped {pdf.name}: {error}")
            continue
        print(f"{pdf.name}: {len(pages)} pages")
        all_pages.extend(pages)
    save(all_pages, OUTPUT)
    print("Total pages saved:", len(all_pages))


if __name__ == "__main__":
    main()