# Artifact Schema

All files use UTF-8. Dates use ISO `YYYY-MM-DD`; timestamps use ISO 8601 with timezone. Use stable IDs (`E0001`, `S0001`, `D0001`). Blank means unknown only when the field is not required; use explanatory notes for unavailable evidence.

## `case.json`

Required keys:

- `schema_version`
- `case_id`, `title`, `case_type` (`live` or `completed`), `archetype`
- `status`, `research_start`, `research_cutoff`
- `boundary.start`, `boundary.end`, `boundary.rationale`
- `anchor.symbol`, `anchor.description`, `anchor.exposure`, `anchor.gaps`
- `benchmark.symbol`, `benchmark.description`
- `price_method.confirmation_rule`, `price_method.response_windows`, `price_method.return_field`
- `hypotheses.structural_driver`, `hypotheses.bottleneck`, `hypotheses.monetization`, `hypotheses.reflexive_loop`, `hypotheses.competing`, `hypotheses.failure_mode`
- `breakout.catalyst_event_id`, `breakout.confirmation_date`
- `current_phase`, `confidence`, `open_questions`

Completed cases also require `resolution.event_id`, `resolution.broken_relationship`, and `resolution.earliest_warning_event_id`. Live cases require `continuation_question`.

## `events.csv`

One row per candidate event, including excluded candidates. Required columns:

`event_id,event_date,release_date,observation_start,observation_end,title,event_family,event_type,phase,impulse,hard_evidence,units,denominator,mechanism,what_it_establishes,what_it_does_not_establish,counterevidence,materiality_tests,source_ids,contemporaneous,inclusion_status,exclusion_reason,price_response_1d,price_response_10d,price_response_20d,benchmark_relative_10d,confidence,notes`

Rules:

- `inclusion_status`: `candidate`, `retained`, or `excluded`.
- `phase`: `precondition`, `breakout`, `validation`, `early_warning`, `resolution`, `current_state`, `pullback`, `adjacent_cycle`, or `unassigned`.
- `event_type` distinguishes driver, catalyst, feedback amplifier, signal, or outcome.
- `source_ids` is pipe-delimited when multiple sources support one event.
- `materiality_tests` is a pipe-delimited list from the research process.
- Use `not_calculated` rather than inventing a price response for imprecise dates.

## `sources.csv`

Required columns:

`source_id,source_tier,source_type,publisher,title,url_or_path,release_date,observation_start,observation_end,locator,retrieved_at,root_source,contemporaneous,claim_supported,archive_or_raw_path,quality_notes`

`source_tier` is `1`, `2`, `3`, or `4` using the hierarchy in `research-process.md`. Every source used in the report needs a locator and supported claim.

## `datasets.json`

Contains `schema_version`, `generated_at`, and `datasets[]`. Each dataset requires:

- `dataset_id`, `name`, `provider`, `source_url_or_path`, `retrieved_at`;
- `raw_path`, `processed_path`, `transformation`;
- `fields`, `units`, `frequency`, `currency`, `geography`;
- `observation_start`, `observation_end`, `release_or_vintage`;
- `checks` with missingness, duplicates, ranges, revisions, and cross-check result;
- `limitations`.

Record hashes when available. Never imply real-time availability for a later vintage.

## `coverage.json`

Contains:

- `search_passes[]`: `pass_id`, `type`, `run_at`, `query_or_method`, `source_family`, `time_window`, `entities`, `hypothesis_side`, `results_reviewed`, `material_events_added`, `event_ids_added`, `gaps`;
- `matrix[]`: `time_segment`, `source_family`, `status`, `pass_ids`, `notes`;
- `contradiction_search_complete`;
- `root_source_backfill_complete`;
- `consecutive_zero_material_passes`;
- `remaining_gaps[]` and `confidence_impact`.

Allowed matrix status: `searched`, `unavailable`, `not_applicable`, `open`.

## `decision.json`

Required keys:

- `as_of`, `current_phase`, `thesis_state`, `continuation_or_resolution_question`;
- `validated_event_ids`, `warning_event_ids`, `contradictory_event_ids`;
- `what_is_fact`, `what_is_inference`, `what_is_unproven`;
- `next_validations[]`: condition, expected date/release, source, interpretation;
- `counter_conditions[]`: observable, threshold when possible, interpretation;
- `monitoring_calendar[]`;
- `precedent`: case, broken relationship, live analogue, similarities, differences;
- `what_would_change_conclusion`.

## `report_data.json`

This is a concise view model, not a second evidence database. Required keys:

- `title`, `subtitle`, `as_of`, `executive_thesis`, `current_judgment`;
- `snapshot[]` with label/value;
- `causal_spine[]` with event ID and one-sentence implication;
- `mechanism_audit[]` with layer, evidence, establishes, does_not_establish;
- `decision_card`;
- `chart` with title, SVG/image path if present, methodology, and annotation event IDs;
- `key_event_ids` and `source_ids`;
- `limitations`.

Every factual sentence in this file must include or inherit an event/source reference. Full evidence remains in the ledgers.

## Cross-File Integrity

- Every retained event references an existing source.
- Every report event or chart annotation is retained in `events.csv`.
- Every decision event ID exists and is retained.
- Breakout and resolution IDs exist and use the corresponding phase.
- All cited datasets exist in `datasets.json`.
- Excluded events include a reason and do not appear as report proof.

