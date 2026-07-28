# HTML Report Standard

## Purpose

The report should let an investment reader understand the causal setup, judge the strength and importance of the trend, see what changed through time, and know what evidence matters next. It must remain auditable without forcing the reader to open every artifact.

## Required Narrative Order

1. **Executive framing:** one paragraph on the mechanism and one conditional current judgment.
2. **Cycle snapshot:** status, archetype, boundary/cutoff, anchor, benchmark, breakout, and confidence.
3. **Causal spine:** preconditions → breakout → validations → early warnings → resolution/current state.
4. **Annotated price chart:** normalized anchor and benchmark, fixed methodology, event markers linked to event IDs.
5. **Phase evidence:** detailed events, hard facts, why each mattered, counterevidence, and contemporaneous status.
6. **Mechanism audit:** enabler, demand, economic validation, capital/supply response, incremental return test, counter-condition.
7. **Precedent translation:** broken historical relationship, live analogue, similarities, material differences, and observable test.
8. **Decision card:** what is validated, next proof, warnings, invalidation, and what would change the conclusion.
9. **Pullback read-through:** retained drawdowns and the evidence available at the time.
10. **Event register:** complete retained chronology with market response.
11. **Coverage and data-quality audit:** searched areas, remaining gaps, source mix, vintage/definition limitations, and saturation result.
12. **Sources and data appendix:** stable links, locators, dataset methodology, and artifact links.

For a single-theme case with no precedent, omit the comparison section but retain the transferable resolution/continuation test.

## Presentation Rules

- Lead with the conclusion, then show evidence.
- Prefer charts and compact tables over paragraph walls.
- Keep causal-spine entries short; move detail to phase evidence and the event register.
- Show dates and units next to numbers.
- Label fact, inference, and open question distinctly.
- Use color consistently: positive/validation, mixed/watch, negative/warning, neutral/context.
- Do not encode meaning by color alone.
- Make tables horizontally scrollable on small screens.
- Produce one standalone HTML file with embedded CSS. Embed small charts or use paths relative to the case directory.
- Include the report generation date and research cutoff.

## Chart Rules

- Fix anchor, benchmark, price field, normalization date, and response windows in `case.json` before analysis.
- Annotate only retained events; every marker displays an event ID.
- Visually distinguish breakout, validation, warning, and resolution/current-state markers.
- Show enough pre-breakout history to make the setup legible and enough post-peak history to establish resolution when applicable.
- Do not let the chart substitute for causal evidence. Price confirms market attention; it does not prove fundamentals.

## Evidence Rules

- Each key fact links to a source and locator through its event ID.
- State what evidence establishes and what it cannot establish.
- Keep retrospective facts visually labeled.
- Surface the strongest contradiction near the supporting evidence, not only in an appendix.
- Explain unavailable denominators, changing accounting definitions, mixed currencies, revised data, and proxy limitations.

## Decision Usefulness Test

Before delivery, confirm a reader can answer:

- Why was the breakout possible then?
- What event made the setup investable?
- Which independent facts repeatedly validated it?
- What feedback loop strengthened prices or investment?
- What was the earliest credible crack?
- What relationship ultimately failed or remains unresolved?
- How is the live setup materially different from its precedent?
- What specific release or observation matters next?
- What evidence would change the conclusion?

