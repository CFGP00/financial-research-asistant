#!/usr/bin/env python3
"""Search extracted page JSONL files and display ranked page previews."""

import argparse
import json
import re
import sys
from pathlib import Path


DEFAULT_SOURCES = Path(__file__).resolve().parents[1] / "sources"
STOP_WORDS = set(
    "a an and are as at be by did do does for from how in is it of on or s "
    "that the their to was were what when which who with".split()
)


def terms(text: str) -> set[str]:
    tokens = set()
    for word in re.findall(r"[^\W_]+", text.casefold()):
        if word in STOP_WORDS:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        tokens.add(word)
    return tokens


def retrieve(question: str, sources_dir: Path, top_k: int = 5, *, source: str | None = None) -> list[dict]:
    """Rank pages by the number of distinct question terms in their text."""
    if top_k < 1:
        raise ValueError("top-k must be positive")
    query = terms(question)
    if not query:
        raise ValueError("question must contain at least one searchable term")

    if source is None:
        paths = sorted(sources_dir.glob("*.jsonl"))
    else:
        paths = [sources_dir / Path(source).with_suffix(".jsonl").name]
    if not paths:
        raise ValueError(f"no page JSONL files found in {sources_dir}")

    matches = []
    for path in paths:
        with path.open(encoding="utf-8") as lines:
            for number, line in enumerate(lines, start=1):
                try:
                    page = json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f"{path}:{number}: {error.msg}") from error
                if not (
                    isinstance(page, dict)
                    and isinstance(page.get("text"), str)
                    and isinstance(page.get("source"), str)
                    and type(page.get("page")) is int
                    and page["page"] >= 1
                ):
                    raise ValueError(f"{path}:{number}: expected source, page number, and text")
                if source is not None and page["source"] != source:
                    continue
                score = len(query & terms(page["text"]))
                if score:
                    matches.append((score, page))

    matches.sort(key=lambda hit: (-hit[0], hit[1]["source"], hit[1]["page"]))
    return [page for _, page in matches[:top_k]]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", help="question to search for")
    parser.add_argument("--sources-dir", type=Path, default=DEFAULT_SOURCES,
                        help="directory of extracted page JSONL files (default: sources/)")
    parser.add_argument("-k", "--top-k", type=int, default=5,
                        help="maximum number of pages to return (default: 5)")
    parser.add_argument("--show-text", action="store_true", help="display full page text")
    args = parser.parse_args()
    try:
        pages = retrieve(args.question, args.sources_dir, args.top_k)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if not pages:
        print("No matching pages.", file=sys.stderr)
    for rank, page in enumerate(pages, start=1):
        print(f"{rank}. {page['source']} — page {page['page']}")
        if args.show_text:
            print(page["text"])
        else:
            preview = " ".join(page["text"].split())
            print(f"   {preview[:300]}...")


if __name__ == "__main__":
    main()
