#!/usr/bin/env python3
"""Render the XBI stock and subtheme expression analysis as a standalone HTML report."""

from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
P = ROOT / "processed"


def pct(value: float, digits: int = 0) -> str:
    return "—" if pd.isna(value) else f"{value * 100:,.{digits}f}%"


def signed_pct(value: float, digits: int = 0) -> str:
    return "—" if pd.isna(value) else f"{value * 100:+,.{digits}f}%"


def return_class(value: float) -> str:
    if value >= 1:
        return "excellent"
    if value >= 0:
        return "positive"
    return "negative"


def area_rows(frame: pd.DataFrame, window: str) -> str:
    part = frame[(frame.window == window) & (frame.robust_sample == True)].sort_values("median_return", ascending=False)
    lines = []
    for row in part.itertuples(index=False):
        lines.append(
            f"<tr><td><strong>{escape(row.group)}</strong></td><td>{row.n}</td>"
            f"<td class='{return_class(row.median_return)}'>{signed_pct(row.median_return)}</td>"
            f"<td>{signed_pct(row.trimmed_mean_return)}</td><td>{pct(row.beat_xbi_rate)}</td>"
            f"<td>{pct(row.positive_rate)}</td><td>{signed_pct(row.median_max_drawdown)}</td></tr>"
        )
    return "".join(lines)


def winner_rows(frame: pd.DataFrame, window: str, limit: int = 15) -> str:
    part = frame[frame.window == window].head(limit)
    ret_col = "return_since_2024" if window == "full_cycle" else "return_since_breakout"
    rel_col = "relative_to_xbi_since_2024" if window == "full_cycle" else "relative_to_xbi_since_breakout"
    lines = []
    for row in part.itertuples(index=False):
        ret = getattr(row, ret_col)
        rel = getattr(row, rel_col)
        lines.append(
            f"<tr><td><strong>{row.rank}. {escape(row.ticker)}</strong><br><span>{escape(str(row.name))}</span></td>"
            f"<td>{escape(row.therapeutic_area)}</td><td>{escape(row.maturity_bucket)}</td>"
            f"<td class='{return_class(ret)}'>{signed_pct(ret)}</td><td>{signed_pct(rel)}</td>"
            f"<td>{int(row.positive_calendar_periods)}/3</td><td>{signed_pct(row.max_drawdown_since_2024_or_listing)}</td>"
            f"<td>{signed_pct(row.largest_up_day)}</td></tr>"
        )
    return "".join(lines)


def maturity_cards(frame: pd.DataFrame) -> str:
    full = frame[frame.window == "full_cycle"].sort_values("median_return", ascending=False)
    return "".join(
        f"<article class='stat'><span>{escape(row.group)}</span><strong>{signed_pct(row.median_return)}</strong>"
        f"<p>{row.n} stocks · {pct(row.beat_xbi_rate)} beat XBI · median drawdown {signed_pct(row.median_max_drawdown)}</p></article>"
        for row in full.itertuples(index=False)
    )


def acquisition_rows(frame: pd.DataFrame) -> str:
    lines = []
    for row in frame.itertuples(index=False):
        premium = "—" if pd.isna(row.premium_pct) else f"{row.premium_pct:.0f}%"
        lines.append(
            f"<tr><td><strong>{escape(row.ticker)}</strong><br>{escape(row.company)}</td><td>{escape(row.therapeutic_area)}</td>"
            f"<td>{row.announcement}</td><td>{escape(row.buyer)}</td><td>${row.headline_value_usd_bn:.1f}bn</td>"
            f"<td>{premium}</td><td>{escape(row.evidence)} · <a href='{escape(row.source)}'>source</a></td></tr>"
        )
    return "".join(lines)


def new_listing_rows(frame: pd.DataFrame, limit: int = 8) -> str:
    lines = []
    for row in frame.head(limit).itertuples(index=False):
        lines.append(
            f"<tr><td><strong>{escape(row.ticker)}</strong><br>{escape(str(row.name))}</td>"
            f"<td>{escape(row.therapeutic_area)}</td><td>{str(row.identity_start)[:10]}</td>"
            f"<td class='{return_class(row.return_since_current_identity)}'>{signed_pct(row.return_since_current_identity)}</td>"
            f"<td>{signed_pct(row.max_drawdown_since_2024_or_listing)}</td></tr>"
        )
    return "".join(lines)


