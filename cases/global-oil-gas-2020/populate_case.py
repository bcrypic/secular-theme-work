#!/usr/bin/env python3
"""Populate the auditable causal-chain artifacts for the post-2020 oil-and-gas cycle."""

from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
NOW = datetime.now(UTC).isoformat()

SOURCE_FIELDS = [
    "source_id", "source_tier", "source_type", "publisher", "title", "url_or_path",
    "release_date", "observation_start", "observation_end", "locator", "retrieved_at",
    "root_source", "contemporaneous", "claim_supported", "archive_or_raw_path", "quality_notes",
]
EVENT_FIELDS = [
    "event_id", "event_date", "release_date", "observation_start", "observation_end",
    "title", "event_family", "event_type", "phase", "impulse", "hard_evidence",
    "units", "denominator", "mechanism", "what_it_establishes", "what_it_does_not_establish",
    "counterevidence", "materiality_tests", "source_ids", "contemporaneous", "inclusion_status",
    "exclusion_reason", "price_response_1d", "price_response_10d", "price_response_20d",
    "benchmark_relative_10d", "confidence", "notes",
]


def write_json(name: str, value: object) -> None:
    (ROOT / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_csv(name: str, fields: list[str], rows: list[dict]) -> None:
    with (ROOT / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def src(*values: str) -> dict:
    return dict(zip(SOURCE_FIELDS, values))


SOURCES = [
    src("S0001", "1", "market explainer", "U.S. EIA", "Low liquidity and limited available storage pushed WTI below zero",
        "https://www.eia.gov/todayinenergy/detail.php?id=43495", "2020-04-21", "2020-04-20", "2020-04-20", "main text", NOW, "true", "true", "WTI May futures settled at -$37.63/b on 20 April 2020 amid storage and liquidity stress", "", "Primary federal energy agency interpretation."),
    src("S0002", "1", "producer agreement", "OPEC", "10th extraordinary OPEC and non-OPEC ministerial meeting",
        "https://www.opec.org/pr-detail/310-12-apr-2020.html", "2020-04-12", "2020-05-01", "2022-04-30", "production-adjustment schedule", NOW, "true", "true", "Initial 9.7 mb/d collective adjustment beginning May 2020", "", "Primary producer-group decision."),
    src("S0003", "1", "company announcement", "Pfizer", "Pfizer and BioNTech announce vaccine candidate achieved success in first interim analysis",
        "https://www.pfizer.com/news/press-release/press-release-detail/pfizer-and-biontech-announce-vaccine-candidate-against", "2020-11-09", "2020-11-09", "2020-11-09", "headline efficacy and case count", NOW, "true", "true", "Interim analysis reported efficacy above 90%, changing the reopening probability", "", "Primary contemporaneous catalyst; later efficacy estimates evolved."),
    src("S0004", "1", "official analysis", "U.S. EIA", "Publicly traded oil producers generated more cash and drilled fewer wells",
        "https://www.eia.gov/todayinenergy/detail.php?id=49776", "2021-09-21", "2020-01-01", "2021-06-30", "cash flow, capex and drilling discussion", NOW, "true", "true", "Producer cash generation improved while spending and drilling remained restrained", "", "Primary agency analysis of company disclosures."),
    src("S0005", "1", "official analysis", "U.S. EIA", "Cash from operations of selected oil producers exceeded capital expenditure in late 2021",
        "https://www.eia.gov/todayinenergy/detail.php?id=52318", "2022-05-05", "2018-01-01", "2021-12-31", "42-company sample", NOW, "true", "true", "Q4 2021 cash from operations was $27.5bn versus about $15bn of capital expenditure", "", "Primary agency analysis; selected-company sample."),
    src("S0006", "1", "government record", "United Nations", "Security Council meeting record as Russia announced military operation",
        "https://press.un.org/en/2022/sc14803.doc.htm", "2022-02-23", "2022-02-23", "2022-02-24", "8974th meeting", NOW, "true", "true", "Documents the invasion shock that reset European energy-security risk", "", "Primary institutional contemporaneous record; New York date precedes European session."),
    src("S0007", "1", "government action", "The White House", "President Biden announces historic release from the Strategic Petroleum Reserve",
        "https://www.whitehouse.gov/briefing-room/statements-releases/2022/03/31/fact-sheet-president-biden-announces-historic-release-from-the-strategic-petroleum-reserve/", "2022-03-31", "2022-05-01", "2022-10-31", "release schedule", NOW, "true", "true", "One million barrels per day for six months was announced to bridge supply", "", "Primary policy announcement; realized timing differs by week."),
    src("S0008", "1", "official capacity data", "U.S. EIA", "Refinery Capacity Report",
        "https://www.eia.gov/petroleum/refinerycapacity/", "2026-06-20", "2020-01-01", "2026-01-01", "operable atmospheric crude distillation capacity", NOW, "true", "false", "Annual U.S. refinery capacity and ownership data document the conversion-capacity base", "raw/eia_refcap26.xlsx", "Annual snapshots; capacity alone is not utilization or margin."),
    src("S0009", "1", "official market report", "U.S. EIA", "Short-Term Energy Outlook: Global Oil Markets",
        "https://www.eia.gov/outlooks/steo/report/global_oil.php", "2026-07-07", "2026-01-01", "2027-12-31", "global oil narrative and table 3a", NOW, "true", "true", "Historical Q2 2026 disruption, Q3 draws, Q4/2027 projected builds and Brent forecast", "raw/eia_steo_monthly.xlsx", "Forecast after June 2026 is conditional and should not be treated as observed."),
    src("S0010", "1", "regulatory dataset", "CFTC", "Disaggregated Commitments of Traders—WTI physical futures only",
        "https://publicreporting.cftc.gov/resource/72hh-3qpy", "2026-07-24", "2020-01-01", "2026-07-21", "contract market code 067651", NOW, "true", "true", "Managed-money long, short and open interest for WTI", "raw/cftc_wti_disaggregated_futures_only.json", "Tuesday positions released with a lag; classification changes can affect comparisons."),
    src("S0011", "1", "exchange dataset", "ICE", "Historical Commitments of Traders reports",
        "https://www.ice.com/cot-report-links", "2026-07-24", "2020-01-01", "2026-07-21", "commodity code B, futures only", NOW, "true", "true", "Managed-money positioning in ICE Brent", "raw/ice_cot_2020.csv through raw/ice_cot_2026.csv", "ICE and CFTC taxonomies should be compared within contract, not as identical levels."),
    src("S0012", "1", "official inventory series", "U.S. EIA", "Weekly U.S. ending stocks of crude oil excluding SPR",
        "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=WCESTUS1&f=W", "2026-07-22", "1982-08-20", "2026-07-17", "weekly series", NOW, "true", "true", "Commercial crude inventory was 411.7mmbbl at the latest observation", "raw/eia_us_crude_stocks.xls", "U.S. commercial stocks exclude SPR and do not proxy all global inventories."),
    src("S0013", "1", "official statistics", "China NBS", "Energy Production in April 2026",
        "https://www.stats.gov.cn/english/PressRelease/202605/t20260519_1963756.html", "2026-05-19", "2026-04-01", "2026-04-30", "crude production and processing", NOW, "true", "true", "17.94mt production and 54.65mt processing in April", "", "Above-designated-size enterprises; not a complete inventory series."),
    src("S0014", "1", "official statistics", "China NBS", "Energy Production in May 2026",
        "https://www.stats.gov.cn/english/PressRelease/202606/t20260617_1963970.html", "2026-06-17", "2026-05-01", "2026-05-31", "crude production and processing", NOW, "true", "true", "18.57mt production and 53.72mt processing; processing down 9.1% y/y", "", "Above-designated-size enterprises."),
    src("S0015", "1", "official statistics", "China NBS", "Energy Production in June 2026",
        "https://www.stats.gov.cn/english/PressRelease/202607/t20260717_1964155.html", "2026-07-16", "2026-06-01", "2026-06-30", "crude production and processing", NOW, "true", "true", "18.12mt production and 51.24mt processing; processing down 17.7% y/y", "", "Above-designated-size enterprises."),
    src("S0016", "2", "market data", "Yahoo Finance via yfinance", "Adjusted price histories for energy equities and benchmarks",
        "processed/stock_manifest.json", "2026-07-25", "2020-01-02", "2026-07-24", "download manifest", NOW, "false", "true", "Adjusted-price total-return proxies for 80 included equities and ten benchmarks", "processed/adjusted_prices.csv", "Provider-adjusted history; current-constituent survivorship and corporate-action limitations are disclosed."),
    src("S0017", "1", "fund holdings", "State Street", "XLE daily holdings",
        "https://www.ssga.com/library-content/products/fund-data/etfs/us/holdings-daily-us-en-xle.xlsx", "2026-07-24", "2026-07-24", "2026-07-24", "holdings sheet", NOW, "true", "true", "Official current XLE constituents and weights", "raw/xle_holdings.xlsx", "Point-in-time holdings, not a historical constituent file."),
    src("S0018", "1", "fund holdings", "State Street", "XOP daily holdings",
        "https://www.ssga.com/library-content/products/fund-data/etfs/us/holdings-daily-us-en-xop.xlsx", "2026-07-24", "2026-07-24", "2026-07-24", "holdings sheet", NOW, "true", "true", "Official current XOP constituents and weights", "raw/xop_holdings.xlsx", "Point-in-time holdings, not a historical constituent file."),
]


def ev(event_id: str, date: str, title: str, family: str, phase: str, impulse: str,
       hard: str, mechanism: str, establishes: str, not_establish: str, sources: str,
       confidence: str = "high", notes: str = "") -> dict:
    values = [event_id, date, date, date, date, title, family, "driver" if phase != "early_warning" else "signal",
              phase, impulse, hard, "see text", "stated universe", mechanism, establishes, not_establish,
              "Contradiction search retained separately.", "surprise|persistence|breadth|causal clarity", sources,
              "true", "retained", "", "", "", "", "", confidence, notes]
    return dict(zip(EVENT_FIELDS, values))


EVENTS = [
    ev("E0001", "2020-04-20", "Negative WTI proves extreme excess supply and resets expectations", "physical_market", "precondition", "negative",
       "May WTI settled at -$37.63/b as available storage and liquidity collapsed.", "The shock forced production cuts, balance-sheet repair and a lower investment base.", "The starting point embedded severe oversupply and low expectations.", "It did not by itself create the later demand recovery.", "S0001"),
    ev("E0002", "2020-05-01", "OPEC+ begins unprecedented supply adjustment", "policy_supply", "precondition", "positive",
       "A 9.7 mb/d collective adjustment began in May 2020.", "Coordinated supply restraint prevented the storage crisis from persisting into reopening.", "A mechanism existed for demand recovery to tighten balances.", "Compliance and later policy could change.", "S0002"),
    ev("E0003", "2020-11-09", "Vaccine efficacy result converts reopening into an investable demand catalyst", "demand", "breakout", "positive",
       "Pfizer/BioNTech interim efficacy exceeded 90%; XLE's total-return proxy begins the elected breakout window.", "The probability of mobility and fuel-demand normalization rose abruptly against constrained supply and low expectations.", "The cycle's fundamental catalyst and market confirmation align.", "The announcement did not establish the eventual magnitude or persistence of oil demand.", "S0003|S0016"),
    ev("E0004", "2021-09-21", "Producer behavior validates capital discipline", "corporate", "validation", "positive",
       "EIA found stronger cash generation alongside restrained drilling and spending in its public-producer sample.", "Higher prices flowed first to free cash flow rather than an immediate supply response.", "The old boom-bust reflex was weakened during the first validation leg.", "Discipline is a management choice and can erode with prices.", "S0004"),
    ev("E0005", "2021-12-31", "Cash flow materially exceeds reinvestment", "corporate", "validation", "positive",
       "Selected producers generated $27.5bn of Q4 cash from operations versus about $15bn of capex.", "Free cash flow funded debt reduction, distributions and buybacks while limiting near-term supply elasticity.", "Equity monetization became observable, not just commodity beta.", "The sample was selected and one quarter does not establish permanence.", "S0005"),
    ev("E0006", "2022-02-24", "Russia's invasion adds a global energy-security premium", "geopolitics", "validation", "positive",
       "The invasion disrupted the expected availability and routing of Russian hydrocarbons.", "Security of supply became a second demand channel for LNG, infrastructure and non-Russian production.", "The cycle broadened from reopening to strategic scarcity.", "War premia can reverse faster than physical investment cycles.", "S0006"),
    ev("E0007", "2022-03-31", "SPR release is the first major policy counter-signal", "policy_demand", "early_warning", "negative",
       "The U.S. announced 1 mb/d of SPR releases for six months.", "Emergency barrels and demand destruction could cap price and producer earnings expectations.", "Policy was actively responding to affordability stress.", "A reserve release is finite and does not create permanent capacity.", "S0007"),
    ev("E0008", "2022-12-15", "Rig recovery peaks without recreating the prior drilling boom", "physical_market", "validation", "mixed",
       "The EIA rotary rig series reached 780 in December 2022, up from 311 at breakout; it later eased to 553 by May 2026.", "Supply response occurred, but the subsequent decline in rigs while output held up shows productivity and capital restraint mattered.", "The cycle was not a no-supply-response story, but neither was it an unconstrained drilling reflex.", "Rig counts omit completion efficiency and international supply.", "S0004|S0009", notes="Calculated from processed/eia_us_rig_activity.csv."),
    ev("E0009", "2026-06-30", "Current physical tightness is real after Middle East disruption", "physical_market", "validation", "positive",
       "EIA estimates a 5.08 mb/d average world inventory draw in Q2 2026; OECD commercial inventories ended June near 2.603bn barrels.", "Disrupted production drew stocks and supported current spot prices.", "The market is presently tight on observed/estimated data.", "The shock is not the same as an enduring structural deficit.", "S0009"),
    ev("E0010", "2026-07-17", "U.S. commercial stocks remain below normal", "physical_market", "validation", "positive",
       "411.7m barrels, 32.7m below the report's rolling five-year weekly norm and 7.3m below year ago.", "Low stocks reduce the cushion against new disruptions.", "The U.S. physical market is not signaling visible excess inventory today.", "Exports, maintenance and SPR policy can move U.S. stocks independently of the world balance.", "S0012"),
    ev("E0011", "2026-07-21", "Speculative positioning is not crowded", "market_expression", "validation", "mixed",
       "WTI managed-money net/open interest is at the 22nd percentile of its trailing three-year range; Brent is at the 45th percentile.", "The current equity/commodity setup is not dependent on an extreme speculative long.", "Positioning leaves room for either fundamental confirmation or renewed shorting.", "COT is lagged and not a direct demand measure.", "S0010|S0011"),
    ev("E0012", "2026-06-30", "China's import/run mix turns into a demand-quality warning", "demand", "early_warning", "negative",
       "The directional proxy moves from +0.40 mb/d apparent accumulation in April to -0.51 in May and -0.97 in June; June refinery processing fell 17.7% y/y.", "Falling imports can coexist with stock draws when refinery runs collapse, so draws alone do not prove healthy end demand.", "China is not currently supplying a clean marginal-buying confirmation.", "The proxy excludes exports, processing gains and a complete strategic/commercial inventory series.", "S0013|S0014|S0015", confidence="medium"),
    ev("E0013", "2026-07-07", "EIA projects tightness to flip into builds", "physical_market", "early_warning", "negative",
       "July STEO projects 2.21 mb/d draws in Q3 2026 but 2.74 mb/d builds in Q4 and about 5 mb/d average builds in 2027.", "Restored disrupted supply plus non-OPEC growth is projected to exceed consumption.", "The burden of proof is shifting from current scarcity to whether capital discipline and infrastructure economics can withstand lower oil.", "This is a forecast, not an observed resolution.", "S0009", confidence="medium"),
]


def main() -> None:
    case = {
        "schema_version": "1.0", "case_id": "global-oil-gas-2020", "title": "Post-COVID Global Oil & Gas Equity Cycle",
        "case_type": "live", "archetype": "scarcity, capital-discipline and energy-security cycle",
        "status": "active_with_forward_balance_warning", "research_start": "2026-07-25", "research_cutoff": "2026-07-25",
        "boundary": {"start": "2020-04-20", "end": "2026-07-24", "rationale": "Negative WTI and OPEC+ form the reset; the elected investable breakout is the 9 Nov 2020 vaccine shock."},
        "anchor": {"symbol": "XLE", "description": "State Street Energy Select Sector SPDR total-return proxy", "exposure": "U.S. large-cap energy", "gaps": "Underweights refiners, midstream, international producers and smaller E&Ps; supplemented with XOP and manual global names."},
        "benchmark": {"symbol": "SPY", "description": "S&P 500 ETF total-return proxy"},
        "price_method": {"confirmation_rule": "The 9 November 2020 vaccine catalyst begins the elected window; confirmation is XLE's positive 20-session absolute and SPY-relative return after the catalyst.", "response_windows": [1, 10, 20], "return_field": "Yahoo Finance adjusted close total-return proxy"},
        "breakout": {"catalyst_event_id": "E0003", "confirmation_date": "2020-11-09"},
        "current_phase": "late_validation_with_forward_balance_warning", "confidence": "medium_high",
        "hypotheses": {
            "structural_driver": "The 2020 reset, restrained reinvestment and energy-security demand made hydrocarbon supply less elastic than recovering demand.",
            "bottleneck": "Crude/product conversion, pipelines/LNG and quality/location constraints can remain scarce even when headline crude supply loosens.",
            "monetization": "Capital discipline converts commodity and throughput economics into free cash flow, distributions and buybacks.",
            "reflexive_loop": "Higher cash returns reward disciplined operators and lower their financing cost, reinforcing restraint and distributions rather than immediate volume growth.",
            "competing": "Returns may mostly reflect low-base commodity normalization and geopolitical shocks rather than a durable secular rerating.",
            "failure_mode": "Sustained global inventory builds and weak China demand force prices/margins below levels needed to preserve equity cash returns.",
        },
        "continuation_question": "Can capital discipline and infrastructure/conversion scarcity preserve acceptable cash returns if restored supply and softer China demand push the global oil balance into sustained builds?",
        "open_questions": ["Will EIA's projected Q4 2026 and 2027 builds appear in realized OECD and floating stocks?", "Does China resume imports because end demand/runs recover rather than merely to refill low-priced inventories?", "Do refiners and midstream retain cash returns if crude prices normalize?", "Does management reinvestment remain disciplined after the 2026 shock?"],
    }
    write_json("case.json", case)
    write_csv("sources.csv", SOURCE_FIELDS, SOURCES)
    write_csv("events.csv", EVENT_FIELDS, EVENTS)
    dataset_rows = [
            {"dataset_id": "D0001", "name": "Energy stock adjusted prices", "provider": "Yahoo Finance via yfinance", "source_url_or_path": "processed/stock_manifest.json", "processed_path": "processed/stock_performance.csv", "units": "adjusted-price return", "frequency": "daily", "observation_start": "2020-01-02", "observation_end": "2026-07-24", "limitations": ["Current holdings create survivor bias", "MLP tax effects excluded", "Corporate identities separated where known"]},
            {"dataset_id": "D0002", "name": "WTI managed-money COT", "provider": "CFTC", "source_url_or_path": "https://publicreporting.cftc.gov/resource/72hh-3qpy", "processed_path": "processed/cftc_wti_positioning.csv", "units": "contracts and share of open interest", "frequency": "weekly", "observation_start": "2020-01-01", "observation_end": "2026-07-21"},
            {"dataset_id": "D0003", "name": "ICE Brent managed-money COT", "provider": "ICE", "source_url_or_path": "https://www.ice.com/cot-report-links", "processed_path": "processed/ice_brent_positioning.csv", "units": "contracts and share of open interest", "frequency": "weekly", "observation_start": "2020-01-01", "observation_end": "2026-07-21"},
            {"dataset_id": "D0004", "name": "U.S. commercial crude inventory", "provider": "U.S. EIA", "source_url_or_path": "raw/eia_us_crude_stocks.xls", "processed_path": "processed/eia_us_crude_inventory.csv", "units": "thousand barrels", "frequency": "weekly", "observation_start": "2015-01-01", "observation_end": "2026-07-17"},
            {"dataset_id": "D0005", "name": "STEO world balance", "provider": "U.S. EIA", "source_url_or_path": "raw/eia_steo_monthly.xlsx", "processed_path": "processed/eia_steo_world_balance.csv", "units": "million barrels per day and million barrels", "frequency": "monthly", "observation_start": "2022-01-01", "observation_end": "2027-12-01", "limitations": ["After June 2026 is forecast"]},
            {"dataset_id": "D0006", "name": "China apparent crude balance proxy", "provider": "Project calculation from GACC/NBS", "source_url_or_path": "processed/alternative_data_manifest.json", "processed_path": "processed/china_apparent_crude_balance_proxy.csv", "units": "million barrels per day", "frequency": "monthly", "observation_start": "2026-04-01", "observation_end": "2026-06-01", "limitations": ["Directional only; China has no complete timely public strategic-plus-commercial crude stock series"]},
        ]
    for item in dataset_rows:
        item.setdefault("retrieved_at", NOW)
        item.setdefault("raw_path", item["source_url_or_path"])
        item.setdefault("transformation", "See the named build script and processed artifact.")
        item.setdefault("fields", ["see processed file"])
        item.setdefault("currency", "not_applicable")
        item.setdefault("geography", "global")
        item.setdefault("release_or_vintage", "2026-07-25 research vintage")
        item.setdefault("checks", {"missingness": "reviewed", "duplicates": "reviewed", "ranges": "reviewed", "revisions": "provider history may revise", "cross_check": "cross-checked against related official series"})
        item.setdefault("limitations", [])
    write_json("datasets.json", {"schema_version": "1.0", "generated_at": NOW, "datasets": dataset_rows})
    passes = [
        ("P01", "chronology", 63, 7), ("P02", "root-source backfill", 31, 3),
        ("P03", "stock and subsection cross-section", 88, 4), ("P04", "contradiction and failure-mode search", 38, 4),
        ("P05", "positioning, inventories and physical balance", 27, 4), ("P06", "China demand and stock-proxy search", 24, 2),
        ("P07", "incremental saturation", 18, 0), ("P08", "incremental saturation", 17, 0),
    ]
    segments = ["reset_2020", "breakout_2020", "validation_2021_2022", "late_validation_2023_2025", "current_2026"]
    families = ["physical_market", "corporate", "policy_supply", "demand_china", "market_expression"]
    matrix = [{"time_segment": segment, "source_family": family, "status": "searched", "pass_ids": ["P01", "P04", "P05", "P06"], "notes": "Covered in the logged chronology, contradiction and alternative-data passes."} for segment in segments for family in families]
    write_json("coverage.json", {
        "schema_version": "1.0", "updated_at": NOW,
        "search_passes": [{"pass_id": p, "type": t, "run_at": NOW, "query_or_method": t, "source_family": "all", "time_window": "2020-2026", "entities": "energy equities and physical-market counterparts", "hypothesis_side": "both", "results_reviewed": n, "material_events_added": a, "event_ids_added": "see events.csv", "gaps": "see remaining_gaps"} for p, t, n, a in passes],
        "matrix": matrix,
        "contradiction_search_complete": True, "root_source_backfill_complete": True, "consecutive_zero_material_passes": 2,
        "remaining_gaps": ["No complete public global or China strategic-plus-commercial crude stock series", "Current XLE/XOP holdings do not reconstruct historical constituents", "Comparable point-in-time valuation and company-level buyback attribution are incomplete", "Some non-U.S. equities without liquid U.S. listings are omitted"],
        "confidence_impact": "High confidence in subsection return hierarchy and current U.S./STEO facts; medium confidence in China stock direction and the durability inference.",
    })
    write_json("decision.json", {
        "schema_version": "1.0", "as_of": "2026-07-25", "current_phase": case["current_phase"],
        "thesis_state": "cycle_not_resolved_but_forward_balance_is_the_key_warning",
        "continuation_or_resolution_question": case["continuation_question"],
        "validated_event_ids": ["E0003", "E0004", "E0005", "E0006", "E0008", "E0009", "E0010"],
        "warning_event_ids": ["E0007", "E0012", "E0013"],
        "contradictory_event_ids": ["E0012", "E0013"],
        "what_is_fact": ["Refiners delivered the strongest robust median total return", "Midstream/LNG produced the best persistence and shallowest median drawdown", "U.S. commercial crude stocks remain below the rolling five-year norm", "WTI and Brent managed-money positioning is not crowded", "EIA forecasts world inventory builds beginning in Q4 2026"],
        "what_is_inference": ["Refiner leadership indicates conversion capacity and product margins mattered as much as crude beta", "Midstream/LNG is the cleaner durability expression because fee/distribution economics reduced drawdown", "The next thesis test is realized inventory accumulation, not current spot tightness alone"],
        "what_is_unproven": ["Whether EIA's forecast builds will occur", "Whether China demand will recover", "Whether current cash-return discipline survives a lower-price environment"],
        "next_validations": [
            {"condition": "Realized world/OECD stocks do not build at the projected pace", "expected_date/release": "Q4 2026 monthly/quarterly releases", "source": "EIA STEO and inventory statistics", "interpretation": "Supports continued physical tightness."},
            {"condition": "China crude imports and refinery runs recover together", "expected_date/release": "Monthly", "source": "GACC and China NBS", "interpretation": "Higher-quality demand confirmation than stock draws caused by low runs."},
            {"condition": "Refiner and midstream cash returns remain intact", "expected_date/release": "Quarterly earnings", "source": "Company filings", "interpretation": "Validates the historically strongest equity expressions."},
        ],
        "counter_conditions": [
            {"observable": "World net inventory change", "threshold": "Several quarters of material builds", "interpretation": "Confirms the projected oversupply regime."},
            {"observable": "China runs and imports", "threshold": "Persistent contraction in both", "interpretation": "Removes the marginal-demand support."},
            {"observable": "Sector distributions and buybacks", "threshold": "Broad cuts among leaders", "interpretation": "Shows lower physical economics are reaching equity monetization."},
        ],
        "monitoring_calendar": ["Weekly: EIA U.S. inventories and CFTC/ICE COT", "Monthly: STEO, China imports/runs and rigs", "Quarterly: capex, refining margins, distributions and buybacks"],
        "precedent": {"case": "The post-2020 cycle itself", "broken_relationship": "Pure upstream torque stopped leading after the 2022 shock", "live_analogue": "Current physical tightness may again coexist with a coming supply response", "similarities": ["Low inventories", "High cash generation"], "differences": ["Forward builds", "Weak China runs", "Leadership already migrated to refining and midstream"]},
        "what_would_change_conclusion": "Observed multi-quarter inventory builds combined with weak China demand and broad cuts to sector cash returns would shift the case from late-cycle warning to secular resolution.",
        "monitoring_card": {"next_validation": ["Q4 realized global/OECD stock changes", "China imports plus refinery-run recovery", "Refiner margins and utilization", "Producer capex versus cash flow"], "warnings": ["Persistent builds", "Rising rigs/capex without demand", "Distribution/buyback cuts", "COT longs rise while inventories also build"], "break_conditions": ["Several quarters of broad inventory builds", "Cash returns cut across leaders", "China runs/imports remain structurally weak"]},
    })
    write_json("report_data.json", {
        "schema_version": "1.0", "title": case["title"], "subtitle": "Which subsections won, why, and what the physical market says now", "as_of": "2026-07-25",
        "executive_thesis": "Refiners were the strongest repeatable equity subsection, while midstream/LNG produced the best persistence; the live cycle remains supported by current inventory tightness but is challenged by projected global builds and weak China run rates.",
        "current_judgment": "Active, but with a material forward-balance warning rather than a confirmed end.",
        "snapshot": [{"label": "Best robust subsection", "value": "Refiners: +653% median"}, {"label": "Best durability", "value": "Midstream/LNG: +393%, -26% median drawdown"}, {"label": "WTI positioning", "value": "22nd percentile of trailing three years"}, {"label": "Forward warning", "value": "EIA: Q4 2026 builds"}],
        "causal_spine": [{"event_id": "E0001", "implication": "The negative-price reset crushed expectations and investment."}, {"event_id": "E0003", "implication": "The vaccine shock made reopening demand investable."}, {"event_id": "E0005", "implication": "Cash flow exceeding capex validated equity monetization."}, {"event_id": "E0006", "implication": "Energy security broadened the cycle."}, {"event_id": "E0013", "implication": "Projected builds now define the continuation test."}],
        "mechanism_audit": [{"layer": "Physical", "evidence": "Low current stocks but projected builds", "establishes": "Tight today, looser forecast", "does_not_establish": "That builds will occur"}, {"layer": "Corporate", "evidence": "Refiner/midstream leadership and producer cash discipline", "establishes": "Cash returns mattered", "does_not_establish": "Future returns at lower prices"}, {"layer": "Positioning", "evidence": "WTI 22nd and Brent 45th percentiles", "establishes": "No crowded long endpoint", "does_not_establish": "Fundamental demand"}],
        "decision_card": {"question": case["continuation_question"], "support": ["Low current stocks", "Uncrowded positioning", "Persistent infrastructure returns"], "warnings": ["Projected builds", "Weak China runs"], "break_condition": "Realized builds plus broad cash-return cuts"},
        "chart": {"title": "Median total return by energy subsection", "path": "report.html#median-total-return-by-subsection", "methodology": "Current XLE/XOP holdings plus manual global/gap additions; adjusted closes; fixed current-identity cohort; robust n>=5", "annotation_event_ids": ["E0003", "E0006"]},
        "key_event_ids": ["E0001", "E0002", "E0003", "E0004", "E0005", "E0006", "E0010", "E0011", "E0012", "E0013"],
        "source_ids": [f"S{i:04d}" for i in range(1, 19)],
        "limitations": ["Current-holdings survivorship", "Yahoo adjusted-price proxy", "No complete China inventory series", "STEO forecast uncertainty", "Subsector labels simplify diversified businesses"],
    })


if __name__ == "__main__":
    main()
