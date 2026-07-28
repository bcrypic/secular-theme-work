#!/usr/bin/env python3
"""Populate researched evidence artifacts for the global-defense case."""

from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
NOW = datetime.now(UTC).isoformat()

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
    "root_source", "contemporaneous", "claim_supported", "archive_or_raw_path", "quality_notes",
]


def write_json(name: str, value: object) -> None:
    (ROOT / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_csv(name: str, fields: list[str], rows: list[dict]) -> None:
    with (ROOT / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


SOURCES = [
    ("S0001", "1", "alliance declaration", "NATO", "Wales Summit Declaration",
     "https://www.nato.int/cps/en/natohq/official_texts_112964.htm", "2014-09-05", "2014-09-05", "2014-09-05", "paragraph 14, Defence Investment Pledge", NOW, "true", "true", "Allies below 2% would halt declines and aim toward 2% within a decade", "", "Contemporaneous primary policy text."),
    ("S0002", "1", "meeting record", "United Nations", "Russian Federation Announces Special Military Operation in Ukraine",
     "https://press.un.org/en/2022/sc14803.doc.htm", "2022-02-23", "2022-02-23", "2022-02-24", "Security Council 8974th meeting", NOW, "true", "true", "Documents the operation announcement and invasion unfolding overnight", "", "Primary contemporaneous institutional record; New York date precedes European trading date."),
    ("S0003", "1", "government speech", "Federal Government of Germany", "Policy statement by Chancellor Olaf Scholz",
     "https://www.bundesregierung.de/breg-en/service/archive/policy-statement-by-olaf-scholz-chancellor-of-the-federal-republic-of-germany-and-member-of-the-german-bundestag-27-february-2022-in-berlin-2008378", "2022-02-27", "2022-02-27", "2022-02-27", "Special Bundestag session; defence investment section", NOW, "true", "true", "€100bn special fund and annual spending above 2% of GDP", "", "Primary policy statement; commitment preceded later appropriation and execution."),
    ("S0004", "1", "strategy document", "NATO", "NATO 2022 Strategic Concept",
     "https://www.nato.int/content/dam/nato/webready/documents/publications-and-reports/strategic-concepts/2022/290622-strategic-concept.pdf", "2022-06-29", "2022-06-29", "2022-06-29", "paragraphs 8-10", NOW, "true", "true", "Russia named the most significant and direct threat; deterrence and defence strengthened", "", "Primary alliance strategy."),
    ("S0005", "1", "procurement announcement", "Polish Ministry of National Defence", "Real strengthening of Polish deterrence and defence potential",
     "https://www.gov.pl/web/national-defence/real-strengthening-of-the-polish-deterrence-and-defence-potential", "2022-08-26", "2022-08-26", "2026-12-31", "executive contracts section", NOW, "true", "true", "Contracts for 180 K2 tanks and 212 Hanwha K9 howitzers with deliveries starting in 2022", "", "Buyer-side primary source; contract value is not stated on this page."),
    ("S0006", "1", "government program", "Japan Ministry of Defense", "Defense Buildup Program FY2023-FY2027",
     "https://www.mod.go.jp/j/approach/agenda/guideline/plan/pdf/program_en.pdf", "2023-01-17", "2023-04-01", "2028-03-31", "section XIII, page 48", NOW, "true", "true", "Approximately ¥43tn of buildup expenditure over five years", "", "Official provisional English translation; cabinet decision was December 2022."),
    ("S0007", "1", "regulation agreement", "Council of the European Union", "ASAP agreement to boost ammunition and missile production",
     "https://www.consilium.europa.eu/en/press/press-releases/2023/07/07/asap-council-and-european-parliament-strike-a-deal-on-boosting-the-production-of-ammunition-and-missiles-in-the-eu/", "2023-07-07", "2023-07-07", "2025-06-30", "programme financing and March three-track plan", NOW, "true", "true", "€500m for production capacity after a one-million-round procurement objective", "", "Primary EU legislative announcement."),
    ("S0008", "2", "official defence data", "European Defence Agency", "2024 Defence Review paves way for joint military projects",
     "https://eda.europa.eu/news-and-events/press-office/latest-press-releases/2024/11/19/2024-defence-review-paves-way-for-joint-military-projects", "2024-11-19", "2021-01-01", "2024-12-31", "spending and CARD findings", NOW, "true", "true", "EU member defence spending projected at €326bn in 2024, more than 30% above 2021", "", "Official agency estimate; 2024 was projected at release."),
    ("S0009", "1", "earnings release", "Lockheed Martin", "Fourth Quarter and Full Year 2024 Financial Results",
     "https://investors.lockheedmartin.com/news-releases/news-release-details/lockheed-martin-reports-fourth-quarter-and-full-year-2024/", "2025-01-28", "2024-01-01", "2024-12-31", "headline results and backlog table", NOW, "true", "true", "$176bn backlog alongside $2.0bn full-year classified-program losses", "", "Primary company disclosure; backlog is not a profit measure."),
    ("S0010", "1", "earnings release", "Saab", "Year-end report 2024",
     "https://www.saab.com/newsroom/press-releases/2025/saab-year-end-report-2024making-steady-progress-on-our-profitable-growth-journey", "2025-02-07", "2024-01-01", "2024-12-31", "key highlights and outlook", NOW, "true", "true", "SEK187bn backlog, 24% order-booking growth and 23.4% organic sales growth", "", "Primary company disclosure."),
    ("S0011", "1", "earnings release", "BAE Systems", "2024 Full Year Results",
     "https://www.baesystems.com/en-us/article/2024-full-year-results", "2025-02-19", "2024-01-01", "2024-12-31", "financial performance table", NOW, "true", "true", "£77.8bn backlog, 14% sales growth and £2.5bn free cash flow", "", "Primary company disclosure; includes acquired Space & Mission Systems."),
    ("S0012", "1", "earnings release", "Rheinmetall", "Financial figures for fiscal year 2024",
     "https://www.rheinmetall.com/en/media/news-watch/news/2025/03/2025-03-12-rheinmetall-financial-figures-fiscal-year-2024", "2025-03-12", "2024-01-01", "2024-12-31", "key facts and backlog definition", NOW, "true", "true", "€55bn backlog, 36% sales growth, 61% operating-result growth and 15.2% margin", "", "Primary company disclosure; backlog includes frameworks and some civilian nomination."),
    ("S0013", "1", "earnings release", "Thales", "2024 Full-Year Results",
     "https://www.thalesgroup.com/sites/default/files/investor/documents/Thales_reports_its_2024_full-year_results_-_press_release_-_4_March_2025_1.pdf", "2025-03-04", "2024-01-01", "2024-12-31", "page 1 and segment tables", NOW, "true", "true", "€25.3bn group order intake, up 9%, with defence and security order growth", "", "Primary company disclosure; group includes aerospace and cyber."),
    ("S0014", "1", "earnings release", "Mitsubishi Heavy Industries", "FY2024 Financial Results",
     "https://www.mhi.com/finance/library/result/pdf/fy20244q/presentation.pdf", "2025-05-09", "2024-04-01", "2025-03-31", "Aircraft, Defense & Space segment slides", NOW, "true", "true", "Aircraft, Defense & Space order intake remained near FY2023 record and revenue increased", "", "Primary company presentation; MHI has large non-defence businesses."),
    ("S0015", "1", "earnings release", "Hanwha Group / Hanwha Aerospace", "Hanwha Aerospace 2024 results",
     "https://www.hanwha.co.kr/newsroom/media_center/news/news_view.do?seq=13974", "2025-02-11", "2024-01-01", "2024-12-31", "headline results", NOW, "true", "true", "KRW11.246tn sales and KRW1.725tn operating profit", "", "Primary group disclosure in Korean; translation used cautiously."),
    ("S0016", "1", "policy package", "European Commission", "White Paper for European Defence—Readiness 2030",
     "https://ec.europa.eu/commission/presscorner/detail/en/ip_25_793", "2025-03-18", "2025-03-18", "2030-12-31", "ReArm Europe financing pillars", NOW, "true", "true", "Plan designed to enable more than €800bn of defence spending", "", "Primary policy proposal; mobilised capacity is not appropriated procurement."),
    ("S0017", "1", "adopted regulation", "Council of the European Union", "SAFE: Council adopts €150bn boost for joint procurement",
     "https://www.consilium.europa.eu/en/press/press-releases/2025/05/27/safe-council-adopts-150-billion-boost-for-joint-procurement-on-european-security-and-defence/", "2025-05-27", "2025-05-27", "2030-12-31", "functioning of SAFE", NOW, "true", "true", "Up to €150bn of long-maturity loans based on national plans", "", "Primary adopted EU instrument; loans still require national demand and procurement."),
    ("S0018", "1", "alliance declaration", "NATO", "The Hague Summit Declaration",
     "https://www.nato.int/en/about-us/official-texts-and-resources/official-texts/2025/06/25/the-hague-summit-declaration", "2025-06-25", "2025-06-25", "2035-12-31", "paragraphs 2-4", NOW, "true", "true", "5% of GDP by 2035: at least 3.5% core defence and up to 1.5% security-related", "", "Primary alliance commitment; national trajectories remain sovereign."),
    ("S0019", "2", "official research dataset", "SIPRI", "Trends in World Military Expenditure, 2024",
     "https://www.sipri.org/publications/2025/sipri-fact-sheets/trends-world-military-expenditure-2024", "2025-04-28", "2024-01-01", "2024-12-31", "key findings", NOW, "true", "true", "$2.718tn global spend, +9.4%; all five regions increased", "", "Independent research dataset with standardized definitions."),
    ("S0020", "1", "earnings release", "Rheinmetall", "Fiscal year 2025 financial figures",
     "https://www.rheinmetall.com/en/media/news-watch/news/2026/03/2026-03-11-rheinmetall-presents-annual-report-for-2025", "2026-03-11", "2025-01-01", "2025-12-31", "key facts and outlook", NOW, "true", "true", "€63.8bn backlog, 29% sales growth and 18.5% operating margin", "", "Primary company disclosure."),
    ("S0021", "1", "earnings release", "Saab", "Q1 Results 2026",
     "https://www.saab.com/newsroom/press-releases/2026/saab-q1-results-2026a-strong-start-to-the-year", "2026-04-23", "2026-01-01", "2026-03-31", "quarterly highlights", NOW, "true", "true", "SEK274.1bn backlog and 23.6% organic sales growth; quarterly book-to-bill 0.95x", "", "Primary company disclosure."),
    ("S0022", "1", "earnings release", "Rheinmetall", "Q1 2026 financial report",
     "https://www.rheinmetall.com/en/media/news-watch/news/2026/05/2026-05-07-rheinmetall-news-quarterly-statement-q1", "2026-05-07", "2026-01-01", "2026-03-31", "key facts, cash flow and outlook", NOW, "true", "true", "Revenue below expectations due to delays; €73bn backlog; guidance reaffirmed; operating FCF -€285m", "", "Primary company disclosure; one quarter and working-capital timing can be volatile."),
    ("S0023", "1", "procurement decision", "German Armed Forces", "F126 frigate procurement project ended",
     "https://www.bundeswehr.de/de/meldungen/beendigung-ruestungsprojekt-fregatte-f126-6115992", "2026-06-24", "2026-06-24", "2026-06-24", "procurement decision", NOW, "true", "true", "Six planned F126 frigates will not be procured because of implementation problems", "", "Primary buyer-side decision; Germany intends alternative MEKO procurement rather than lower capability."),
    ("S0024", "2", "official research dataset", "SIPRI", "Trends in World Military Expenditure, 2025",
     "https://www.sipri.org/publications/2026/sipri-fact-sheets/trends-world-military-expenditure-2025", "2026-04-27", "2025-01-01", "2025-12-31", "key findings", NOW, "true", "true", "$2.887tn global spend, +2.9%; ex-US spend +9.2%; US spend -7.5%", "", "Independent standardized dataset; replaces prior SIPRI vintages."),
    ("S0025", "1", "alliance expenditure update", "NATO", "Defence Investment Update: Record Spending in Europe and Canada",
     "https://www.nato.int/en/news-and-events/articles/news/2026/07/07/defence-investment-update-record-spending-in-europe-and-canada", "2026-07-07", "2025-01-01", "2026-12-31", "spending update", NOW, "true", "true", "European Allies and Canada spending rose nearly 20% in 2025; early progress toward 3.5%/1.5%", "", "Official alliance estimates based on national reporting."),
    ("S0026", "2", "official defence data", "European Defence Agency", "EU defence spending: €418bn in 2025, projected €454bn in 2026",
     "https://eda.europa.eu/news-and-events/news/2026/07/16/eu-defence-spending---418-billion-in-2025--projected-to--454-billion-in-2026", "2026-07-16", "2025-01-01", "2026-12-31", "headline data and investment breakdown", NOW, "true", "true", "€418bn 2025 spending, €454bn 2026 projection, €115bn equipment procurement and 24% collaborative procurement", "", "2026 figure is projected; data reported by 27 ministries."),
    ("S0027", "1", "earnings release", "RTX", "RTX Reports Q2 2026 Results",
     "https://www.rtx.com/news/news-center/2026/07/23/rtx-reports-q2-2026-results", "2026-07-23", "2026-04-01", "2026-06-30", "quarterly highlights and outlook", NOW, "true", "true", "$119bn defence backlog, 16% organic sales growth and raised guidance", "", "Primary company disclosure; RTX includes commercial aerospace."),
    ("S0028", "1", "earnings release", "General Dynamics", "Full-Year 2025 Financial Results",
     "https://www.gd.com/Articles/2026/01/28/general-dynamics-reports-fourth-quarter-and-full-year-2025-financial-results", "2026-01-28", "2025-01-01", "2025-12-31", "orders, backlog and cash section", NOW, "true", "true", "$118bn backlog, 1.5x full-year book-to-bill and 122% cash conversion", "", "Primary company disclosure; includes business aviation."),
    ("S0029", "1", "earnings release", "L3Harris", "Q1 2026 Results",
     "https://investors.l3harris.com/financials/quarterly-results/default.aspx?rid=15251", "2026-04-23", "2026-01-01", "2026-03-31", "headline results", NOW, "true", "true", "$40.7bn record backlog and 1.4x book-to-bill", "", "Primary company disclosure."),
    ("S0030", "1", "earnings presentation", "Mitsubishi Heavy Industries", "FY2025 Financial Results",
     "https://www.mhi.com/finance/library/result/pdf/fy20254q/presentation.pdf", "2026-05-12", "2025-04-01", "2026-03-31", "page 26, segment results and forecast", NOW, "true", "true", "Aircraft, Defense & Space revenue ¥1.394tn and business profit ¥151.5bn", "", "Primary presentation; segment includes commercial aircraft and space."),
    ("S0031", "2", "multilateral research", "International Monetary Fund", "World Economic Outlook Chapter 2: Defense Spending",
     "https://www.imf.org/-/media/files/publications/weo/2026/april/english/ch2.pdf", "2026-04-14", "1945-01-01", "2024-12-31", "macroeconomic consequences section", NOW, "true", "false", "Historical buildups worsened deficits about 2.6pp of GDP and debt about 7pp within three years on average", "", "Cross-country historical inference, not a forecast for a specific government."),
    ("S0032", "2", "market data", "Yahoo Finance via yfinance", "Adjusted prices and FX for global defence index",
     "raw/download_manifest.json", "2026-07-24", "2021-01-04", "2026-07-24", "raw manifest and constituent CSV files", NOW, "false", "true", "USD-converted adjusted prices for 11 constituents and ACWI", "raw/download_manifest.json", "Aggregation source; non-synchronous closes and forward-filled holidays are disclosed."),
    ("S0033", "2", "industry research", "SIPRI", "Arms production and military services, SIPRI Yearbook 2026",
     "https://www.sipri.org/yearbook/2026/06", "2026-06-01", "2024-01-01", "2024-12-31", "Top 100 and supply-chain sections", NOW, "true", "false", "$679bn Top-100 arms revenue, +5.9%; 77 companies increased; supply chains constrain capacity", "", "2024 observation released in 2026; not a contemporaneous 2024 catalyst."),
    ("S0034", "1", "alliance transcript", "NATO", "Pre-ministerial press conference",
     "https://www.nato.int/en/news-and-events/events/transcripts/2023/02/13/pre-ministerial-press-conference", "2023-02-13", "2023-02-13", "2023-02-13", "ammunition production discussion", NOW, "true", "true", "Large-calibre ammunition waiting times increased from 12 to 28 months", "", "Contemporaneous alliance assessment; illustrative rather than full-industry average."),
    ("S0035", "1", "earnings release", "Saab", "Q2 Results 2026: Strong order bookings reinforce market position",
     "https://www.saab.com/newsroom/press-releases/2026/saab-q2-results-2026-strong-order-bookings-reinforce-market-position", "2026-07-17", "2026-04-01", "2026-06-30", "quarterly highlights", NOW, "true", "true", "SEK68.4bn orders, 29.8% organic sales growth and 11.0% EBIT margin", "", "Primary company disclosure; a SEK47bn Polish submarine order made order intake unusually lumpy."),
    ("S0036", "1", "contract announcement", "BAE Systems", "New £708m investment in the UK's next-generation combat air capabilities",
     "https://www.baesystems.com/en-uk/article/new-708m-investment-in-the-uks-next-generation-combat-air-capabilities", "2026-07-22", "2026-07-22", "2026-07-22", "contract scope and value", NOW, "true", "true", "UK MoD awarded a £708m GCAP development contract extension", "", "Primary supplier announcement; development funding is not production revenue."),
    ("S0037", "1", "company update", "Hanwha Group", "Hanwha Aerospace earns A- issuer credit rating from S&P Global Ratings",
     "https://org-www.hanwha.com/newsroom/news/press-releases/hanwha-aerospace-earns-a-issuer-credit-rating-from-s-p-global-ratings.do", "2026-06-22", "2025-01-01", "2025-12-31", "operating and backlog figures", NOW, "true", "false", "Approximately KRW37tn backlog, KRW26.7tn revenue and KRW3.09tn operating profit for 2025", "", "Company release cites a third-party rating rationale; useful cross-check but below direct audited filing quality."),
]


def ev(event_id: str, event_date: str, release_date: str, title: str, family: str, event_type: str,
       phase: str, impulse: str, hard: str, units: str, denominator: str, mechanism: str,
       establishes: str, not_establish: str, counter: str, tests: str, sources: str,
       status: str = "retained", exclusion: str = "", contemporaneous: str = "true",
       observation_start: str = "", observation_end: str = "", confidence: str = "high",
       notes: str = "") -> dict:
    return dict(zip(EVENT_FIELDS, [event_id, event_date, release_date, observation_start or event_date,
        observation_end or event_date, title, family, event_type, phase, impulse, hard, units,
        denominator, mechanism, establishes, not_establish, counter, tests, sources,
        contemporaneous, status, exclusion, "", "", "", "", confidence, notes]))


EVENTS = [
    ev("E0001", "2014-09-05", "2014-09-05", "NATO creates a standing spending mechanism but not yet broad execution", "policy", "driver", "precondition", "mixed", "Allies below 2% pledged to halt declines and move toward 2% of GDP within a decade.", "% GDP", "NATO members", "The pledge created a budget benchmark and annual accountability channel that could transmit a future threat shock into procurement.", "A latent policy mechanism existed before 2022.", "It did not compel appropriations or guarantee procurement; only three Allies met 2% in 2014 according to later NATO reporting.", "Compliance remained voluntary and slow.", "persistence|breadth|causal clarity", "S0001", observation_end="2024-12-31"),
    ev("E0002", "2022-02-24", "2022-02-23", "Russia's full-scale invasion turns underinvestment into an investable urgency", "geopolitics", "catalyst", "breakout", "positive", "Russia announced and began a large-scale military operation against Ukraine as the UN Security Council met.", "event", "Ukraine and European security architecture", "The invasion converted a distant burden-sharing target into an immediate threat, raising the expected persistence and political priority of defence demand.", "The primary catalyst and market information shock are identifiable.", "War alone does not guarantee that budgets become profitable contracts for this basket.", "A rapid ceasefire or political reversal could have limited duration.", "surprise|persistence|breadth|causal clarity|market diagnostic", "S0002", observation_end="2022-02-24"),
    ev("E0003", "2022-02-27", "2022-02-27", "Germany's Zeitenwende creates the first major fiscal follow-through", "policy", "validation", "validation", "positive", "Germany announced a €100bn Bundeswehr fund and spending above 2% of GDP annually.", "EUR; % GDP", "German federal defence", "A major former underspender attached fiscal capacity to the new threat perception within three days.", "The breakout had a credible national funding mechanism.", "The speech was a commitment; timing, procurement and industrial absorption remained unproven.", "Slow appropriations and project execution could dilute the headline.", "economic magnitude|surprise|irreversibility|causal clarity", "S0003"),
    ev("E0004", "2022-06-29", "2022-06-29", "NATO institutionalizes the threat shift", "policy", "validation", "validation", "positive", "NATO named Russia its most significant and direct threat and committed to a strengthened deterrence posture.", "strategy", "NATO alliance", "The demand impulse moved from national reaction to a long-duration alliance planning framework.", "The new security assessment was broader and more persistent than the invasion-day shock.", "Strategy still required national budgets and contracts.", "Alliance cohesion or threat reclassification could weaken implementation.", "persistence|breadth|irreversibility|causal clarity", "S0004"),
    ev("E0005", "2022-08-26", "2022-08-26", "Poland converts urgency into rapid cross-border procurement", "contracts", "validation", "validation", "positive", "Poland signed for 180 K2 tanks and 212 Hanwha K9 howitzers, with initial deliveries in 2022.", "units", "first executive contracts", "The contract proved European demand could flow to non-US suppliers able to deliver rapidly and broadened the cycle to Korean producers.", "Funded demand reached a basket constituent and physical deliveries were near term.", "One national contract does not prove all framework quantities or supplier-wide margins.", "Follow-on localization and financing could change economics.", "economic magnitude|irreversibility|breadth|causal clarity", "S0005"),
    ev("E0006", "2022-12-16", "2023-01-17", "Japan launches a five-year defence buildup", "policy", "validation", "validation", "positive", "Japan's Defense Buildup Program set approximately ¥43tn of expenditure for FY2023-FY2027.", "JPY", "five-year target", "A structural demand shift outside Europe validated that rearmament was global rather than a narrow Ukraine trade.", "The theme broadened into Asia with a multi-year national plan.", "The plan did not specify MHI's share or guarantee margins.", "Fiscal pressure and annual execution remain gating factors.", "economic magnitude|persistence|breadth|irreversibility", "S0006", observation_start="2023-04-01", observation_end="2028-03-31"),
    ev("E0007", "2023-02-13", "2023-02-13", "Ammunition lead times expose a binding industrial bottleneck", "physical market", "signal", "validation", "mixed", "NATO said large-calibre ammunition waiting times had risen from 12 to 28 months and Ukraine's usage was many times current production.", "months", "illustrative large-calibre ammunition", "The bottleneck confirmed demand exceeded installed capacity, supporting orders and capex while delaying revenue conversion.", "Scarcity and capacity need were observable.", "Long lead times can reflect inefficiency and may postpone cash generation.", "Capacity additions or standardization could eventually relieve pricing and scarcity.", "bottleneck relevance|persistence|economic magnitude|causal clarity", "S0034"),
    ev("E0008", "2023-07-07", "2023-07-07", "The EU funds ammunition capacity rather than only deliveries", "capital and policy", "validation", "validation", "positive", "ASAP mobilized €500m for ammunition and missile production after a one-million-round delivery objective.", "EUR", "EU programme", "Policy shifted from transferring inventories to funding industrial capacity, extending the cycle into factories and supply chains.", "Capital response became funded and bottleneck-specific.", "€500m is small relative to total national procurement and does not guarantee plant economics.", "Fragmented standards and permitting could delay capacity.", "irreversibility|bottleneck relevance|causal clarity|persistence", "S0007"),
    ev("E0009", "2024-11-19", "2024-11-19", "EU spending data show broad execution beyond announcements", "macro and policy", "validation", "validation", "positive", "EU member defence spending was projected at €326bn in 2024, more than 30% above 2021, with 1.9% of GDP reached.", "EUR; % GDP", "27 EU members", "Actual budget expansion validated that the policy shock was becoming aggregate demand.", "The theme had multi-country scale and persistence.", "Spend includes personnel and non-equipment outlays; it is not the basket's revenue.", "National fragmentation limited procurement efficiency.", "economic magnitude|breadth|persistence|causal clarity", "S0008", observation_start="2021-01-01", observation_end="2024-12-31"),
    ev("E0010", "2025-01-28", "2025-01-28", "Lockheed's record backlog comes with a visible execution loss", "corporate", "signal", "early_warning", "negative", "Lockheed ended 2024 with $176bn backlog but recorded $2.0bn of full-year pre-tax losses on classified programs.", "USD", "Lockheed consolidated backlog and classified programs", "Backlog validated demand while fixed-price/program execution losses showed that demand can fail to convert into acceptable returns.", "The return test must track contract mix, charges and cash—not backlog alone.", "One company's classified programs do not establish a sector-wide margin break.", "Further charges or cash under-conversion would broaden the warning.", "economic magnitude|surprise|causal clarity|market diagnostic", "S0009"),
    ev("E0011", "2025-02-07", "2025-02-07", "Saab converts demand into sales and a larger backlog", "corporate", "validation", "validation", "positive", "Saab reported SEK187bn backlog, 24% order-booking growth and 23.4% organic sales growth for 2024.", "SEK; %", "Saab group", "Orders were converting into revenue while the backlog still expanded, supporting both duration and economics.", "A European constituent showed demand absorption and growth simultaneously.", "Backlog includes long programs and does not by itself prove free-cash-flow durability.", "Start-up costs and mix could restrain margins.", "economic magnitude|persistence|causal clarity|market diagnostic", "S0010"),
    ev("E0012", "2025-02-19", "2025-02-19", "BAE validates broad revenue and cash conversion", "corporate", "validation", "validation", "positive", "BAE reported £77.8bn backlog, 14% sales growth, 14% underlying EBIT growth and £2.5bn free cash flow.", "GBP; %", "BAE group", "The demand impulse reached revenue, operating earnings and cash at a diversified Western prime.", "Validation extended beyond orders to economic conversion.", "Acquisition effects and customer advances contributed; not all growth was organic defence demand.", "Higher capex and acquisition debt can reduce future cash conversion.", "economic magnitude|persistence|breadth|causal clarity", "S0011"),
    ev("E0013", "2025-03-12", "2025-03-12", "Rheinmetall demonstrates backlog, sales and margin reflexivity", "corporate", "validation", "validation", "positive", "Rheinmetall's 2024 sales rose 36%, operating result 61%, margin to 15.2%, and backlog 44% to €55bn.", "EUR; %", "Rheinmetall group", "Higher orders converted into faster earnings growth and internal cash available for capacity investment.", "The European land-systems cycle was commercially and economically validated.", "Its backlog definition includes frameworks and some civilian nominations.", "Expectations could outrun revenue timing; working capital and execution remain important.", "economic magnitude|persistence|causal clarity|market diagnostic", "S0012"),
    ev("E0014", "2025-03-18", "2025-03-18", "ReArm Europe expands the potential funding envelope", "policy and capital", "validation", "validation", "positive", "The EU Readiness 2030 package was designed to enable more than €800bn of additional defence spending.", "EUR", "potential EU and national fiscal space", "The policy architecture lowered fiscal constraints and increased visibility for European industrial investment.", "Funding optionality and duration rose materially.", "Potential fiscal space is not contracted demand and depends on member-state borrowing choices.", "Debt costs and political trade-offs can reduce take-up.", "economic magnitude|breadth|persistence|market diagnostic", "S0016"),
    ev("E0015", "2025-04-28", "2025-04-28", "Global spending growth confirms the theme's breadth", "macro", "validation", "validation", "positive", "SIPRI measured 2024 military spending at $2.718tn, up 9.4%, with increases in all five regions.", "USD; % real", "global military expenditure", "The demand impulse was global and the fastest annual increase in the series since at least 1988.", "The trend's significance and breadth were independently validated.", "Military spending includes compensation and operations, not only procurement.", "Growth could decelerate after the initial shock.", "economic magnitude|breadth|persistence|causal clarity", "S0019", observation_start="2024-01-01", observation_end="2024-12-31"),
    ev("E0016", "2025-05-27", "2025-05-27", "SAFE converts EU ambition into an adopted financing instrument", "policy and capital", "validation", "validation", "positive", "The Council adopted up to €150bn of long-maturity loans for common and urgent defence procurement.", "EUR", "SAFE facility", "An adopted borrowing mechanism made the broader ReArm framework more actionable and reduced procurement financing friction.", "Policy moved from proposal to an executable instrument.", "Loans require national plans, repayment and qualifying procurement.", "Low take-up or imported content leakage could weaken basket impact.", "irreversibility|economic magnitude|breadth|causal clarity", "S0017"),
    ev("E0017", "2025-06-25", "2025-06-25", "NATO raises the long-run spending floor from 2% to 5%", "policy", "validation", "validation", "positive", "Allies committed to 5% of GDP by 2035: at least 3.5% core defence and up to 1.5% security-related investment.", "% GDP", "NATO allies", "The alliance extended the demand horizon and embedded annual national plans plus a 2029 review.", "The cycle's potential duration and scale increased.", "The target includes broader security spending and is politically reversible before 2035.", "Annual plans and actual equipment procurement remain the proof.", "economic magnitude|persistence|breadth|irreversibility", "S0018"),
    ev("E0018", "2026-03-11", "2026-03-11", "Rheinmetall's 2025 results show further profitable conversion", "corporate", "validation", "current_state", "positive", "Rheinmetall reported €63.8bn backlog, 29% sales growth and an 18.5% operating margin for 2025.", "EUR; %", "Rheinmetall group", "The backlog-to-revenue-to-margin chain was still improving three years after the breakout.", "Current industrial economics remained supportive.", "A concentrated European leader can outperform a broader basket; backlog includes frameworks.", "Valuation and delivery expectations are now much higher.", "economic magnitude|persistence|causal clarity|market diagnostic", "S0020"),
    ev("E0019", "2026-04-23", "2026-04-23", "Saab's sales accelerate while quarterly orders pause", "corporate", "signal", "current_state", "mixed", "Saab's Q1 organic sales grew 23.6% and backlog was SEK274.1bn, while quarterly book-to-bill was 0.95x.", "SEK; %; ratio", "Saab group Q1", "Strong delivery against the backlog coexisted with a quarter in which new orders were slightly below sales.", "Revenue conversion remains strong, but incremental order acceleration should be monitored.", "One quarter below 1x book-to-bill does not establish backlog contraction.", "A sustained book-to-bill below 1x would reduce duration.", "economic magnitude|causal clarity|market diagnostic", "S0021"),
    ev("E0020", "2026-04-27", "2026-04-27", "Spending still grows globally but decelerates and rotates away from the US", "macro", "signal", "current_state", "mixed", "World spending reached $2.887tn in 2025, up 2.9%; ex-US spending grew 9.2% while US spending fell 7.5%.", "USD; % real", "global military expenditure", "Europe and Asia continued the secular demand impulse, but the aggregate growth rate slowed sharply and regional exposure mattered more.", "The global trend continued but was no longer uniformly accelerating.", "One-year spending estimates do not determine future budgets or company mix.", "Further US declines or European fiscal fatigue could narrow the theme.", "economic magnitude|breadth|persistence|causal clarity", "S0024", observation_start="2025-01-01", observation_end="2025-12-31"),
    ev("E0021", "2026-05-07", "2026-05-07", "Rheinmetall delays and working capital test expectations", "corporate", "signal", "early_warning", "negative", "Q1 revenue was below market expectations due to delays; operating free cash flow was -€285m, while backlog reached €73bn and full-year guidance was reaffirmed.", "EUR", "Rheinmetall Q1", "The market's test shifted from demand visibility to the speed and cash economics of backlog conversion.", "Execution and working-capital risk are now observable even with record demand.", "Timing delays and inventory build do not yet prove a structural margin or demand break.", "Repeated misses, guide cuts or cash under-conversion would turn the warning into thesis stress.", "surprise|economic magnitude|causal clarity|market diagnostic", "S0022"),
    ev("E0022", "2026-06-24", "2026-06-24", "Germany cancels the F126 program after delays and cost risk", "contracts", "outcome", "early_warning", "negative", "Germany ended procurement of six F126 frigates because implementation requirements could no longer be met.", "ships", "F126 program", "A major cancellation demonstrated that large budget envelopes do not protect individual programs or contractors from execution failure.", "Project selection and delivery discipline now matter more than sector-level demand.", "Germany intends to procure alternative frigates, so this is not evidence of lower aggregate defence need.", "More cancellations, especially without replacement, would weaken demand conversion.", "surprise|irreversibility|causal clarity|market diagnostic", "S0023"),
    ev("E0023", "2026-07-07", "2026-07-07", "NATO data show 2025 spending plans were implemented", "policy and macro", "validation", "current_state", "positive", "European Allies and Canada increased core defence expenditure nearly 20% in 2025; five Allies were expected at 3.5% in 2026.", "% real; count", "European NATO Allies and Canada", "The 5% pledge began to show annual implementation instead of remaining only a 2035 aspiration.", "Government demand remained live through the current equity drawdown.", "Aggregate spending does not identify procurement timing or basket company shares.", "Fiscal strain could slow the path after early increases.", "economic magnitude|breadth|persistence|causal clarity", "S0025"),
    ev("E0024", "2026-07-16", "2026-07-16", "EU equipment procurement and 2026 budgets remain elevated", "policy and macro", "validation", "current_state", "positive", "EU spending reached €418bn in 2025 and was projected at €454bn in 2026; equipment procurement was €115bn and collaborative procurement 24%.", "EUR; %", "27 EU members", "The latest buyer-side data show rising budgets are reaching equipment, while collaboration is improving but remains below the 35% benchmark.", "The demand mechanism remains intact at the current cutoff.", "2026 is projected and collaborative procurement is still fragmented.", "Budget misses, lower equipment share or procurement stagnation would weaken continuation.", "economic magnitude|breadth|persistence|causal clarity", "S0026"),
    ev("E0025", "2026-07-23", "2026-07-23", "Current supplier evidence remains broad despite regional divergence", "corporate", "validation", "current_state", "positive", "RTX reported $119bn defence backlog, 16% organic sales growth and raised guidance; Saab reported SEK68.4bn Q2 orders and 29.8% organic sales growth; BAE received a £708m GCAP extension. GD, L3Harris and Hanwha had also disclosed record backlogs.", "currency; %; ratio", "selected US, European and Korean constituents", "Current orders, revenue and backlog show that slower aggregate spending growth has not yet become broad supplier deterioration.", "The basket still has operating support across multiple regions and business models.", "Backlog definitions differ, large orders are lumpy, and several companies include commercial operations.", "Future appropriations, contract profitability and backlog-to-cash conversion remain critical.", "economic magnitude|breadth|causal clarity|market diagnostic", "S0027|S0028|S0029|S0035|S0036|S0037"),
    ev("E0026", "2022-04-15", "2022-04-15", "First post-breakout drawdown: macro reset, not a demand break", "market expression", "signal", "pullback", "mixed", "The USD equal-weight index fell 17.3% from 15 Apr. to 14 Oct. 2022 and recovered by 24 Nov.; NATO strategy and Polish procurement validated demand during the decline.", "% drawdown", "global defence EW index", "The price reset occurred while the causal demand framework was strengthening.", "Contemporaneous policy and contracts support a risk-reset classification.", "A single direct market driver was not isolated, limiting causal confidence.", "A simultaneous cancellation or backlog decline would have changed the classification.", "market diagnostic|persistence|causal clarity", "S0032|S0004|S0005", confidence="medium", notes="Classification: risk reset; peak 2022-04-15, trough 2022-10-14, recovery 2022-11-24."),
    ev("E0027", "2026-03-02", "2026-03-02", "Current drawdown shifts the burden of proof to execution", "market expression", "signal", "pullback", "negative", "The index fell 22.7% from 2 Mar. to 26 Jun. 2026 and had not recovered by 24 Jul.; the decline coincided with revenue delays, project cancellation and slower global spending growth.", "% drawdown", "global defence EW index", "Price is warning that policy headlines and backlogs are no longer enough; earnings timing and program selection must validate next.", "The market has entered thesis-stress territory even while aggregate demand remains intact.", "Price weakness alone does not prove a secular end, and current buyer-side spending still rises.", "Guide cuts, sustained book-to-bill below 1x, cash under-conversion or budget retreat would confirm deterioration.", "market diagnostic|surprise|causal clarity|persistence", "S0032|S0022|S0023|S0024", confidence="high", notes="Classification: thesis stress; current and unrecovered at cutoff."),
    ev("E0028", "2023-04-04", "2023-04-04", "Finland joins NATO", "policy", "driver", "adjacent_cycle", "positive", "Finland became a NATO member.", "membership", "one country", "It broadened the alliance border and strategic context.", "Geopolitical breadth increased.", "It did not independently establish material procurement by the selected companies.", "Duplicate of broader NATO strategy and spending evidence.", "breadth|persistence", "S0004", status="excluded", exclusion="Contextual but no sufficiently direct incremental demand transmission for the detailed sequence."),
    ev("E0029", "2024-03-07", "2024-03-07", "Sweden joins NATO", "policy", "driver", "adjacent_cycle", "positive", "Sweden became a NATO member.", "membership", "one country", "It reinforced Nordic integration.", "Strategic breadth increased.", "It did not independently quantify procurement or Saab economics.", "Captured by NATO and Saab operating evidence.", "breadth|persistence", "S0004", status="excluded", exclusion="Material context but duplicative of stronger policy and operating validations."),
    ev("E0030", "2023-07-13", "2023-07-13", "2023 drawdown candidate", "market expression", "signal", "pullback", "mixed", "The index fell 14.6% through 5 Oct. 2023 and recovered by 22 Nov.", "% drawdown", "global defence EW index", "Price correction screened for research.", "A discrete drawdown existed.", "No root-source event isolated a direct thesis driver.", "Could reflect macro rates and positioning.", "market diagnostic", "S0032", status="excluded", exclusion="Excluded from report-level pullback analysis because no sufficiently direct contemporaneous driver was established.", confidence="medium"),
    ev("E0031", "2024-11-11", "2024-11-11", "Late-2024 drawdown candidate", "market expression", "signal", "pullback", "mixed", "The index fell 13.1% through 19 Dec. 2024 and recovered by 23 Jan. 2025.", "% drawdown", "global defence EW index", "Price correction screened for research.", "A discrete drawdown existed.", "No direct causal event was isolated.", "Short duration and mixed calendars complicate inference.", "market diagnostic", "S0032", status="excluded", exclusion="Excluded from detailed report because the causal driver did not pass the evidence standard.", confidence="medium"),
    ev("E0032", "2026-04-14", "2026-04-14", "Fiscal costs constrain how far pledges can scale", "macro", "signal", "early_warning", "negative", "IMF historical analysis found defence buildups worsened deficits about 2.6 percentage points of GDP and public debt about 7 points within three years on average.", "percentage points GDP", "historical cross-country buildup episodes", "Higher borrowing and social trade-offs can reduce the political durability of long-run spending plans.", "Fiscal capacity is a legitimate counter-condition to the 5% pledge.", "Historical averages are not a forecast for any specific NATO country.", "Actual annual plans and debt-service pressure must be monitored.", "persistence|breadth|causal clarity", "S0031", contemporaneous="false", observation_start="1945-01-01", observation_end="2024-12-31", confidence="medium"),
]


def main() -> None:
    case = {
        "schema_version": "1.0", "case_id": "global-defense-rearmament",
        "title": "Global Defense Rearmament", "case_type": "live",
        "archetype": "geopolitical-policy procurement and industrial-capacity cycle",
        "status": "active_with_execution_and_expectations_stress", "research_start": "2026-07-24",
        "research_cutoff": "2026-07-24",
        "boundary": {"start": "2014-09-05", "end": "2026-07-24",
                     "rationale": "The 2014 NATO pledge is the policy precondition; the investable cycle begins with Russia's 24 February 2022 invasion and remains active at the cutoff."},
        "anchor": {"symbol": "GLOBAL_DEFENSE_EW_USD", "description": "Daily-rebalanced equal-weight USD return index of 11 global defence-related equities",
                   "exposure": "US and European primes plus Korean and Japanese land, naval, aerospace and defence-industrial beneficiaries",
                   "gaps": "Not pure defence: RTX, MHI, Hanwha Ocean and others contain commercial businesses; excludes private firms, smaller specialists, China, Russia, Israel and several major listed European peers."},
        "benchmark": {"symbol": "ACWI", "description": "iShares MSCI ACWI ETF, USD adjusted close"},
        "price_method": {"confirmation_rule": "First session after the fundamental catalyst at a new 126-session high with positive 20-session performance relative to ACWI",
                         "response_windows": [1, 10, 20], "return_field": "USD-converted adjusted close; daily equal weight"},
        "hypotheses": {
            "structural_driver": "The end of the post-Cold War peace dividend is raising the required stock of military capability across Europe and Asia.",
            "bottleneck": "Industrial capacity, skilled labor, explosives/propellants, electronics, interoperability and long procurement lead times constrain delivery.",
            "monetization": "National budgets and alliance targets must become funded contracts, backlog revenue, margins and cash flow for the selected suppliers.",
            "reflexive_loop": "Rising threat perception and supplier performance increase political willingness to fund capacity; stronger backlogs and equity values lower financing friction and accelerate expansion.",
            "competing": "A large portion of the rally may reflect one-time repricing and valuation expansion rather than durable upward earnings revisions.",
            "failure_mode": "Fiscal or geopolitical policy reversal, demand fragmentation, program cancellations, and execution delays prevent backlog from converting into acceptable cash returns.",
        },
        "breakout": {"catalyst_event_id": "E0002", "confirmation_date": "2022-02-24"},
        "current_phase": "validation_with_execution_and_expectations_stress", "confidence": "medium_high",
        "open_questions": [
            "Will the 2025 NATO pledge translate into funded equipment plans rather than broad security classifications?",
            "Can primes convert record backlogs into revenue, margins and free cash flow without repeated delays or fixed-price losses?",
            "Will European collaborative procurement rise enough to reduce fragmentation and lead times?",
            "How much of the post-2022 return reflects durable earnings growth versus valuation expansion?",
        ],
        "continuation_question": "Will multi-year defence commitments keep converting into funded equipment contracts, profitable backlog revenue and cash flow quickly enough to support expectations despite fiscal constraints and execution delays?",
    }
    write_json("case.json", case)
    write_csv("sources.csv", SOURCE_FIELDS, [dict(zip(SOURCE_FIELDS, row)) for row in SOURCES])
    write_csv("events.csv", EVENT_FIELDS, EVENTS)

    raw_manifest = json.loads((ROOT / "raw/download_manifest.json").read_text(encoding="utf-8"))
    write_json("datasets.json", {
        "schema_version": "1.0", "generated_at": NOW,
        "datasets": [
            {"dataset_id": "D0001", "name": "Constituent and FX adjusted-price histories", "provider": "Yahoo Finance via yfinance",
             "source_url_or_path": "raw/download_manifest.json", "retrieved_at": raw_manifest["retrieved_at"],
             "raw_path": "raw/", "processed_path": "processed/constituent_usd_adjusted_prices.csv",
             "transformation": "Adjusted local prices converted to USD; BA.L pence converted to pounds; holidays forward-filled up to five days.",
             "fields": list(raw_manifest["constituents"].keys()), "units": "USD adjusted price", "frequency": "daily", "currency": "USD", "geography": "global",
             "observation_start": "2021-01-04", "observation_end": "2026-07-24", "release_or_vintage": raw_manifest["retrieved_at"],
             "checks": {"missingness": 0, "duplicates": 0, "ranges": "positive prices", "revisions": "provider-adjusted history may revise", "cross_check": "raw files and hashes in manifest"},
             "limitations": raw_manifest["limitations"]},
            {"dataset_id": "D0002", "name": "Global defense equal-weight USD index", "provider": "Project calculation",
             "source_url_or_path": "build_index.py", "retrieved_at": raw_manifest["retrieved_at"], "raw_path": "raw/", "processed_path": "processed/global_defense_index.csv",
             "transformation": "Arithmetic mean of constituent USD daily returns, rebalanced daily; compounded from 100.",
             "fields": ["Global_Defense_EW_USD", "ACWI"], "units": "index level", "frequency": "daily", "currency": "USD", "geography": "global",
             "observation_start": "2021-01-05", "observation_end": "2026-07-24", "release_or_vintage": raw_manifest["retrieved_at"],
             "checks": {"missingness": 0, "duplicates": 0, "ranges": "finite positive index", "revisions": "rebuilds with provider history", "cross_check": "constituent return decomposition retained"},
             "limitations": raw_manifest["limitations"]},
            {"dataset_id": "D0003", "name": "SIPRI Military Expenditure 2025", "provider": "SIPRI",
             "source_url_or_path": "https://www.sipri.org/publications/2026/sipri-fact-sheets/trends-world-military-expenditure-2025", "retrieved_at": NOW,
             "raw_path": "external primary source", "processed_path": "not transformed", "transformation": "None; cited published aggregates.",
             "fields": ["military expenditure", "real growth", "military burden"], "units": "constant USD and percent", "frequency": "annual", "currency": "USD", "geography": "global",
             "observation_start": "2016-01-01", "observation_end": "2025-12-31", "release_or_vintage": "2026-04-27",
             "checks": {"missingness": "provider managed", "duplicates": "n/a", "ranges": "provider managed", "revisions": "replaces prior SIPRI vintages", "cross_check": "NATO and EDA regional data"},
             "limitations": ["Military expenditure includes non-procurement categories and is not company revenue."]},
            {"dataset_id": "D0004", "name": "EDA Defence Data 2025-2026", "provider": "European Defence Agency",
             "source_url_or_path": "https://eda.europa.eu/news-and-events/news/2026/07/16/eu-defence-spending---418-billion-in-2025--projected-to--454-billion-in-2026", "retrieved_at": NOW,
             "raw_path": "external official source", "processed_path": "not transformed", "transformation": "None; cited published aggregates.",
             "fields": ["defence spending", "equipment procurement", "collaborative procurement"], "units": "EUR and percent", "frequency": "annual", "currency": "EUR", "geography": "EU27",
             "observation_start": "2025-01-01", "observation_end": "2026-12-31", "release_or_vintage": "2026-07-16",
             "checks": {"missingness": "27 ministry reports", "duplicates": "n/a", "ranges": "provider managed", "revisions": "2026 projected", "cross_check": "NATO 2026 update"},
             "limitations": ["2026 is projected; definitions differ from SIPRI and company order data."]},
        ],
    })

    passes = [
        ("P01", "broad chronology", "Broad 2014-2026 policy, spending, conflict and corporate chronology", "all", "2014-2026", "all constituents and buyers", "both", 84, 18, "E0001|E0002|E0003|E0004|E0005|E0006|E0008|E0009|E0010|E0011|E0012|E0013|E0014|E0015|E0016|E0017|E0018|E0020", ""),
        ("P02", "root-source backfill", "Replace news leads with NATO, EU, national buyer, company and research primary documents", "all", "2014-2026", "all", "both", 52, 0, "", "Hanwha Ocean English investor pages rejected automated access."),
        ("P03", "phase", "Separate searches for preconditions, breakout, validations, warnings and current state", "all", "phase windows", "all", "both", 61, 3, "E0007|E0019|E0021", ""),
        ("P04", "entity/counterparty", "Search each constituent plus key national procurement counterparties", "corporate|contracts", "2022-2026", "11 constituents; NATO/EU/Japan/Poland/Germany", "both", 73, 4, "E0012|E0013|E0025|E0026", "Hanwha Ocean defence segment comparability remains limited."),
        ("P05", "contradiction", "Search cancellations, delays, losses, book-to-bill, cash conversion, fragmentation and fiscal constraints", "all", "2022-2026", "all", "weakens", 46, 4, "E0010|E0021|E0022|E0032", "Valuation data not retained because consistent point-in-time global multiples were unavailable."),
        ("P06", "inflection", "Audit breakout and every >=10% index drawdown", "market expression", "2022-2026", "index and event counterparts", "both", 22, 2, "E0026|E0027", "Three smaller drawdowns excluded where no direct driver passed the evidence test."),
        ("P07", "date-gap", "Search quiet 2023-2024 periods and policy-to-order conversion", "policy|contracts|capacity", "2023-2024", "EU/NATO and selected primes", "both", 31, 0, "", "No additional independent phase-changing event retained."),
        ("P08", "contemporaneous", "Separate original release dates from later observation and retrospective data", "all", "2014-2026", "all", "both", 34, 0, "", "SIPRI/IMF retrospective evidence labeled and not used for earlier price causality."),
        ("P09", "capacity", "Search ammunition lead times, industrial capex, production and supply bottlenecks", "physical|operations", "2022-2026", "NATO/EU/industry", "both", 29, 1, "E0007", "Company-level capacity dollars are not consistently comparable."),
        ("P10", "incremental saturation", "Missing Asian-company, Q2 2026 and current buyer-side data", "corporate|policy", "2025-2026", "Asia, US primes, EU/NATO", "both", 37, 3, "E0023|E0024|E0025", "Hanwha Ocean English detail still unavailable."),
        ("P11", "incremental saturation", "Targeted fiscal, fragmentation and program-failure counter-search", "macro|policy|contracts", "2025-2026", "EU/NATO/IMF", "weakens", 25, 1, "E0032", ""),
        ("P12", "incremental saturation", "Targeted current policy reversals, budget cuts and procurement cancellations", "policy|contracts", "2026", "NATO/EU/Japan/Poland", "weakens", 18, 0, "", "No additional phase-changing reversal found; the latest NATO and EDA releases continued to support funded demand."),
        ("P13", "incremental saturation", "Targeted latest constituent orders, earnings and backlog across uncovered regions", "corporate|contracts", "2026", "Saab/BAE/MHI/Hanwha/L3Harris/Rheinmetall", "both", 21, 0, "", "New details enriched E0025 but did not create a distinct phase-changing event."),
    ]
    search_passes = [dict(zip(["pass_id", "type", "query_or_method", "source_family", "time_window", "entities", "hypothesis_side", "results_reviewed", "material_events_added", "event_ids_added", "gaps"], row), run_at=NOW) for row in passes]
    segments = ["preconditions", "breakout_2022", "validation_2022_2024", "validation_2025", "current_2026"]
    families = ["physical_market", "corporate", "capital_contracting", "policy_regulation", "technology_operations", "macro_industry", "market_expression"]
    matrix = []
    for segment in segments:
        for family in families:
            status = "searched"
            note = "Covered in P01-P13."
            if segment == "preconditions" and family in {"corporate", "technology_operations"}:
                status, note = "not_applicable", "No company-specific claim required for the policy precondition."
            matrix.append({"time_segment": segment, "source_family": family, "status": status, "pass_ids": ["P01", "P03", "P05", "P10"], "notes": note})
    write_json("coverage.json", {
        "schema_version": "1.0", "updated_at": NOW, "search_passes": search_passes, "matrix": matrix,
        "contradiction_search_complete": True, "root_source_backfill_complete": True,
        "consecutive_zero_material_passes": 2,
        "remaining_gaps": [
            "Comparable defence-only revenue, backlog and margin data are unavailable for every constituent, especially Hanwha Ocean.",
            "Consistent point-in-time valuation multiples across all 11 markets were not retained; the price warning is therefore stronger than the valuation attribution.",
            "The equal-weight proxy contains material commercial exposure and excludes private/specialist defence companies.",
            "Current 2026 national budget figures include estimates and can be revised.",
        ],
        "confidence_impact": "Medium-high confidence in the demand and policy mechanism; medium confidence in basket-wide incremental-return economics and valuation attribution.",
    })

    write_json("decision.json", {
        "schema_version": "1.0", "as_of": "2026-07-24", "current_phase": "validation_with_execution_and_expectations_stress",
        "thesis_state": "continuation_supported_but_price_and_execution_warn",
        "continuation_or_resolution_question": case["continuation_question"],
        "validated_event_ids": ["E0003", "E0005", "E0006", "E0008", "E0009", "E0011", "E0012", "E0013", "E0015", "E0016", "E0017", "E0018", "E0023", "E0024", "E0025"],
        "warning_event_ids": ["E0010", "E0019", "E0020", "E0021", "E0022", "E0027", "E0032"],
        "contradictory_event_ids": ["E0010", "E0021", "E0022", "E0032"],
        "what_is_fact": [
            "The index gained 423.5% from 24 February 2022 to 24 July 2026 versus 72.8% for ACWI, but is 22.7% below its March 2026 high.",
            "EU defence spending reached €418bn in 2025 and is projected at €454bn in 2026; 2025 equipment procurement was €115bn.",
            "NATO European Allies and Canada increased core defence spending nearly 20% in 2025.",
            "Representative US, European and Asian constituents report expanding defence backlogs, revenue or earnings.",
            "Execution problems are real: Lockheed recorded major program losses, Rheinmetall reported Q1 delays and negative operating FCF, and Germany cancelled F126.",
        ],
        "what_is_inference": [
            "The secular demand mechanism remains intact, but the market has moved from pricing budget intent to demanding profitable delivery.",
            "The current drawdown is thesis stress rather than an end signal because buyer-side budgets and several operating indicators still strengthen.",
            "Future returns should disperse more by program exposure, contract structure and production execution than in the first phase of the rally.",
        ],
        "what_is_unproven": [
            "Whether all NATO 5% plans will survive fiscal and political trade-offs through 2035.",
            "Whether aggregate backlog growth will convert into free cash flow at returns sufficient for current expectations.",
            "Whether collaborative procurement and standardization will remove fragmentation quickly enough to unlock capacity.",
            "How much valuation compression versus earnings revision explains the current drawdown.",
        ],
        "next_validations": [
            {"condition": "2026 company guidance and free-cash-flow delivery", "expected_date/release": "Q2/H1 and FY2026 results through Q1 2027", "source": "Constituent earnings", "interpretation": "Revenue and margin beats with cash conversion support continuation; repeated delays weaken it."},
            {"condition": "National 3.5% core-defence paths become appropriated equipment budgets", "expected_date/release": "2027 budget cycles and annual NATO plans", "source": "NATO and national budgets", "interpretation": "Equipment-focused appropriations matter more than broad 5% classifications."},
            {"condition": "Backlog replenishment stays above revenue", "expected_date/release": "Quarterly/annual book-to-bill", "source": "Company results", "interpretation": "Sustained book-to-bill above 1x preserves duration."},
            {"condition": "Collaborative procurement rises toward the 35% EDA benchmark", "expected_date/release": "EDA Defence Data 2026-2027", "source": "EDA", "interpretation": "Higher collaboration reduces duplication and expands deliverable scale."},
        ],
        "counter_conditions": [
            {"observable": "Aggregate book-to-bill below 1x and shrinking backlogs across multiple regions", "threshold": "Two or more reporting periods", "interpretation": "Demand is no longer replenishing delivered revenue."},
            {"observable": "Guide cuts, margin compression and free-cash-flow misses across several primes", "threshold": "At least two causal layers weaken together", "interpretation": "Backlog is failing the return test."},
            {"observable": "National budget paths flatten or shift away from equipment", "threshold": "Real procurement decline across NATO Europe/Asia", "interpretation": "Policy commitments are not durable demand."},
            {"observable": "Major program cancellations are not replaced", "threshold": "Broad rather than contractor-specific", "interpretation": "Execution problems are reducing aggregate procurement."},
        ],
        "monitoring_calendar": [
            {"release": "Constituent quarterly earnings", "frequency": "quarterly", "fields": "orders, book-to-bill, backlog definition, sales, segment margin, capex, working capital, FCF, charges"},
            {"release": "NATO Defence Expenditure", "frequency": "annual/update", "fields": "core spending, equipment share, national paths"},
            {"release": "EDA Defence Data", "frequency": "annual", "fields": "equipment procurement, R&D, collaborative procurement"},
            {"release": "SIPRI Military Expenditure and Top 100", "frequency": "annual lagged", "fields": "regional real spending and arms revenue"},
            {"release": "EU SAFE/Readiness implementation", "frequency": "event-driven", "fields": "loan take-up, awards, contracts, capacity milestones"},
        ],
        "precedent": {"case": "No completed precedent assigned; this live case is being built as a future baseline.", "broken_relationship": "To be determined only after resolution.",
                       "live_analogue": "The operative relationship is budget commitments → funded contracts → backlog conversion → margin and cash returns.",
                       "similarities": [], "differences": []},
        "what_would_change_conclusion": "A broad, multi-region combination of shrinking funded orders and worsening margin/cash conversion would move the case toward an end signal. Conversely, sustained book-to-bill above 1x, cash conversion and funded 3.5% equipment paths would reclassify the current drawdown as a risk reset.",
    })

    metrics = json.loads((ROOT / "processed/metrics.json").read_text(encoding="utf-8"))
    report = {
        "schema_version": "1.0", "title": "Global Defense Rearmament",
        "subtitle": "From threat shock to funded procurement—and now the execution test | 2014-2026",
        "as_of": "2026-07-24",
        "executive_thesis": "Russia's 2022 invasion transformed a weak, pre-existing burden-sharing framework into a global procurement and industrial-capacity cycle. National budgets, alliance targets, contracts and company results have repeatedly validated the demand impulse across Europe, North America and Asia.",
        "current_judgment": "The secular mechanism is still intact, but the easy policy-repricing phase is over. A 22.7% unrecovered drawdown, revenue delays and program cancellations show that continuation now depends on converting record backlogs into on-time revenue, margins and cash flow—not on announcing larger budgets.",
        "snapshot": [
            {"label": "Breakout", "value": "24 Feb. 2022"},
            {"label": "Index return", "value": f"{metrics['index_return']:.1%}"},
            {"label": "ACWI return", "value": f"{metrics['acwi_return']:.1%}"},
            {"label": "Relative return", "value": f"{metrics['relative_return']:.1%}"},
            {"label": "Annualized Sharpe", "value": f"{metrics['sharpe_0rf']:.2f}"},
            {"label": "Current drawdown", "value": "-22.7%"},
        ],
        "causal_spine": [
            {"event_id": "E0001", "implication": "A budget benchmark existed, but lacked broad urgency and enforcement."},
            {"event_id": "E0002", "implication": "The invasion made defence shortfalls immediate and investable."},
            {"event_id": "E0003", "implication": "Germany attached fiscal capacity to the threat shock within three days."},
            {"event_id": "E0005", "implication": "Rapid Polish-Korean contracts proved demand could reach non-US suppliers."},
            {"event_id": "E0008", "implication": "The EU began funding capacity, not only transferring inventories."},
            {"event_id": "E0013", "implication": "Backlog, revenue and margin growth validated profitable conversion."},
            {"event_id": "E0017", "implication": "NATO's 5% commitment materially lengthened the demand horizon."},
            {"event_id": "E0021", "implication": "2026 delays shifted the proof from demand to execution and cash."},
            {"event_id": "E0024", "implication": "Current buyer data still support continuation despite the price warning."},
        ],
        "mechanism_audit": [
            {"layer": "Enabler / threat", "evidence": "2014 spending framework plus the 2022 invasion and NATO threat reclassification [E0001-E0004].", "establishes": "Political mechanism and durable urgency.", "does_not_establish": "Funded equipment demand or supplier returns."},
            {"layer": "Observed demand", "evidence": "Polish contracts, Japan's ¥43tn plan, EU/NATO spending growth and equipment procurement [E0005-E0009,E0023-E0024].", "establishes": "Broad, multi-year government demand.", "does_not_establish": "Which suppliers win or contract economics."},
            {"layer": "Commercial validation", "evidence": "Backlogs expanded at Saab, BAE, Rheinmetall, Lockheed, RTX, GD and L3Harris [E0010-E0013,E0018-E0025].", "establishes": "Demand reached selected companies.", "does_not_establish": "Comparable backlog quality or margins across firms."},
            {"layer": "Capital / supply response", "evidence": "ASAP, SAFE and company capacity investment address ammunition and production bottlenecks [E0007-E0008,E0016].", "establishes": "The system is investing to expand output.", "does_not_establish": "Capacity will arrive on time or avoid future excess."},
            {"layer": "Incremental return test", "evidence": "Rheinmetall margins expanded, BAE generated cash and RTX raised guidance, but Lockheed losses and Rheinmetall working capital expose contract risk [E0010,E0012-E0013,E0021,E0025].", "establishes": "Returns are positive but increasingly company-specific.", "does_not_establish": "That current equity expectations are fully supported."},
            {"layer": "Counter-condition", "evidence": "Slower global spending growth, fiscal trade-offs, program cancellation, fragmentation and the 2026 drawdown [E0020-E0022,E0027,E0032].", "establishes": "The trend faces an execution and political-duration test.", "does_not_establish": "A secular end while budgets and orders still rise."},
        ],
        "decision_card": {},
        "chart": {"title": "Price Confirmation and Current Stress", "path": "processed/defense_index_chart.svg",
                  "methodology": "Daily-rebalanced equal weight of 11 constituents after converting adjusted local prices to USD. ACWI is the USD benchmark. Non-synchronous closes and holiday forward-fills create daily timing noise.",
                  "annotation_event_ids": ["E0002", "E0003", "E0005", "E0008", "E0013", "E0017", "E0021", "E0024"]},
        "key_event_ids": [event["event_id"] for event in EVENTS if event["inclusion_status"] == "retained"],
        "source_ids": [row[0] for row in SOURCES],
        "limitations": [
            "The index is equal weighted and daily rebalanced; it is a research proxy, not a tradable portfolio after costs and taxes.",
            "Several constituents have material commercial exposure, while major private and unselected defence suppliers are absent.",
            "Company backlog definitions differ and should not be summed.",
            "Current 2026 budgets and some market observations are estimates subject to revision.",
        ],
    }
    write_json("report_data.json", report)


if __name__ == "__main__":
    main()
