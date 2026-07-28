#!/usr/bin/env python3
"""Render a standalone HTML report from secular-trend case artifacts."""

from __future__ import annotations

import argparse
import base64
import csv
import html
import json
import mimetypes
from datetime import UTC, datetime
from pathlib import Path


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def esc(value: object) -> str:
    return html.escape(str(value or ""))


def display_value(value: object) -> str:
    """Make machine-readable enum values legible in the rendered summary."""
    if not isinstance(value, str):
        return str(value or "")
    return value.replace("_", " ")


def pills(values: list[str], css_class: str = "pill") -> str:
    return "".join(f'<span class="{css_class}">{esc(value)}</span>' for value in values)


def list_html(values: list[object], empty: str = "Not yet established") -> str:
    if not values:
        return f'<p class="empty">{esc(empty)}</p>'
    items = []
    for value in values:
        if isinstance(value, dict):
            text = value.get("condition") or value.get("observable") or value.get("item") or json.dumps(value)
            detail = value.get("interpretation") or value.get("expected_date/release") or value.get("timing") or ""
            items.append(f"<li><strong>{esc(text)}</strong>{f'<br><span>{esc(detail)}</span>' if detail else ''}</li>")
        else:
            items.append(f"<li>{esc(value)}</li>")
    return f"<ul>{''.join(items)}</ul>"


