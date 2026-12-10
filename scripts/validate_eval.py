#!/usr/bin/env python3
"""Validate the evaluation questions JSONL file."""

import argparse
import json
from pathlib import Path


REQUIRED_FIELDS = {
    "id",
    "question",
    "expected_answer",
    "source",
    "evidence_hint",
}


def validate_jsonl(path: Path) -> list[str]:
    """Return validation errors found in a JSONL file."""
    errors: list[str] = []
    seen_ids: dict[str, int] = {}

    with path.open(encoding="utf-8") as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line:
                errors.append(f"Line {line_number}: empty line")
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                errors.append(
                    f"Line {line_number}: invalid JSON ({error.msg} at column {error.colno})"
                )
                continue

            if not isinstance(record, dict):
                errors.append(f"Line {line_number}: expected a JSON object")
                continue

            missing_fields = REQUIRED_FIELDS - record.keys()
            if missing_fields:
                missing = ", ".join(sorted(missing_fields))
                errors.append(f"Line {line_number}: missing required fields: {missing}")

            should_abstain = record.get("should_abstain", False)
            if not isinstance(should_abstain, bool):
                errors.append(f"Line {line_number}: should_abstain must be a boolean")
            elif should_abstain:
                for field in ("expected_answer", "source"):
                    if field in record and record[field] is not None:
                        errors.append(
                            f"Line {line_number}: {field} must be null when "
                            "should_abstain is true"
                        )
            else:
                for field in ("expected_answer", "source", "evidence_hint"):
                    if field not in record:
                        continue
                    value = record.get(field)
                    if not isinstance(value, str) or not value.strip():
                        errors.append(
                            f"Line {line_number}: {field} must be a non-empty string "
                            "when should_abstain is absent or false"
                        )

            record_id = record.get("id")
            if not isinstance(record_id, str) or not record_id.strip():
                errors.append(f"Line {line_number}: id must be a non-empty string")
                continue

            if record_id in seen_ids:
                first_line = seen_ids[record_id]
                errors.append(
                    f"Line {line_number}: duplicate id {record_id!r} "
                    f"(first used on line {first_line})"
                )
            else:
                seen_ids[record_id] = line_number

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=Path("eval/questions.jsonl"),
        help="JSONL file to validate (default: eval/questions.jsonl)",
    )
    args = parser.parse_args()

    try:
        errors = validate_jsonl(args.path)
    except OSError as error:
        print(f"Could not read {args.path}: {error}")
        return 1

    if errors:
        print(f"Validation failed with {len(errors)} error(s):")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Valid JSONL: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
