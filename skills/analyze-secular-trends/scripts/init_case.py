#!/usr/bin/env python3
"""Initialize the auditable artifact set for a secular-trend case."""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import UTC, datetime
from pathlib import Path


EVENT_FIELDS = [
    "event_id", "event_date", "release_date", "observation_start", "observation_end",
    "title", "event_family", "event_type", "phase", "impulse", "hard_evidence",
    "units", "denominator", "mechanism", "what_it_establishes",
    "what_it_does_not_establish", "counterevidence", "materiality_tests",
    "source_ids", "contemporaneous", "inclusion_status", "exclusion_reason",
    "price_response_1d", "price_response_10d", "price_response_20d",
    "benchmark_relative_10d", "confidence", "notes",
]

SOURCE_FIELDS = [
    "source_id", "source_tier", "source_type", "publisher", "title", "url_or_path",
    "release_date", "observation_start", "observation_end", "locator", "retrieved_at",
    "root_source", "contemporaneous", "claim_supported", "archive_or_raw_path",
    "quality_notes",
]


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        csv.DictWriter(handle, fieldnames=fields).writeheader()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True, help="Lowercase hyphenated case identifier")
    parser.add_argument("--title", required=True)
    parser.add_argument("--type", choices=("live", "completed"), default="live")
    parser.add_argument("--output", type=Path, default=Path("cases"), help="Parent directory")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        raise SystemExit("--slug must be lowercase hyphen-case")

    case_dir = args.output.resolve() / args.slug
    if case_dir.exists() and any(case_dir.iterdir()):
        raise SystemExit(f"Refusing to overwrite non-empty case directory: {case_dir}")
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "raw").mkdir(exist_ok=True)
    (case_dir / "processed").mkdir(exist_ok=True)
    now = datetime.now(UTC).isoformat()

    case = {
        "schema_version": "1.0",
        "case_id": args.slug,
        "title": args.title,
        "case_type": args.type,
        "archetype": "",
        "status": "research_in_progress",
        "research_start": now[:10],
        "research_cutoff": now[:10],
        "boundary": {"start": "", "end": "", "rationale": ""},
        "anchor": {"symbol": "", "description": "", "exposure": "", "gaps": ""},
        "benchmark": {"symbol": "", "description": ""},
        "price_method": {
            "confirmation_rule": "",
            "response_windows": [1, 10, 20],
            "return_field": "adjusted_close",
        },
        "hypotheses": {
            "structural_driver": "", "bottleneck": "", "monetization": "",
            "reflexive_loop": "", "competing": "", "failure_mode": "",
        },
        "breakout": {"catalyst_event_id": "", "confirmation_date": ""},
        "current_phase": "unassigned",
        "confidence": "low",
        "open_questions": [],
    }
    if args.type == "live":
        case["continuation_question"] = ""
    else:
        case["resolution"] = {
            "event_id": "", "broken_relationship": "", "earliest_warning_event_id": "",
        }

    write_json(case_dir / "case.json", case)
    write_csv(case_dir / "events.csv", EVENT_FIELDS)
    write_csv(case_dir / "sources.csv", SOURCE_FIELDS)
    write_json(case_dir / "datasets.json", {
        "schema_version": "1.0", "generated_at": now, "datasets": [],
    })
    write_json(case_dir / "coverage.json", {
        "schema_version": "1.0", "updated_at": now, "search_passes": [], "matrix": [],
        "contradiction_search_complete": False, "root_source_backfill_complete": False,
        "consecutive_zero_material_passes": 0, "remaining_gaps": [], "confidence_impact": "",
    })
    write_json(case_dir / "decision.json", {
        "schema_version": "1.0", "as_of": now[:10], "current_phase": "unassigned",
        "thesis_state": "research_in_progress", "continuation_or_resolution_question": "",
        "validated_event_ids": [], "warning_event_ids": [], "contradictory_event_ids": [],
        "what_is_fact": [], "what_is_inference": [], "what_is_unproven": [],
        "next_validations": [], "counter_conditions": [], "monitoring_calendar": [],
        "precedent": {"case": "", "broken_relationship": "", "live_analogue": "",
                       "similarities": [], "differences": []},
        "what_would_change_conclusion": "",
    })
    write_json(case_dir / "report_data.json", {
        "schema_version": "1.0", "title": args.title, "subtitle": "",
        "as_of": now[:10], "executive_thesis": "", "current_judgment": "",
        "snapshot": [], "causal_spine": [], "mechanism_audit": [],
        "decision_card": {},
        "chart": {"title": "", "path": "", "methodology": "", "annotation_event_ids": []},
        "key_event_ids": [], "source_ids": [], "limitations": [],
    })
    print(case_dir)


if __name__ == "__main__":
    main()

