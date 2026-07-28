# Secular Trend Case Studies

Evidence-led research system for using completed secular cycles as conditional baselines for analyzing live investment themes. The project reconstructs what made a trend possible, what caused the market breakout, what repeatedly validated it, what began to contradict it, and what would confirm continuation or resolution.

Historical analogues are not forecasts. Their value is to identify the economic relationship, observable evidence, and material differences that make a live setup interesting and testable.

## Current Status — 26 July 2026

### Original precedent package

Four detailed HTML reports establish the original supervised precedent set:

- [`reports/html/dotcom_infrastructure.html`](reports/html/dotcom_infrastructure.html)
- [`reports/html/ai_compute.html`](reports/html/ai_compute.html)
- [`reports/html/russia_uranium.html`](reports/html/russia_uranium.html)
- [`reports/html/china_rare_earths.html`](reports/html/china_rare_earths.html)

The dotcom work was deepened using the PDF in `data/`, a more explicit phase chronology, pre-1995 preconditions, software/IPO validation, dark-fiber evidence, and a separate causal analysis of formation versus resolution.

### Reusable live-theme cases

The consolidated workflow has been applied beyond the original deck:

| Case | Anchor / construction | Status | Main output |
| --- | --- | --- | --- |
| Global defense rearmament | Daily equal-weight USD index of 11 global defense companies; `ACWI` benchmark | Active; execution and expectations stress | [`cases/global-defense-rearmament/report.html`](cases/global-defense-rearmament/report.html) |
| Biotech since 2024 | `XBI`; `SPY` benchmark | Active selective-innovation cycle | [`cases/xbi-biotech-2024/report.html`](cases/xbi-biotech-2024/report.html) |
| Biotech subthemes | Constituent taxonomy and subsection return analysis | Completed diagnostic extension | [`cases/xbi-biotech-2024/subtheme_analysis/report.html`](cases/xbi-biotech-2024/subtheme_analysis/report.html) |
| Global energy since 2025 | `IXC` anchor plus 74-company cross-section; `SPY` benchmark | Active with supply-restoration stress | [`cases/global-energy-2025/report.html`](cases/global-energy-2025/report.html) |

`cases/global-oil-gas-2020/` is an earlier exploratory energy analysis. The IXC-centered `global-energy-2025` case supersedes it for current use because it matches the standard report structure and isolates the 2025 setup, January 2026 breakout, commodity/value-chain/country differences, fracking exposure, and physical-market evidence.

All three current primary case directories pass the project validator with no warnings:

- Defense: 32 candidate events, 28 retained, 37 sources.
- Biotech: 32 candidate events, 31 retained, 37 sources.
- Energy: 20 retained events and 20 sources.

## How the Research Is Done

Every case follows the same evidence-first sequence:

1. **Declare scope before conclusions.** Fix the boundary, live/completed status, anchor, benchmark, exposure gaps, candidate breakout rule, causal mechanism, and continuation or resolution question.
2. **Build the event universe.** Search physical-market, corporate, capital-formation, policy, technology, macro, market-expression, and contradiction evidence across the full period.
3. **Preserve lineage.** Record event date, release date, observation period, hard fact, units, denominator, root source, locator, contemporaneous availability, limitations, and raw/processed data paths.
4. **Classify the causal chain.** Preconditions → breakout → validation → early warning → resolution/current state. Pullbacks remain separate price diagnostics.
5. **Audit the mechanism.** Separate the enabler, observed demand, economic validation, capital/supply response, return on the marginal cohort, and counter-condition.
6. **Translate the precedent.** Identify what broke historically, what is analogous now, what is materially different, and the next observation that would support or weaken continuation.
7. **Analyze the expression.** When the anchor obscures important exposures, add a clearly labeled constituent or satellite taxonomy by sector, value chain, commodity, geography, production model, or other thesis-relevant dimension.
8. **Render and validate.** Produce the standalone HTML report and required artifacts, run the schema validator, then visually inspect desktop and narrow layouts.

The event/source/data artifacts—not the prose—are the durable research product. Live cases should be refreshed by appending or superseding evidence rather than silently rewriting the history.

## Repository Map

- [`PROJECT_PLAN.md`](PROJECT_PLAN.md): completed work, current operating model, and forward roadmap.
- [`reports/html/`](reports/html): original dotcom, AI, uranium, and rare-earth reports.
- [`cases/`](cases): artifact-complete live-theme case directories.
- [`skills/analyze-secular-trends/`](skills/analyze-secular-trends): triggerable end-to-end research workflow.
- [`framework/`](framework): evidence, coverage, pullback, and scorecard standards.
- [`templates/`](templates): completed-cycle and active-theme templates.
- [`src/case_study_mcp/`](src/case_study_mcp): local reproducible price-data server.
- [`data/raw/`](data/raw) and [`data/processed/`](data/processed): original case price inputs and derived metrics.
- [`secular_trends/`](secular_trends): ETF candidate-screening workspace.

## Setup

Requires Python 3.11 or newer.

```bash
cd case-study
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Core Commands

Run the local price-data server:

```bash
.venv/bin/python -m case_study_mcp.server
```

Regenerate the original HTML report set:

```bash
.venv/bin/python scripts/generate_html_reports.py
```

Initialize, render, and validate a new artifact-complete case:

```bash
python skills/analyze-secular-trends/scripts/init_case.py \
  --slug example-theme \
  --title "Example Theme" \
  --type live \
  --output cases

python skills/analyze-secular-trends/scripts/render_report.py cases/example-theme
python skills/analyze-secular-trends/scripts/validate_case.py cases/example-theme
```

Run the project tests:

```bash
pytest
```

The required artifact schema is documented in [`skills/analyze-secular-trends/references/artifact-schema.md`](skills/analyze-secular-trends/references/artifact-schema.md).

## Next Priorities

1. Add a cross-case index covering defense, biotech, and energy with current phase, continuation question, next validation, and last refresh date.
2. Convert live-case refreshes into an append-only monitoring workflow with scheduled dataset and event checks.
3. Add point-in-time holdings and constituent histories where current holdings create survivor/end-weight bias.
4. Continue adding completed precedents and use them to reduce supervision while preserving the evidence and coverage gates.
5. Extend expression analysis into subthemes and asset selection only after the theme-level mechanism is validated.

Research material only; not investment advice.