def embedded_image(case_dir: Path, chart: dict) -> str:
    raw = chart.get("path", "")
    if not raw:
        return '<div class="chart-placeholder">Add the annotated anchor-versus-benchmark chart here.</div>'
    path = (case_dir / raw).resolve()
    try:
        path.relative_to(case_dir.resolve())
    except ValueError:
        return '<div class="chart-placeholder">Chart path must remain inside the case directory.</div>'
    if not path.is_file():
        return f'<div class="chart-placeholder">Chart not found: {esc(raw)}</div>'
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    if mime == "image/svg+xml":
        return path.read_text(encoding="utf-8")
    if mime.startswith("image/"):
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'<img src="data:{mime};base64,{data}" alt="{esc(chart.get("title", "Cycle chart"))}">'
    return f'<div class="chart-placeholder">Unsupported chart type: {esc(mime)}</div>'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_dir", type=Path)
    parser.add_argument("--output", type=Path, help="Defaults to CASE_DIR/report.html")
    args = parser.parse_args()
    root = args.case_dir.resolve()
    output = args.output.resolve() if args.output else root / "report.html"

    case = read_json(root / "case.json")
    report = read_json(root / "report_data.json")
    decision = read_json(root / "decision.json")
    coverage = read_json(root / "coverage.json")
    datasets = read_json(root / "datasets.json").get("datasets", [])
    events = read_csv(root / "events.csv")
    sources = read_csv(root / "sources.csv")
    retained = [row for row in events if row.get("inclusion_status") == "retained"]
    event_map = {row.get("event_id"): row for row in retained}

    snapshot = list(report.get("snapshot", []))
    defaults = [
        ("Status", case.get("status")), ("Phase", case.get("current_phase")),
        ("Anchor", case.get("anchor", {}).get("symbol")),
        ("Benchmark", case.get("benchmark", {}).get("symbol")),
        ("Research cutoff", case.get("research_cutoff")), ("Confidence", case.get("confidence")),
    ]
    existing = {item.get("label") for item in snapshot if isinstance(item, dict)}
    snapshot.extend({"label": label, "value": value} for label, value in defaults if label not in existing)
    snapshot_html = "".join(
        f'<div class="metric"><span>{esc(item.get("label"))}</span><strong>{esc(display_value(item.get("value")))}</strong></div>'
        for item in snapshot if isinstance(item, dict)
    )

    spine_html = ""
    for item in report.get("causal_spine", []):
        if not isinstance(item, dict):
            continue
        event = event_map.get(item.get("event_id"), {})
        spine_html += (
            f'<article class="spine {esc(event.get("impulse", "mixed"))}">'
            f'<div><span>{esc(item.get("event_id"))}</span><small>{esc(event.get("event_date"))}</small></div>'
            f'<h3>{esc(event.get("phase", "unassigned").replace("_", " "))}</h3>'
            f'<strong>{esc(event.get("title"))}</strong><p>{esc(item.get("implication"))}</p></article>'
        )
    if not spine_html:
        spine_html = '<p class="empty">Causal spine not yet populated.</p>'

    mechanism_rows = "".join(
        f'<tr><td><strong>{esc(row.get("layer"))}</strong></td><td>{esc(row.get("evidence"))}</td>'
        f'<td>{esc(row.get("establishes"))}</td><td>{esc(row.get("does_not_establish"))}</td></tr>'
        for row in report.get("mechanism_audit", []) if isinstance(row, dict)
    ) or '<tr><td colspan="4" class="empty">Mechanism audit not yet populated.</td></tr>'

    phase_order = ["precondition", "breakout", "validation", "early_warning", "current_state"]
    phase_sections = []
    for phase in phase_order:
        rows = [row for row in retained if row.get("phase") == phase]
        if not rows:
            continue
        cards = "".join(
            f'<article class="phase-card {esc(row.get("impulse", "mixed"))}">'
            f'<div><strong>{esc(row.get("event_id"))}</strong><span>{esc(row.get("event_date"))}</span></div>'
            f'<h3>{esc(row.get("title"))}</h3><p>{esc(row.get("hard_evidence"))}</p>'
            f'<p class="muted"><strong>Why it matters:</strong> {esc(row.get("mechanism"))}</p></article>'
            for row in rows
        )
        phase_sections.append(
            f'<section class="phase-block"><h3>{esc(phase.replace("_", " "))}</h3>'
            f'<div class="phase-grid">{cards}</div></section>'
        )
    phase_html = "".join(phase_sections) or '<p class="empty">Phase evidence not yet populated.</p>'

    pullbacks = [row for row in retained if row.get("phase") == "pullback"]
    pullback_rows = "".join(
        f'<tr><td><strong>{esc(row.get("event_id"))}</strong><br>{esc(row.get("event_date"))}</td>'
        f'<td>{esc(row.get("hard_evidence"))}</td><td>{esc(row.get("notes"))}</td>'
        f'<td>{esc(row.get("mechanism"))}</td><td>{esc(row.get("counterevidence"))}</td></tr>'
        for row in pullbacks
    ) or '<tr><td colspan="5" class="empty">No retained pullbacks.</td></tr>'

    event_rows = "".join(
        f'<tr id="{esc(row.get("event_id"))}"><td><strong>{esc(row.get("event_id"))}</strong><br>{esc(row.get("event_date"))}</td>'
        f'<td>{pills([row.get("phase", ""), row.get("impulse", "")])}</td>'
        f'<td><strong>{esc(row.get("title"))}</strong><br>{esc(row.get("hard_evidence"))}</td>'
        f'<td>{esc(row.get("mechanism"))}<br><span class="muted">Does not establish: {esc(row.get("what_it_does_not_establish"))}</span></td>'
        f'<td>{esc(row.get("source_ids"))}</td><td>{esc(row.get("benchmark_relative_10d"))}</td></tr>'
        for row in retained
    ) or '<tr><td colspan="6" class="empty">No retained events.</td></tr>'

    source_rows = "".join(
        f'<tr id="{esc(row.get("source_id"))}"><td><strong>{esc(row.get("source_id"))}</strong><br>Tier {esc(row.get("source_tier"))}</td>'
        f'<td>{esc(row.get("publisher"))}<br><strong>{esc(row.get("title"))}</strong></td>'
        f'<td>{esc(row.get("release_date"))}<br><span class="muted">Obs: {esc(row.get("observation_start"))}–{esc(row.get("observation_end"))}</span></td>'
        f'<td>{esc(row.get("locator"))}</td><td><a href="{esc(row.get("url_or_path"))}">Open source</a></td></tr>'
        for row in sources
    ) or '<tr><td colspan="5" class="empty">No sources recorded.</td></tr>'

    matrix = coverage.get("matrix", [])
    matrix_rows = "".join(
        f'<tr><td>{esc(row.get("time_segment"))}</td><td>{esc(row.get("source_family"))}</td>'
        f'<td>{pills([row.get("status", "")])}</td><td>{esc(row.get("notes"))}</td></tr>'
        for row in matrix if isinstance(row, dict)
    ) or '<tr><td colspan="4" class="empty">Coverage matrix not yet populated.</td></tr>'

    precedent = decision.get("precedent", {})
    precedent_html = ""
    if precedent.get("case"):
        precedent_html = (
            f'<h2>Precedent Translation</h2><table><tbody><tr><th>Precedent</th><td>{esc(precedent.get("case"))}</td></tr>'
            f'<tr><th>Relationship that broke</th><td>{esc(precedent.get("broken_relationship"))}</td></tr>'
            f'<tr><th>Live analogue</th><td>{esc(precedent.get("live_analogue"))}</td></tr>'
            f'<tr><th>Similarities</th><td>{list_html(precedent.get("similarities", []))}</td></tr>'
            f'<tr><th>Material differences</th><td>{list_html(precedent.get("differences", []))}</td></tr></tbody></table>'
        )
    chart = report.get("chart", {})
    chart_html = embedded_image(root, chart)
    artifact_links = "".join(
        f'<a href="{name}">{name}</a>' for name in (
            "case.json", "events.csv", "sources.csv", "datasets.json", "coverage.json",
            "decision.json", "report_data.json",
        )
    )
    dataset_summary = f"{len(datasets)} tracked dataset(s)"
    completed = coverage.get("consecutive_zero_material_passes", 0) >= 2

    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(report.get("title") or case.get("title"))} | Secular Trend Analysis</title>
