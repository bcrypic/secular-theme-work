# Research Process

## Governing Standard

The objective is not to collect many headlines. It is to find the smallest causal explanation that survives a deliberately broad search for all material events, including evidence that contradicts it.

Work in three layers:

1. **Universe:** all plausible events and datasets, retained or excluded.
2. **Causal model:** phase assignments, mechanisms, feedback loops, and competing explanations.
3. **Decision output:** what is interesting, what must remain true, what validates next, and what would break the thesis.

## Stage 1 — Define the Research Contract

Record the theme boundary, archetype, anchor, benchmark, cutoff, breakout rule, and current decision question in `case.json`. Write initial hypotheses as provisional:

- structural driver;
- constrained node or enabler;
- monetization or return mechanism;
- likely reflexive loop;
- strongest competing explanation;
- likely failure mode.

For historical research, prevent hindsight leakage by separating evidence published before the peak from evidence learned later. For live research, do not label an ending that has not occurred.

## Stage 2 — Create a Search Map

Cross these four dimensions in `coverage.json`:

- time: precondition window, breakout window, each major advance/drawdown, peak/current cutoff, resolution window;
- source family: physical, corporate, capital/contracting, policy, technology/operations, macro/industry, and market expression;
- entity: anchor constituents, customers, suppliers, competitors, regulators, financiers, and affected geographies;
- hypothesis: supports continuation, weakens continuation, neutral/contextual, or adjacent narrative.

Use explicit search terms for numbers and failures, not only theme names: utilization, inventory, lead time, pricing, margins, backlog, cancellation, delay, impairment, capex, financing, issuance, contract, waiver, substitution, capacity, and return.

## Stage 3 — Run Discovery Passes

Run and log these passes:

1. **Broad chronology pass:** build an overinclusive candidate timeline.
2. **Root-source backfill:** replace summaries with original documents and locators.
3. **Phase pass:** search separately for preconditions, the breakout window, validations, warnings, and resolution/current state.
4. **Entity/counterparty pass:** search important companies and both sides of contracts or supply relationships.
5. **Contradiction pass:** actively search for evidence that demand, pricing, margins, utilization, implementation, or financing was weaker than the emerging narrative.
6. **Inflection pass:** inspect dates around the breakout, each material drawdown, the peak, and the selected endpoint/current cutoff.
7. **Date-gap pass:** investigate quiet periods in the ledger and missing evidence-family/time cells.
8. **Contemporaneous pass:** determine what was knowable at each claimed phase change.
9. **Incremental saturation pass:** repeat targeted searches based on remaining gaps.

Log the query, source family, time window, results count, material additions, and unresolved gaps for each pass. A pass producing no event is still evidence of work performed.

## Stage 4 — Screen Candidates

Include an event when it directly changes a phase or meets at least two materiality tests:

- economic magnitude;
- surprise versus prior expectations;
- persistence;
- irreversibility;
- breadth;
- bottleneck relevance;
- causal clarity;
- market diagnostic value.

Retain excluded candidates in `events.csv` with an exclusion reason such as duplicate, immaterial, retrospective-only, no causal link, unreliable source, adjacent cycle, or insufficient date precision.

Do not use event count as quality. Repeated items that restate one disclosure are one evidence cluster, not independent validation.

## Stage 5 — Validate Sources and Data

Source order:

1. primary data, legal/policy text, filing, earnings material, call transcript, contract, or official presentation;
2. government, multilateral, industry-association, or academic research;
3. high-quality contemporaneous reporting when the original is unavailable;
4. aggregators only as discovery leads.

For quantitative claims verify units, denominator, currency, geography, accounting definition, revisions, observation period, and release date. Cross-check unusually important figures with a second independent source or dataset. Record disagreements rather than averaging incompatible values.

For price data define adjusted/close convention, timezone, first eligible trading session, benchmark, corporate-action treatment, and fixed response windows before calculating reactions. Preserve raw downloads and transformations.

## Stage 6 — Build and Challenge the Causal Model

Select one primary breakout only after the universe is built. Explain why the preconditions made the catalyst consequential. Require multiple independent validations when available; supplier sales and buyer economics are not independent if both originate from the same transaction.

For every phase transition write:

- observed fact;
- mechanism;
- why prior expectations changed;
- price confirmation or disagreement;
- strongest alternative interpretation;
- next proof required.

Build a mechanism audit across enabler, observed demand, economics, capital/supply response, incremental return test, and counter-condition. In capital-intensive cycles, explicitly test whether demand absorbs the marginal capacity cohort at acceptable economics.

## Stage 7 — Determine Current Decision State

For completed cases, identify the economic relationship that failed and the earliest information that warned of it. Resolution requires proof of failure, not only a price peak.

For live cases, answer conditionally:

- what is validated;
- what is merely inferred;
- what remains unproven;
- next validation and expected release;
- early warnings;
- invalidation/counter-condition;
- material differences from the precedent.

Scorecards summarize this evidence only after the evidence is assembled.

## Stage 8 — Completeness and Saturation

The minimum completeness check requires:

- every relevant evidence family covered in each major phase/time segment;
- major entities and counterparties searched;
- at least one explicit contradiction pass;
- source backfill complete for every report-level claim;
- all retained and excluded material candidates logged;
- two consecutive incremental passes with zero new material retained events.

Mark unavailable cells and explain the impact on confidence. “No evidence found” is not the same as “evidence of absence.”

## Stage 9 — Report, Validate, Refresh

Draft `report_data.json` from the artifacts, not from an uncited prose draft. Render `report.html`, run `validate_case.py`, inspect the report visually, and test source links where practical.

For updates, never rewrite history invisibly. Add the new event, update superseded facts explicitly, log the search pass, refresh the decision state, and retain the earlier release/observation dates.

