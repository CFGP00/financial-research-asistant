"""Check whether retrieval finds each answerable case's expected PDF page."""

import json
from pathlib import Path

from retrieve import DEFAULT_SOURCES, retrieve


def main() -> None:
    cases_path = Path(__file__).resolve().parents[1] / "eval" / "questions.jsonl"
    hits = total = 0
    top_k = 5
    with cases_path.open(encoding="utf-8") as cases:
        for line in cases:
            case = json.loads(line)
            if case.get("should_abstain") is True:
                continue

            source = case["source"]
            expected_page = case["expected_page"]
            pages = retrieve(case["question"], DEFAULT_SOURCES, top_k=top_k, source=source)
            hit = any(p["source"] == source and p["page"] == expected_page for p in pages)
            total += 1
            hits += int(hit)
            print(f"{case['id']} {'HIT' if hit else 'MISS'} — {source}, page {expected_page}")

    print(f"{hits}/{total} expected pages found in top {top_k}")


if __name__ == "__main__":
    main()
