# Secular-Trend Candidate-Screening Workspace

This workspace screens ETFs for historical, risk-adjusted secular-trend candidates and narrows them into differentiated case studies. It is the discovery layer, not the final research-report system.

## Status — 26 July 2026

The ETF screen and sector triage are available through the 24 July 2026 cutoff. The broader project has since completed artifact-standard live cases for global defense, biotech, and global energy under `../cases/`.

Candidates that survive this screen should now be handed to `../skills/analyze-secular-trends/`, which creates the event universe, source and dataset lineage, causal phases, decision card, and validated HTML report. Do not create a second ad hoc report structure inside this directory.

## Start here

1. Review [`data/sector_etf_secular_trend_candidates.csv`](data/sector_etf_secular_trend_candidates.csv), the focused output for the 11 core Sector SPDRs.
2. Read [`research/sector_candidate_triage.md`](research/sector_candidate_triage.md) for the four current/near-current sector candidates.
3. Use [`methodology.md`](methodology.md) to apply the same rules consistently as candidates are accepted, merged, or rejected.
4. Record the triage decision under `research/` if useful, then initialize the full case under `../cases/` with the consolidated skill.

## Folder map

- `data/` — screen outputs. `secular_trend_candidates.csv` covers all 108 ETFs; the sector file is the primary starting universe.
- `scripts/` — reproducible yfinance screen.
- `research/` — human judgment layer: drivers, overlap, and case-study notes.
- `research/` — candidate notes and triage handoffs; final artifact-complete cases live in `../cases/`.

## Handoff Rule

Promote a candidate only when it has:

- a distinct causal mechanism rather than simple price momentum;
- a defensible anchor asset and benchmark with disclosed exposure gaps;
- a plausible breakout window and at least one observable fundamental catalyst;
- enough root-source and dataset coverage to test both continuation and contradiction evidence;
- a clear reason it is not redundant with an existing case.

After promotion, use the standard preconditions → breakout → validation → early-warning → resolution/current-state taxonomy. Add constituent or subtheme analysis only after the theme-level mechanism is established.

Data is adjusted daily-price history through 2026-07-24. This is research organization, not investment advice.
