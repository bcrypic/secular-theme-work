---
name: analyze-secular-trends
description: Analyze completed or live secular investment trends through an exhaustive, auditable event universe; causal phase sequencing; historical-precedent comparison; price confirmation; and explicit continuation, early-warning, and resolution tests. Use when asked to research a secular theme, identify its breakout and validations, test whether a theme is cracking or ending, compare a live setup with a historical analogue, update a theme after new catalysts, or produce an HTML case-study report with event, source, dataset, coverage, and decision-tracking artifacts.
---

# Analyze Secular Trends

## Objective

Build an evidence-led explanation of what made a secular trend possible, what made it investable, what repeatedly validated it, what could break it, and what must happen next. Treat the HTML report as the presentation layer and the event universe as the underlying research product.

Do not use precedent as a forecast. Use it to identify the economic relationship, observable evidence, and material differences that frame judgment about a live setup.

## Required Reading

Read these references before beginning substantive research:

- `references/research-process.md` for the end-to-end workflow and stopping rule.
- `references/artifact-schema.md` for required fields and cross-file relationships.
- `references/html-report-standard.md` before drafting or rendering the report.

When working in the Vigil AI case-study project, also follow the project's `framework/EVIDENCE_STANDARD.md`, `framework/EVENT_COVERAGE_AUDIT.md`, `framework/PULLBACK_SCREENING.md`, and `framework/SECULAR_TREND_SCORECARD_V1.md` when present.

## Initialize the Case

Create a dedicated case directory before research:

```bash
python scripts/init_case.py --slug <theme-slug> --title "<Theme Title>" --type live --output <cases-directory>
```

Use `--type completed` for historical precedents. Preserve prior observations when refreshing a live case; append or supersede records rather than silently overwriting their meaning.

Declare before evaluating outcomes:

- theme, archetype, live/completed status, boundary, and current cutoff;
- one anchor asset, benchmark, exposure captured, and exposure gaps;
- candidate breakout and an objective price-confirmation rule;
- dominant causal mechanism and bottleneck;
- for a live theme, one testable continuation question;
- for a completed case, the selected endpoint and the relationship believed to have broken.

If the scope is uncertain, record the uncertainty in `case.json`; do not bury it in prose.

## Build the Event Universe Before the Narrative

Research broadly and browse when sources or data are current, external, or not already saved. Search all relevant evidence families across the full boundary:

- physical market: demand, supply, inventory, utilization, pricing, lead times, and bottlenecks;
- corporate: filings, earnings, calls, guidance, backlog, orders, contracts, cancellations, capex, margins, and cash flow;
- capital formation: IPOs, issuance, debt, grants, prepayments, M&A, offtakes, and procurement commitments;
- policy: statutes, regulations, implementation rules, waivers, appropriations, awards, and effective dates;
- technology and operations: releases, performance/cost curves, deployments, capacity additions, qualification, outages, delays, and project milestones;
- macro and industry data: productivity, trade, production, power, labor, financing conditions, and industry surveys;
- market expression: anchor and benchmark returns, relative performance, drawdowns, valuation, positioning, and financing access;
- contradiction evidence: misses, margin compression, unused supply, price erosion, cancellations, policy easing, substitution, fraud, accounting issues, and failed projects.

Run the discovery passes in `references/research-process.md`. Log candidates immediately in `events.csv`, including excluded events and why they were excluded. Never draft the causal sequence from memory or from only the most visible headlines.

## Enforce Source and Data Quality

Use root sources for report evidence. Secondary reporting is a discovery aid unless no better source exists; label the exception and its limitation.

For every factual claim capture:

- event date, publication/release date, and observation period separately;
- publisher, document title, stable URL or local path, and exact locator;
- exact hard fact, units, denominator, geography, currency, and accounting definition where relevant;
- what the fact establishes, what it does not establish, and the transmission to the thesis;
- strongest counterevidence or implementation risk;
- whether the evidence was available contemporaneously.

Do not compare incompatible definitions or imply a denominator that the source does not provide. Do not treat retrospective data as information available earlier. Do not treat supplier revenue, usage growth, policy headlines, or capex alone as proof of returns.

Maintain `sources.csv` and `datasets.json` as the lineage record. Record retrieval time, raw/processed location, transformation, units, coverage, frequency, and validation checks. Preserve raw inputs where permitted.

## Construct the Causal Chain

Classify retained events into:

1. **Preconditions** — necessary conditions visible before the breakout.
2. **Breakout** — one event or tightly linked catalyst that changed the investable setup, plus price confirmation.
3. **Validation** — multiple independent proofs that demand, economics, policy implementation, or commercial adoption strengthened the mechanism.
4. **Early warning** — contemporaneous evidence that expectations, marginal economics, demand absorption, financing, or the bottleneck began weakening.
5. **Resolution or current state** — proof the destructive relationship crossed into an end state, or the unresolved condition for a live case.

Treat pullbacks as separate price diagnostics, not phases. A phase is an evidence-supported state, not a single convenient date.

For each retained event state the impulse (`positive`, `mixed`, or `negative`), materiality, causal role, next implication, and absolute plus benchmark-relative market response where calculable. Distinguish structural driver, catalyst, feedback loop, signal, and outcome.

## Audit the Mechanism and Precedent

Test these layers using evidence appropriate to the archetype:

1. enabler or initial constraint;
2. observed end demand;
3. commercial/economic validation;
4. capital or supply response;
5. return on the incremental asset or supply cohort;
6. counter-condition or destructive transition.

For a precedent comparison, identify:

- the historical relationship that broke;
- the earliest observable warning;
- the analogous relationship in the live theme;
- material differences affecting timing, magnitude, or transmission;
- the next observation that would support or weaken continuation.

Never assert that similar narratives require similar price paths.

## Audit Completeness Before Writing

Update `coverage.json` after every pass. Audit coverage by phase/time segment, evidence family, major entity, and both supporting and contradictory hypotheses.

Stop discovery only when both conditions hold:

1. all relevant cells in the coverage matrix are searched or explicitly marked unavailable/not applicable; and
2. two consecutive incremental passes add no new material retained event.

This is a saturation check, not proof that the universe is literally complete. Disclose remaining gaps and lower confidence accordingly.

## Produce the Deliverables

The case directory must contain:

- `case.json` — scope, causal thesis, phase state, asset definition, and boundaries;
- `events.csv` — all candidate events, retained and excluded;
- `sources.csv` — source ledger and quality assessment;
- `datasets.json` — reproducible data lineage and checks;
- `coverage.json` — search log, coverage matrix, gaps, and saturation evidence;
- `decision.json` — continuation/resolution test, validations, warnings, invalidation, and monitoring calendar;
- `report_data.json` — concise, cited content used by the renderer;
- `report.html` — standalone primary report.

Use `scripts/render_report.py <case-directory>` after populating the artifacts. Use the section and visualization rules in `references/html-report-standard.md`.

## Validate and Hand Off

Run:

```bash
python scripts/validate_case.py <case-directory>
```

Fix errors before delivery. Disclose warnings that cannot be resolved. The validator is a floor; also visually inspect `report.html` and verify that:

- every material factual claim maps to a source ID;
- every report event and chart annotation maps to a retained event ID;
- every retained event has a causal role and source;
- contradictory evidence is represented;
- release date and observation period are not conflated;
- price methodology is fixed and reproducible;
- conclusions separate fact, inference, and open question;
- the current decision card says what would change the conclusion.

For live themes, update by appending new events, refreshing the cutoff and decision state, rerunning coverage around the new information, rendering the report, and preserving the prior evidence trail.