def bars(frame: pd.DataFrame) -> str:
    part = frame[(frame.window == "full_cycle") & (frame.robust_sample == True)].sort_values("median_return", ascending=True)
    max_abs = max(abs(part.median_return.min()), abs(part.median_return.max()))
    rows = []
    for row in part.itertuples(index=False):
        width = max(2, abs(row.median_return) / max_abs * 100)
        cls = "bar-pos" if row.median_return >= 0 else "bar-neg"
        rows.append(
            f"<div class='bar-row'><div class='bar-label'>{escape(row.group)} <small>n={row.n}</small></div>"
            f"<div class='bar-track'><div class='{cls}' style='width:{width:.1f}%'></div></div>"
            f"<strong>{signed_pct(row.median_return)}</strong></div>"
        )
    return "".join(rows)


def main() -> None:
    areas = pd.read_csv(P / "therapeutic_area_performance.csv")
    maturity = pd.read_csv(P / "maturity_performance.csv")
    winners = pd.read_csv(P / "top_stock_rankings.csv")
    new_listings = pd.read_csv(P / "new_listing_rankings.csv")
    exits = pd.read_csv(P / "acquisition_exits.csv")
    persistent = pd.read_csv(P / "persistent_winners.csv")

    html = f"""<!doctype html>
<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Biotech Since 2024 — Which Stocks and Subthemes Won?</title>
<style>
:root{{--ink:#14222d;--navy:#17324a;--blue:#2878a5;--cyan:#63c5da;--paper:#f6f3ec;--white:#fff;--muted:#66747e;--line:#d8d5cd;--green:#167a68;--red:#b14b47;--gold:#b78020}}
*{{box-sizing:border-box}} html,body{{max-width:100%;overflow-x:hidden}} body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.48 Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}}
a{{color:var(--blue)}} .wrap{{width:100%;max-width:1240px;margin:auto;padding:28px 34px 70px}} header{{background:linear-gradient(125deg,#10283a,#23536c);color:white;padding:48px;border-radius:18px;box-shadow:0 14px 40px #17324a25;overflow:hidden}}
.eyebrow{{text-transform:uppercase;letter-spacing:.14em;font-size:12px;color:#aee4ec;font-weight:800}} h1{{font-size:48px;line-height:1.04;margin:12px 0 16px;max-width:900px}} header p{{font-size:20px;max-width:880px;color:#d9edf1;margin:0}} h2{{font-size:28px;margin:46px 0 16px}} h3{{font-size:19px;margin:0 0 8px}} p{{margin:6px 0 12px}} .grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}} .card,.stat,.callout{{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:20px}}
.card strong,.stat strong{{display:block;font-size:30px;color:var(--navy);margin:6px 0}} .card span,.stat span{{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:800}} .card p,.stat p,.muted{{color:var(--muted)}}
.answer{{border-left:5px solid var(--cyan);background:#eaf6f7;padding:20px 22px;border-radius:8px;margin:24px 0}} .answer strong{{font-size:20px}}
.two{{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}} .two>*,.grid>*{{min-width:0}} .table-scroll{{width:100%;max-width:100%;overflow-x:auto}} table{{width:100%;border-collapse:collapse;background:white;border:1px solid var(--line);font-size:13px}} th{{background:#e9eef0;color:#31434e;text-align:left;padding:10px;position:sticky;top:0}} td{{padding:10px;border-top:1px solid #e3e1db;vertical-align:top}} td span{{color:var(--muted)}} .excellent{{color:#086b5d;font-weight:800}} .positive{{color:#237061;font-weight:700}} .negative{{color:var(--red);font-weight:700}}
.bar-chart{{background:white;border:1px solid var(--line);border-radius:14px;padding:20px}} .bar-row{{display:grid;grid-template-columns:245px 1fr 70px;gap:12px;align-items:center;margin:11px 0}} .bar-label{{font-weight:650}} .bar-label small{{color:var(--muted);font-weight:500}} .bar-track{{height:16px;background:#edf0ef;border-radius:20px;overflow:hidden}} .bar-pos,.bar-neg{{height:100%;border-radius:20px}} .bar-pos{{background:linear-gradient(90deg,var(--blue),var(--cyan))}} .bar-neg{{background:var(--red)}}
.tag{{display:inline-block;border-radius:20px;padding:4px 9px;background:#e8f1f4;color:#27546b;font-size:12px;font-weight:700;margin:2px}} .mechanism{{border-top:3px solid var(--blue)}} .warning{{border-top:3px solid var(--gold)}} .artifacts{{display:flex;flex-wrap:wrap;gap:9px}} .artifacts a{{background:white;border:1px solid var(--line);padding:8px 11px;border-radius:8px;text-decoration:none}} footer{{margin-top:42px;color:var(--muted);font-size:12px}}
@media(max-width:850px){{.wrap{{padding:14px}}header{{padding:28px}}h1{{font-size:36px;overflow-wrap:anywhere}}header p{{font-size:18px}}.grid,.two{{grid-template-columns:minmax(0,1fr)}}.bar-row{{grid-template-columns:minmax(0,150px) minmax(50px,1fr) 60px}}}}
</style></head><body><main class='wrap'>
<header><div class='eyebrow'>XBI expression analysis · 2 Jan 2024–23 Jul 2026</div><h1>The winners were selective—and “proof” mattered more than the biotech label.</h1><p>Immunology/inflammation was the strongest repeatable therapeutic subsection. Precision oncology delivered a richer right tail after the breakout, while diagnostics/tools produced the best breadth. The largest stock gains came from discrete clinical or commercial de-risking.</p></header>

<div class='answer'><strong>Direct answer:</strong> The best robust subgroup was <strong>immunology/inflammation</strong>: +133% median full-cycle return, 67% of names beat XBI, and 73% finished positive. The top individual clean return was <strong>PRAX (+1,443%)</strong>, followed by <strong>SLS (+1,271%)</strong> and <strong>KOD (+1,190%)</strong>—but these were high-drawdown, event-driven outcomes, not low-risk compounders.</div>

<h2>What the cross-section says</h2><div class='grid'>
<article class='card'><span>Best repeatable therapeutic area</span><strong>Immunology +133%</strong><p>Median return across 15 fixed-cohort names; 10 of 15 beat XBI. DNTH, ARQT, APGE, SYRE, KYMR and GLUE drove the result.</p></article>
<article class='card'><span>Best breadth</span><strong>Tools 75%</strong><p>Six of eight diagnostics/tools names beat XBI. NTRA combined a +327% return with revenue growth, improving margins and a much shallower drawdown than most clinical-stage leaders.</p></article>
<article class='card'><span>Best post-breakout hunting ground</span><strong>Oncology +97%</strong><p>Median return from 22 Aug 2025, with 59% beating XBI. ERAS, RVMD, COGT and other precision-oncology names created substantial upside skew.</p></article>
</div>

<h2>Median return by therapeutic subsection</h2><div class='two'><div class='bar-chart'>{bars(areas)}<p class='muted'>Fixed full-cycle cohort only. Groups with fewer than five comparable stocks are omitted. XBI returned +70% over the same dates.</p></div><article class='callout mechanism'><h3>The important split</h3><p><strong>Immunology was the basket winner.</strong> It led on median return and also stayed first after the August 2025 breakout.</p><p><strong>Oncology was the stock-picker winner.</strong> Its full-cycle median (+62%) lagged XBI, but its mean (+219%) was pulled far higher by a small number of exceptional successes. After breakout, its median rose to +97%.</p><p><strong>Tools were the cleaner broad expression.</strong> The group had the highest beat rate and was less dependent on one trial result, though it still carried small-cap volatility.</p></article></div>

<h2>Full-cycle subgroup ranking</h2><div class='table-scroll'><table><thead><tr><th>Primary subsection</th><th>n</th><th>Median return</th><th>10% trimmed mean</th><th>Beat XBI</th><th>Positive</th><th>Median max DD</th></tr></thead><tbody>{area_rows(areas,'full_cycle')}</tbody></table></div>
<p class='muted'>Primary exposure labels are intentionally coarse; multi-program companies can span therapeutic areas. Median and breadth are the ranking anchors because the arithmetic mean is easily dominated by one binary winner.</p>

<h2>The top individual stocks</h2><div class='table-scroll'><table><thead><tr><th>Rank / company</th><th>Primary area</th><th>Maturity</th><th>Return</th><th>Vs XBI</th><th>Positive periods</th><th>Max DD</th><th>Largest up day</th></tr></thead><tbody>{winner_rows(winners,'full_cycle')}</tbody></table></div>
<p class='muted'>“Positive periods” means positive adjusted-price returns in 2024, 2025 and 2026 YTD. Large one-day moves reveal the concentration of return around trial or regulatory events.</p>

<h2>Why these stocks won</h2><div class='grid'>
<article class='card mechanism'><h3>1 · Registrational proof</h3><p><strong>PRAX</strong> gained 184% on 16 Oct 2025, the date it reported that both pivotal Essential3 studies met their primary endpoints. <a href='https://investors.praxismedicines.com/news-releases/news-release-details/praxis-precision-medicines-announces-positive-topline-results-1'>Primary source</a></p><p><strong>KOD</strong> gained 75% on 26 Mar 2026 after GLOW2 showed 62.5% of treated patients achieved a ≥2-step DRSS improvement versus 3.3% on sham. <a href='https://ir.kodiak.com/news-releases/news-release-details/kodiak-sciences-announces-positive-topline-results-glow2-second'>Primary source</a></p></article>
<article class='card mechanism'><h3>2 · Targeted clinical scarcity</h3><p><strong>RVMD</strong> and <strong>ERAS</strong> show the RAS-oncology expression. Revolution’s pivotal trial produced a major survival result; Erasca’s early Phase 1 response data then repriced another differentiated approach. <a href='https://revmed.gcs-web.com/news-releases/news-release-details/revolution-medicines-announces-asco-plenary-presentation'>RVMD</a> · <a href='https://investors.erasca.com/news-releases/news-release-details/erasca-announces-updated-preliminary-phase-1-data-and'>ERAS</a></p><p><strong>COGT</strong> converted three positive pivotal trials into NDA filings and prospective commercialization. <a href='https://investors.cogentbio.com/news-releases/news-release-details/cogent-biosciences-presents-full-summit-results-bezuclastinib'>Primary source</a></p></article>
<article class='card mechanism'><h3>3 · Commercial proof</h3><p><strong>ARQT</strong> was a different kind of winner: ZORYVE 2025 product revenue rose 123% to $372.1m and the company produced positive operating cash flow in Q4. <a href='https://investors.arcutis.com/news-releases/news-release-details/arcutis-announces-fourth-quarter-and-full-year-2025-financial/'>Primary source</a></p><p><strong>NTRA</strong> produced 35.9% 2025 revenue growth, higher gross margins and positive cash inflow—evidence that tools could monetize the cycle without a single pivotal binary. <a href='https://investor.natera.com/news/news-details/2026/Natera-Reports-Fourth-Quarter-and-Full-Year-2025-Financial-Results/'>Primary source</a></p></article>
</div>

<h2>Stage mattered—but not in the obvious way</h2><div class='grid'>{maturity_cards(maturity)}</div>
<div class='answer'><strong>Interpretation:</strong> Clinical-stage biotech produced the greatest upside tail, not the best typical result. Nine of the top ten stocks were clinical-stage, but the median clinical-stage return was only +44% versus XBI’s +70%, and median maximum drawdown was −74%. The winning screen was <em>clinical proof plus strategic scarcity plus financing runway</em>, not simply “own early-stage biotech.”</div>

<h2>Post-breakout: where leadership broadened</h2><div class='table-scroll'><table><thead><tr><th>Primary subsection</th><th>n</th><th>Median return</th><th>10% trimmed mean</th><th>Beat XBI</th><th>Positive</th><th>Median max DD</th></tr></thead><tbody>{area_rows(areas,'post_breakout')}</tbody></table></div>
<h3 style='margin-top:22px'>Top post-breakout stocks</h3><div class='table-scroll'><table><thead><tr><th>Rank / company</th><th>Primary area</th><th>Maturity</th><th>Return</th><th>Vs XBI</th><th>Positive periods</th><th>Max DD</th><th>Largest up day</th></tr></thead><tbody>{winner_rows(winners,'post_breakout',10)}</tbody></table></div>

<h2>The survivor-bias check</h2><p>Today’s XBI constituents omit companies acquired during the cycle. Those exits reinforce the same pattern: buyers paid for approved products, late-stage assets and differentiated bottlenecks—not broad preclinical exposure.</p><div class='table-scroll'><table><thead><tr><th>Company</th><th>Area</th><th>Announced</th><th>Buyer</th><th>Headline value</th><th>Premium</th><th>What it validates</th></tr></thead><tbody>{acquisition_rows(exits)}</tbody></table></div>

<h3 style='margin-top:28px'>New listings and current-identity histories</h3><p class='muted'>These are not mixed into the fixed 2 Jan 2024 ranking. Their return begins at the first valid session for the current company identity.</p><div class='table-scroll'><table><thead><tr><th>Company</th><th>Primary area</th><th>Valid history begins</th><th>Return since</th><th>Max DD</th></tr></thead><tbody>{new_listing_rows(new_listings)}</tbody></table></div>

<h2>What did not work</h2><div class='grid'>
<article class='card warning'><h3>Regenerative / cell therapy</h3><strong>−48% median</strong><p>Worst robust subsection; no fixed-cohort name beat XBI. Platform promise did not compensate for financing, manufacturing and development risk.</p></article>
<article class='card warning'><h3>Broad neuroscience</h3><strong>+9% median</strong><p>PRAX’s +1,443% made the mean look strong, but only 17% of the group beat XBI. One outlier was not evidence of broad leadership.</p></article>
<article class='card warning'><h3>Rare / genetic medicine</h3><strong>+38% median</strong><p>There were standout winners, but safety, commercialization and capital-intensity concerns kept broad returns below XBI.</p></article>
</div>

<h2>How to use this for the live theme</h2><div class='two'><article class='callout mechanism'><h3>The higher-probability screen</h3><p><span class='tag'>Human efficacy</span><span class='tag'>Registrational path</span><span class='tag'>Differentiated biology</span><span class='tag'>Cash runway</span><span class='tag'>Strategic buyer relevance</span><span class='tag'>Commercial conversion</span></p><p>The historical leaders usually crossed a proof threshold: pivotal efficacy, regulatory acceptance, accelerating product revenue, or buyer willingness to pay for scarcity.</p></article><article class='callout warning'><h3>The warning screen</h3><p><span class='tag'>Single unresolved binary</span><span class='tag'>Predecessor ticker history</span><span class='tag'>Financing dependence</span><span class='tag'>Platform breadth without proof</span><span class='tag'>Manufacturing constraint</span></p><p>A stock can rank highly because one day created most of the return. That is evidence of outcome convexity, not necessarily repeatability.</p></article></div>

<h2>Methodology and limits</h2><ul>
<li><strong>Universe:</strong> 147 common-equity positions in State Street’s official XBI holdings file dated 23 Jul 2026, plus five selected acquisition exits. XBI follows a modified equal-weighted index methodology. <a href='https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-biotech-etf-xbi'>Fund page</a> · <a href='https://www.spglobal.com/spdji/en/indices/equity/sp-biotechnology-select-industry-index/'>Index page</a></li>
<li><strong>Prices:</strong> Yahoo Finance adjusted closes through 23 Jul 2026. Fixed starts are 2 Jan 2024 and the existing case’s elected breakout date, 22 Aug 2025.</li>
<li><strong>Comparability:</strong> only companies trading under the current corporate identity by a window’s start enter that fixed cohort. ORKA, PVLA, JBIO and DMRA receive explicit identity-start overrides; PURR and TRAX are excluded.</li>
<li><strong>Ranking:</strong> therapeutic subsections are ranked principally by median return and breadth; groups with fewer than five comparable stocks are not called robust.</li>
<li><strong>Important limit:</strong> this is a point-in-time holdings reconstruction, not a complete historical XBI constituent file. Acquired winners are partially restored, but additions/removals and rebalance contribution cannot be fully reconstructed from current holdings alone.</li>
<li><strong>Not investment advice:</strong> returns are backward-looking and biotech outcomes remain highly sensitive to trial, regulatory, financing and commercial events.</li>
</ul>

<h2>Research artifacts</h2><div class='artifacts'>
<a href='processed/therapeutic_area_performance.csv'>Therapeutic-area results</a><a href='processed/top_stock_rankings.csv'>Stock rankings</a><a href='processed/persistent_winners.csv'>Persistent winners ({len(persistent)})</a><a href='processed/maturity_performance.csv'>Maturity comparison</a><a href='processed/new_listing_rankings.csv'>New listings</a><a href='processed/acquisition_exits.csv'>Acquisition exits</a><a href='processed/company_taxonomy.csv'>Taxonomy</a><a href='processed/stock_performance.csv'>Raw metrics</a><a href='processed/data_manifest.json'>Data manifest</a><a href='../report.html'>Parent XBI case</a>
</div>
<footer>Prepared 25 Jul 2026 · Research cutoff 25 Jul 2026 · Market data through 23 Jul 2026. Company classifications are primary-exposure judgments and should be refreshed as pipelines change.</footer>
</main></body></html>"""
    (ROOT / "report.html").write_text(html, encoding="utf-8")
    print(ROOT / "report.html")


if __name__ == "__main__":
    main()
