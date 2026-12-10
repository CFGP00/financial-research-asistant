#!/usr/bin/env python3
"""Extract searchable PDF text while preserving page numbers."""

import argparse
import json
from pathlib import Path

from pypdf import PdfReader


def extract_pdf(pdf_path: Path, output_path: Path) -> None:
    reader = PdfReader(pdf_path)

    with output_path.open("w", encoding="utf-8") as output_file:
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            record = {
                "source": pdf_path.name,
                "page": page_number,
                "text": text.strip(),
            }
            output_file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Extracted {len(reader.pages)} pages to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="PDF file to extract")
    parser.add_argument(
        "-o", "--output", type=Path, help="Output JSONL file"
    )
    args = parser.parse_args()

    output_path = args.output or args.pdf.with_suffix(".jsonl")
    extract_pdf(args.pdf, output_path)


if __name__ == "__main__":
    main()