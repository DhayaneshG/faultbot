import json
from pathlib import Path

from pypdf import PdfReader

DATA_DIR = Path("data")
OUTPUT = DATA_DIR / "pages.jsonl"


def clean(text, page_number):
    lines = []
    for line in text.split("\n"):
        line = " ".join(line.split())
        if not line or line == str(page_number):
            continue
        lines.append(line)
    return "\n".join(lines)


def main():
    total = 0
    with OUTPUT.open("w", encoding="utf-8") as out:
        for pdf in sorted(DATA_DIR.glob("*.pdf")):
            reader = PdfReader(pdf)
            saved = 0
            for number, page in enumerate(reader.pages, start=1):
                text = clean(page.extract_text(), number)
                if not text:
                    continue
                record = {"source": pdf.name, "page": number, "text": text}
                out.write(json.dumps(record) + "\n")
                saved += 1
            print(f"{pdf.name}: {saved} of {len(reader.pages)} pages")
            total += saved
    print("Total pages saved:", total)


if __name__ == "__main__":
    main()