<style>
:root{{--ink:#17212b;--muted:#657482;--line:#dbe2e7;--paper:#fff;--ground:#f3f6f7;--blue:#1769aa;--green:#237052;--amber:#b96a16;--red:#a83a3a}}*{{box-sizing:border-box}}body{{margin:0;background:var(--ground);color:var(--ink);font:15px/1.55 Arial,sans-serif}}main{{max-width:1180px;margin:auto;background:var(--paper);padding:44px 54px 64px}}header{{border-bottom:4px solid var(--blue);padding-bottom:22px}}.eyebrow{{color:var(--blue);font-size:12px;font-weight:700;letter-spacing:.1em;text-transform:uppercase}}h1{{font-size:40px;line-height:1.08;margin:6px 0}}h2{{font-size:23px;margin:38px 0 12px;padding-top:8px;border-top:1px solid var(--line)}}h3{{font-size:12px;text-transform:uppercase;color:var(--muted);margin:6px 0}}p{{margin:7px 0 12px}}.subtitle,.muted,.empty{{color:var(--muted)}}.lead{{font-size:18px;max-width:920px}}.judgment{{border-left:4px solid var(--amber);background:#fff7ec;padding:14px 17px}}.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.metric{{border-top:3px solid var(--green);background:#f4f8f6;padding:11px 13px;min-height:78px;min-width:0}}.metric span{{display:block;color:var(--muted);font-size:11px;text-transform:uppercase}}.metric strong{{display:block;margin-top:5px}}.spine-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:8px}}.spine{{border:1px solid var(--line);padding:12px;border-top:4px solid var(--amber);min-width:0}}.spine.positive{{border-top-color:var(--green)}}.spine.negative{{border-top-color:var(--red)}}.spine>div{{display:flex;justify-content:space-between}}.spine>div span{{font-weight:700;color:var(--blue)}}.spine small{{color:var(--muted)}}.phase-block{{margin:18px 0}}.phase-block>h3{{color:var(--blue);letter-spacing:.08em}}.phase-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:9px}}.phase-card{{border:1px solid var(--line);border-left:4px solid var(--amber);padding:12px;min-width:0}}.phase-card.positive{{border-left-color:var(--green)}}.phase-card.negative{{border-left-color:var(--red)}}.phase-card>div{{display:flex;justify-content:space-between;color:var(--muted);font-size:11px}}.phase-card h3{{font-size:14px;text-transform:none;color:var(--ink)}}.chart{{border:1px solid var(--line);padding:14px;overflow:auto;max-width:100%}}.chart img,.chart svg{{width:100%;height:auto}}.chart-placeholder{{min-height:260px;display:grid;place-items:center;background:#f7f9fa;color:var(--muted)}}table{{width:100%;border-collapse:collapse;font-size:13px}}th{{background:#edf2f5;text-align:left}}th,td{{border:1px solid var(--line);padding:9px;vertical-align:top}}ul{{margin:6px 0;padding-left:20px}}.pill{{display:inline-block;background:#eef3f6;border-radius:999px;padding:2px 7px;margin:1px 3px 1px 0;font-size:10px;text-transform:uppercase}}.decision-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}.decision-grid article{{border:1px solid var(--line);padding:13px;min-width:0}}.audit{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}}.audit div{{background:#f5f7f8;padding:11px;min-width:0}}.audit span{{display:block;color:var(--muted);font-size:11px;text-transform:uppercase}}.artifacts{{display:flex;flex-wrap:wrap;gap:8px}}.artifacts a{{border:1px solid var(--line);padding:7px 9px;color:var(--blue);text-decoration:none}}a{{color:var(--blue)}}footer{{margin-top:36px;border-top:1px solid var(--line);padding-top:14px;color:var(--muted);font-size:12px}}@media(max-width:760px){{main{{padding:28px 18px;overflow:hidden}}h1{{font-size:31px}}h1,p,strong,.subtitle{{overflow-wrap:anywhere}}.metrics,.decision-grid,.audit{{grid-template-columns:minmax(0,1fr)}}.spine-grid,.phase-grid{{grid-template-columns:minmax(0,1fr)}}table{{display:block;max-width:100%;overflow-x:auto}}}}
</style></head><body><main>
<header><div class="eyebrow">Secular Trend Research • {esc(case.get("case_type"))}</div><h1>{esc(report.get("title") or case.get("title"))}</h1><p class="subtitle">{esc(report.get("subtitle"))}</p></header>
<h2>Executive Framing</h2><p class="lead">{esc(report.get("executive_thesis"))}</p><p class="judgment"><strong>Current judgment.</strong> {esc(report.get("current_judgment"))}</p>
<h2>Cycle Snapshot</h2><div class="metrics">{snapshot_html}</div>
<h2>Causal Spine</h2><div class="spine-grid">{spine_html}</div>
<h2>{esc(chart.get("title") or "Price and Event Map")}</h2><div class="chart">{chart_html}</div><p class="muted">{esc(chart.get("methodology"))}</p>
<h2>Phase Evidence</h2>{phase_html}
<h2>Pullback Read-Through</h2><table><thead><tr><th>ID / start</th><th>Price evidence</th><th>Classification</th><th>Mechanism read-through</th><th>Counterevidence</th></tr></thead><tbody>{pullback_rows}</tbody></table>
<h2>Mechanism Audit</h2><table><thead><tr><th>Layer</th><th>Evidence</th><th>What it establishes</th><th>What it does not establish</th></tr></thead><tbody>{mechanism_rows}</tbody></table>
{precedent_html}
<h2>Decision Card</h2><p class="lead"><strong>{esc(decision.get("continuation_or_resolution_question"))}</strong></p><div class="decision-grid"><article><h3>Validated facts</h3>{list_html(decision.get("what_is_fact", []))}</article><article><h3>Next validations</h3>{list_html(decision.get("next_validations", []))}</article><article><h3>Warnings and counter-conditions</h3>{list_html(decision.get("counter_conditions", []))}</article></div><p class="judgment"><strong>What changes the conclusion.</strong> {esc(decision.get("what_would_change_conclusion"))}</p>
<h2>Event Register</h2><table><thead><tr><th>ID / date</th><th>Phase / impulse</th><th>Hard evidence</th><th>Causal interpretation</th><th>Sources</th><th>10d relative</th></tr></thead><tbody>{event_rows}</tbody></table>
<h2>Coverage and Data Quality</h2><div class="audit"><div><span>Search passes</span><strong>{len(coverage.get("search_passes", []))}</strong></div><div><span>Contradiction search</span><strong>{esc(coverage.get("contradiction_search_complete"))}</strong></div><div><span>Saturation</span><strong>{'Reached' if completed else 'Not reached'}</strong></div><div><span>Datasets</span><strong>{dataset_summary}</strong></div></div><table><thead><tr><th>Time segment</th><th>Evidence family</th><th>Status</th><th>Notes / gaps</th></tr></thead><tbody>{matrix_rows}</tbody></table>{list_html(coverage.get("remaining_gaps", []), "No disclosed coverage gaps")}
<h2>Sources</h2><table><thead><tr><th>ID / tier</th><th>Publisher / document</th><th>Release / observation</th><th>Locator</th><th>Link</th></tr></thead><tbody>{source_rows}</tbody></table>
<h2>Research Artifacts</h2><div class="artifacts">{artifact_links}</div><p class="muted">Limitations: {esc("; ".join(report.get("limitations", [])))}</p>
<footer>Generated {datetime.now(UTC).isoformat()} • Research cutoff {esc(case.get("research_cutoff"))} • Research material, not investment advice.</footer>
</main></body></html>'''
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
