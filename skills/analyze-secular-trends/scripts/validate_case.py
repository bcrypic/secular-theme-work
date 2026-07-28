#!/usr/bin/env python3
"""Validate secular-trend artifacts and their cross-file references."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


REQUIRED_FILES = (
    "case.json", "events.csv", "sources.csv", "datasets.json", "coverage.json",
    "decision.json", "report_data.json", "report.html",
)
VALID_PHASES = {
    "precondition", "breakout", "validation", "early_warning", "resolution",
    "current_state", "pullback", "adjacent_cycle", "unassigned",
}


def load_json(path: Path, errors: list[str]) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.name}: cannot read valid JSON ({exc})")
        return {}


def load_csv(path: Path, errors: list[str]) -> list[dict[str, str]]:
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))
    except OSError as exc:
        errors.append(f"{path.name}: cannot read CSV ({exc})")
        return []


def required(obj: dict, keys: tuple[str, ...], name: str, errors: list[str]) -> None:
    for key in keys:
        if key not in obj:
            errors.append(f"{name}: missing key '{key}'")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_dir", type=Path)
    parser.add_argument("--allow-draft", action="store_true", help="Downgrade incomplete research gates to warnings")
    args = parser.parse_args()
    root = args.case_dir.resolve()
    errors: list[str] = []
    warnings: list[str] = []

    required_names = REQUIRED_FILES[:-1] if args.allow_draft else REQUIRED_FILES
    for name in required_names:
        if not (root / name).is_file():
            errors.append(f"missing required file: {name}")
    if errors:
        for item in errors:
            print(f"ERROR: {item}")
        return 1

    case = load_json(root / "case.json", errors)
    datasets = load_json(root / "datasets.json", errors)
    coverage = load_json(root / "coverage.json", errors)
    decision = load_json(root / "decision.json", errors)
    report = load_json(root / "report_data.json", errors)
    events = load_csv(root / "events.csv", errors)
    sources = load_csv(root / "sources.csv", errors)

    required(case, ("schema_version", "case_id", "title", "case_type", "boundary", "anchor",
                    "benchmark", "price_method", "hypotheses", "breakout", "current_phase"),
             "case.json", errors)
    required(coverage, ("search_passes", "matrix", "contradiction_search_complete",
                        "root_source_backfill_complete", "consecutive_zero_material_passes",
                        "remaining_gaps"), "coverage.json", errors)
    required(decision, ("as_of", "current_phase", "continuation_or_resolution_question",
                        "validated_event_ids", "warning_event_ids", "contradictory_event_ids",
                        "what_is_fact", "what_is_inference", "what_is_unproven",
                        "next_validations", "counter_conditions", "what_would_change_conclusion"),
             "decision.json", errors)
    required(report, ("title", "as_of", "executive_thesis", "current_judgment", "snapshot",
                      "causal_spine", "mechanism_audit", "decision_card", "chart",
                      "key_event_ids", "source_ids", "limitations"), "report_data.json", errors)

    event_ids = {row.get("event_id", "") for row in events if row.get("event_id")}
    retained = {row.get("event_id", "") for row in events if row.get("inclusion_status") == "retained"}
    source_ids = {row.get("source_id", "") for row in sources if row.get("source_id")}
    duplicates = len(event_ids) != len([row for row in events if row.get("event_id")])
    if duplicates:
        errors.append("events.csv: duplicate event IDs")
    if len(source_ids) != len([row for row in sources if row.get("source_id")]):
        errors.append("sources.csv: duplicate source IDs")

    for row in events:
        event_id = row.get("event_id") or "<blank>"
        if row.get("phase") not in VALID_PHASES:
            errors.append(f"{event_id}: invalid phase '{row.get('phase')}'")
        if row.get("inclusion_status") == "retained":
            if not row.get("source_ids"):
                errors.append(f"{event_id}: retained event has no source")
            if not row.get("event_date") or not row.get("release_date"):
                errors.append(f"{event_id}: retained event needs event and release dates")
            if not row.get("hard_evidence"):
                errors.append(f"{event_id}: retained event has no hard evidence")
            if not row.get("mechanism"):
                errors.append(f"{event_id}: retained event has no mechanism")
            if not row.get("what_it_establishes") or not row.get("what_it_does_not_establish"):
                errors.append(f"{event_id}: retained event needs evidence boundaries")
            if row.get("contemporaneous") not in {"true", "false"}:
                errors.append(f"{event_id}: contemporaneous must be true or false")
            for source_id in filter(None, row.get("source_ids", "").split("|")):
                if source_id not in source_ids:
                    errors.append(f"{event_id}: unknown source ID {source_id}")
        if row.get("inclusion_status") == "excluded" and not row.get("exclusion_reason"):
            errors.append(f"{event_id}: excluded event has no exclusion reason")

    referenced_events = set(report.get("key_event_ids", []))
    referenced_events.update(item.get("event_id", "") for item in report.get("causal_spine", []) if isinstance(item, dict))
    referenced_events.update(report.get("chart", {}).get("annotation_event_ids", []))
    for key in ("validated_event_ids", "warning_event_ids", "contradictory_event_ids"):
        referenced_events.update(decision.get(key, []))
    for event_id in filter(None, referenced_events):
        if event_id not in retained:
            errors.append(f"report/decision references event not retained: {event_id}")

    for source_id in report.get("source_ids", []):
        if source_id not in source_ids:
            errors.append(f"report references unknown source: {source_id}")

    dataset_ids = [item.get("dataset_id") for item in datasets.get("datasets", [])]
    if len(set(filter(None, dataset_ids))) != len(list(filter(None, dataset_ids))):
        errors.append("datasets.json: duplicate dataset IDs")

    research_gates = []
    if not retained:
        research_gates.append("no retained events")
    if not coverage.get("search_passes"):
        research_gates.append("no discovery passes logged")
    if not coverage.get("matrix"):
        research_gates.append("coverage matrix is empty")
    if not coverage.get("contradiction_search_complete"):
        research_gates.append("contradiction search incomplete")
    if not coverage.get("root_source_backfill_complete"):
        research_gates.append("root-source backfill incomplete")
    if coverage.get("consecutive_zero_material_passes", 0) < 2:
        research_gates.append("event saturation not reached (need two zero-material passes)")
    if not report.get("executive_thesis"):
        research_gates.append("executive thesis is blank")
    if not decision.get("what_would_change_conclusion"):
        research_gates.append("decision-changing evidence is blank")
    if not any(row.get("impulse") == "negative" for row in events if row.get("inclusion_status") == "retained"):
        warnings.append("no retained negative/counter event; confirm the contradiction pass found none material")
    if case.get("case_type") == "live" and not case.get("continuation_question"):
        research_gates.append("live case has no continuation question")
    if case.get("case_type") == "completed":
        resolution = case.get("resolution", {})
        if not all(resolution.get(key) for key in ("event_id", "broken_relationship", "earliest_warning_event_id")):
            research_gates.append("completed case resolution is incomplete")
    if not case.get("boundary", {}).get("start") or not case.get("boundary", {}).get("rationale"):
        research_gates.append("case boundary is not fully defined")
    if not case.get("anchor", {}).get("symbol") or not case.get("benchmark", {}).get("symbol"):
        research_gates.append("anchor or benchmark is not defined")
    if not case.get("price_method", {}).get("confirmation_rule"):
        research_gates.append("price-confirmation rule is blank")

    target = warnings if args.allow_draft else errors
    target.extend(research_gates)
    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")
    if errors:
        print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASS: {len(events)} events, {len(retained)} retained, {len(sources)} sources, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
