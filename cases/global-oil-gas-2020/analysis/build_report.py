#!/usr/bin/env python3
"""Render the energy equity expression and live physical-market analysis."""

from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd


CASE = Path(__file__).resolve().parents[1]
P = CASE / "processed"


def pct(value: float, digits: int = 0) -> str:
    return "—" if pd.isna(value) else f"{value * 100:+,.{digits}f}%"


def num(value: float, digits: int = 1) -> str:
    return "—" if pd.isna(value) else f"{value:,.{digits}f}"


def cls(value: float) -> str:
    return "great" if value >= 3 else "good" if value >= 0 else "bad"


def group_rows(frame: pd.DataFrame, window: str) -> str:
    part = frame[(frame.window == window) & (frame.robust_sample == True)].sort_values("median_return", ascending=False)
    return "".join(
        f"<tr><td><strong>{escape(r.subsector)}</strong></td><td>{r.n}</td>"
        f"<td class='{cls(r.median_return)}'>{pct(r.median_return)}</td><td>{pct(r.mean_return)}</td>"
        f"<td>{pct(r.beat_xle_rate)}</td><td>{pct(r.beat_spy_rate)}</td><td>{pct(r.median_max_drawdown)}</td></tr>"
        for r in part.itertuples(index=False)
    )


def ranking_rows(frame: pd.DataFrame, limit: int = 20) -> str:
    return "".join(
        f"<tr><td><strong>{i}. {escape(r.ticker)}</strong><br><span>{escape(str(r.name))}</span></td>"
        f"<td>{escape(r.subsector)}</td><td class='{cls(r.return_since_breakout)}'>{pct(r.return_since_breakout)}</td>"
        f"<td>{pct(r.relative_to_xle)}</td><td>{pct(r.return_since_russia_invasion)}</td>"
        f"<td>{int(r.positive_calendar_periods)}/6</td><td>{pct(r.max_drawdown)}</td></tr>"
        for i, r in enumerate(frame.head(limit).itertuples(index=False), 1)
    )


def new_rows(frame: pd.DataFrame, limit: int = 8) -> str:
    return "".join(
        f"<tr><td><strong>{escape(r.ticker)}</strong><br>{escape(str(r.name))}</td><td>{escape(r.subsector)}</td>"
        f"<td>{str(r.identity_start)[:10]}</td><td>{pct(r.return_since_identity_start)}</td><td>{pct(r.max_drawdown)}</td></tr>"
        for r in frame.head(limit).itertuples(index=False)
    )


def bar_chart(frame: pd.DataFrame, window: str) -> str:
    part = frame[(frame.window == window) & (frame.robust_sample == True)].sort_values("median_return", ascending=True)
    maximum = part.median_return.abs().max()
    rows = []
    for r in part.itertuples(index=False):
        width = max(2.0, abs(r.median_return) / maximum * 100)
        rows.append(
            f"<div class='bar-row'><span>{escape(r.subsector)} <small>n={r.n}</small></span>"
            f"<div class='track'><i style='width:{width:.1f}%'></i></div><strong>{pct(r.median_return)}</strong></div>"
        )
    return "".join(rows)


def main() -> None:
    groups = pd.read_csv(P / "subsector_window_performance.csv")
    winners = pd.read_csv(P / "stock_rankings.csv")
    new = pd.read_csv(P / "new_identity_rankings.csv")
    etfs = pd.read_csv(P / "etf_benchmark_performance.csv").set_index("ticker")
    wti = pd.read_csv(P / "cftc_wti_positioning.csv").iloc[-1]
    brent = pd.read_csv(P / "ice_brent_positioning.csv").iloc[-1]
    inv = pd.read_csv(P / "eia_us_crude_inventory.csv").iloc[-1]
    china = pd.read_csv(P / "china_apparent_crude_balance_proxy.csv")
    balance = pd.read_csv(P / "eia_steo_world_balance.csv", parse_dates=["date"])
    rig = pd.read_csv(P / "eia_us_rig_activity.csv", parse_dates=["date"])
    rig_col = rig.columns[1]
    rig_peak = rig[rig.date >= "2020-11-01"].loc[lambda d: d[rig_col].idxmax()]
    rig_latest = rig.iloc[-1]
    balance["quarter"] = balance.date.dt.to_period("Q")
    q = balance[balance.date >= "2026-01-01"].groupby("quarter").agg(
        draw=("world_net_withdrawals_mbd", "mean"), inventory=("oecd_commercial_inventory_mmbbl", "mean")
    )
    xle = etfs.loc["XLE", "return_since_breakout"]
    spy = etfs.loc["SPY", "return_since_breakout"]
    us_inv_gap_pct = inv.vs_five_year_avg / inv.five_year_weekly_avg

    html = f"""<!doctype html>
<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Energy Equities After 2020 — Which Stocks and Subsectors Won?</title>
<style>
:root{{--ink:#172019;--forest:#153e35;--green:#28785f;--lime:#9ccf76;--sand:#f4f0e7;--white:#fff;--muted:#68736a;--line:#d7d9cf;--amber:#b47720;--red:#a8463f;--blue:#276e8b}}
*{{box-sizing:border-box}} html,body{{max-width:100%;overflow-x:hidden}} body{{margin:0;background:var(--sand);color:var(--ink);font:15px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}} a{{color:var(--blue);overflow-wrap:anywhere}} .wrap{{width:100%;max-width:1240px;margin:auto;padding:28px 34px 70px}}
header{{padding:48px;border-radius:20px;background:linear-gradient(125deg,#102d27,#28624d);color:#fff;box-shadow:0 16px 42px #173c3025}} .eyebrow{{font-size:12px;text-transform:uppercase;letter-spacing:.14em;color:#c8edb9;font-weight:800}} h1{{font-size:48px;line-height:1.03;max-width:950px;margin:12px 0 16px}} header p{{font-size:20px;max-width:950px;color:#e3f0e9;margin:0}} h2{{font-size:29px;margin:46px 0 16px}} h3{{margin:0 0 8px;font-size:19px}} p{{margin:7px 0 12px}}
.answer{{border-left:6px solid var(--lime);background:#e7f2df;border-radius:10px;padding:20px 24px;margin:24px 0;font-size:17px}} .grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}} .two{{display:grid;grid-template-columns:1.05fr .95fr;gap:18px}} .card,.callout,.chart{{background:white;border:1px solid var(--line);border-radius:14px;padding:20px;min-width:0}} .card span,.kicker{{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:800}} .card>strong{{display:block;color:var(--forest);font-size:31px;margin:5px 0}} .muted,.card p{{color:var(--muted)}}
.bar-row{{display:grid;grid-template-columns:225px 1fr 72px;gap:12px;align-items:center;margin:12px 0}} .bar-row small{{color:var(--muted)}} .track{{height:17px;background:#edf0e9;border-radius:20px;overflow:hidden}} .track i{{display:block;height:100%;border-radius:20px;background:linear-gradient(90deg,var(--green),var(--lime))}}
.table-scroll{{width:100%;max-width:100%;overflow-x:auto}} table{{width:100%;border-collapse:collapse;background:white;border:1px solid var(--line);font-size:13px}} th{{text-align:left;background:#e7ebe4;color:#31433a;padding:10px;position:sticky;top:0}} td{{padding:10px;border-top:1px solid #e5e4dd;vertical-align:top}} td span{{color:var(--muted)}} .great{{color:#0b6a52;font-weight:800}} .good{{color:#33745f;font-weight:700}} .bad{{color:var(--red);font-weight:700}}
.chain{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}} .phase{{background:#fff;border:1px solid var(--line);border-top:4px solid var(--green);padding:15px;border-radius:12px}} .phase:nth-child(4),.warning{{border-top-color:var(--amber)}} .phase:nth-child(5){{border-top-color:var(--red)}} .phase b{{display:block;color:var(--forest);margin-bottom:7px}} .phase p{{font-size:13px;color:var(--muted)}} .tag{{display:inline-block;padding:4px 9px;margin:2px;border-radius:18px;background:#e7eee7;color:#345d4e;font-size:12px;font-weight:700}} .artifacts{{display:flex;flex-wrap:wrap;gap:9px}} .artifacts a{{background:white;border:1px solid var(--line);padding:8px 11px;border-radius:8px;text-decoration:none}} footer{{font-size:12px;color:var(--muted);margin-top:38px}}
@media(max-width:900px){{.wrap{{padding:14px}}header{{padding:28px}}h1{{font-size:36px;overflow-wrap:anywhere}}.grid,.two,.chain{{grid-template-columns:1fr}}.bar-row{{grid-template-columns:minmax(0,140px) minmax(60px,1fr) 62px}}}}
</style></head><body><main class='wrap'>
<header><div class='eyebrow'>Global oil & gas expression analysis · 9 Nov 2020–24 Jul 2026</div><h1>Refiners won the basket. Midstream won the durability test.</h1><p>The post-COVID energy trend was not simply “own crude.” Conversion scarcity made refiners the strongest repeatable subsection, while pipelines and LNG produced the cleanest persistence. Oil-weighted E&Ps captured the first leg, but stopped leading after the 2022 security shock.</p></header>

<div class='answer'><strong>Direct answer:</strong> Refiners were the best robust subsection: <strong>+653% median total return</strong>, with eight of nine names beating XLE. Oil-weighted E&Ps ranked second over the full cycle (+519%), but their post-invasion median fell to only +27%. <strong>Midstream/LNG was the higher-quality compounder</strong>: +393% median, every name beat SPY, six positive calendar periods at the median, and only a −26% median maximum drawdown.</div>

<h2>The hierarchy of winners</h2><div class='grid'>
<article class='card'><span>Best repeatable subsection</span><strong>Refiners +653%</strong><p>+294% median even after the Russia-invasion date; all nine beat XLE in that later window. The result points to product/conversion economics, not crude beta alone.</p></article>
<article class='card'><span>Best durability</span><strong>Midstream +393%</strong><p>100% positive and 100% beat SPY, with the shallowest robust median drawdown. TRGP was also the top individual stock.</p></article>
<article class='card'><span>Best stock-picking tail</span><strong>Services dispersion</strong><p>FTI and TDW exceeded +1,000%, but the services/equipment median was only +177% and just 30% beat XLE. Scarce offshore/subsea capability won; the whole group did not.</p></article>
</div>

<h2>Median total return by subsection</h2><div class='two'><section class='chart'><h3>From the vaccine breakout</h3>{bar_chart(groups,'post_vaccine_breakout')}<p class='muted'>Fixed cohort. XLE {pct(xle)}; SPY {pct(spy)}.</p></section><section class='chart'><h3>After the Russia invasion</h3>{bar_chart(groups,'post_russia_invasion')}<p class='muted'>This second window separates early low-base commodity torque from later durable leadership.</p></section></div>

<h2>Why the ranking matters</h2><div class='grid'>
<article class='card'><h3>Refiners: the basket winner</h3><p>The highest median and breadth persisted in both windows. MPC, PBF and VLO were major clean leaders. The inference is that scarce usable conversion capacity and product margins mattered at least as much as upstream reserve ownership. <a href='https://www.eia.gov/petroleum/refinerycapacity/'>EIA capacity data</a></p></article>
<article class='card'><h3>Midstream/LNG: the quality winner</h3><p>TRGP, ET, MPLX and other infrastructure names converted volume, fee and distribution economics into smoother compounding. Their median drawdown was less than half that of refiners or E&Ps.</p></article>
<article class='card'><h3>E&P: front-loaded leadership</h3><p>Oil-weighted E&Ps benefited most from the 2020 reset and reopening squeeze. After February 2022, they became the weakest robust group—showing that later equity leadership migrated away from pure oil torque.</p></article>
</div>

<h2>Full-cycle subsection table</h2><div class='table-scroll'><table><thead><tr><th>Subsection</th><th>n</th><th>Median return</th><th>Mean return</th><th>Beat XLE</th><th>Beat SPY</th><th>Median max DD</th></tr></thead><tbody>{group_rows(groups,'post_vaccine_breakout')}</tbody></table></div>
<h3 style='margin-top:24px'>Post-invasion subsection table</h3><div class='table-scroll'><table><thead><tr><th>Subsection</th><th>n</th><th>Median return</th><th>Mean return</th><th>Beat XLE</th><th>Beat SPY</th><th>Median max DD</th></tr></thead><tbody>{group_rows(groups,'post_russia_invasion')}</tbody></table></div>

<h2>The top individual stocks</h2><div class='table-scroll'><table><thead><tr><th>Rank / company</th><th>Subsection</th><th>Full-cycle return</th><th>Vs XLE</th><th>Since invasion</th><th>Positive periods</th><th>Max DD</th></tr></thead><tbody>{ranking_rows(winners)}</tbody></table></div>
<p class='muted'>The eye-catching leaders are not equally repeatable. YPF embeds Argentina-specific repricing; CLMT has specialty/renewables exposure; SM and other E&Ps began from distressed 2020 bases. Median subsection results and breadth therefore carry more weight than the raw top-stock list.</p>

<h2>The causal chain</h2><div class='chain'>
<article class='phase'><b>1 · Reset</b><p>Negative WTI (−$37.63/b) exposed extreme oversupply. OPEC+ then removed 9.7 mb/d. Low expectations, shutdowns and balance-sheet repair created the asymmetric setup.</p></article>
<article class='phase'><b>2 · Breakout</b><p>The 9 Nov 2020 vaccine result sharply raised reopening and mobility probabilities while supply was constrained. XLE begins the elected market-confirmation window.</p></article>
<article class='phase'><b>3 · Validation</b><p>Cash flow exceeded capex; supply discipline persisted; Russia's invasion added security demand; refining and infrastructure bottlenecks broadened the expressions.</p></article>
<article class='phase'><b>4 · Warnings</b><p>SPR releases, peak-and-declining rigs, non-OPEC supply growth and weak China refinery runs progressively challenged a simple higher-oil thesis.</p></article>
<article class='phase'><b>5 · Live test</b><p>Stocks and current inventories still show scarcity, but the EIA projects large builds. Realized inventories and cash-return resilience now decide continuation.</p></article>
</div>

<h2>Alternative data: what the stock chart misses</h2><div class='grid'>
<article class='card'><span>WTI positioning · 21 Jul 2026</span><strong>{wti.rolling_3y_percentile*100:.0f}th percentile</strong><p>Managed-money net is {num(wti.managed_money_net,0)} contracts, only {wti.managed_money_net_pct_oi*100:.1f}% of open interest. The current setup is not a crowded speculative long. <a href='https://publicreporting.cftc.gov/resource/72hh-3qpy'>CFTC</a></p></article>
<article class='card'><span>Brent positioning · 21 Jul 2026</span><strong>{brent.rolling_3y_percentile*100:.0f}th percentile</strong><p>Managed-money net is {num(brent.spec_net,0)} contracts, {brent.spec_net_pct_oi*100:.1f}% of open interest—roughly neutral versus its own three-year history. <a href='https://www.ice.com/cot-report-links'>ICE</a></p></article>
<article class='card'><span>U.S. commercial crude · 17 Jul</span><strong>{num(inv.value/1000,1)}m bbl</strong><p>{pct(us_inv_gap_pct,1)} versus the rolling five-year weekly norm and {num(inv.yoy_change/1000,1)}m barrels versus year ago. Current visible U.S. supply is still tight. <a href='https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=WCESTUS1&f=W'>EIA</a></p></article>
</div>

<h2>The physical balance contains both the bull and bear case</h2><div class='two'>
<article class='callout'><h3>What still validates</h3><p><span class='tag'>Q2 draw {q.loc[pd.Period('2026Q2'),'draw']:.1f} mb/d</span><span class='tag'>Q3 draw {q.loc[pd.Period('2026Q3'),'draw']:.1f} mb/d</span><span class='tag'>Low U.S. stocks</span><span class='tag'>Uncrowded COT</span></p><p>Current/estimated inventories reflect a genuinely disrupted, tight market. That supports spot prices and near-term cash generation. COT positioning does not indicate a euphoric speculative endpoint.</p></article>
<article class='callout warning'><h3>What now threatens continuation</h3><p><span class='tag'>Q4 build {abs(q.loc[pd.Period('2026Q4'),'draw']):.1f} mb/d</span><span class='tag'>2027 builds ≈5 mb/d</span><span class='tag'>China runs −17.7% y/y</span></p><p>The July STEO projects restored supply to flip the balance into large builds. Because those are forecasts, they are an early warning—not resolution. <a href='https://www.eia.gov/outlooks/steo/report/global_oil.php'>EIA STEO</a></p></article>
</div>

<h3 style='margin-top:26px'>China buying proxy</h3><div class='table-scroll'><table><thead><tr><th>Month</th><th>Imports</th><th>Domestic production</th><th>Refinery runs</th><th>Apparent stock balance</th><th>Read-through</th></tr></thead><tbody>
{''.join(f"<tr><td>{str(r.month)[:7]}</td><td>{r.imports_mbd:.2f} mb/d</td><td>{r.production_mbd:.2f}</td><td>{r.runs_mbd:.2f}</td><td class='{('good' if r.apparent_crude_balance_mbd>0 else 'bad')}'>{r.apparent_crude_balance_mbd:+.2f} mb/d</td><td>{'accumulation proxy' if r.apparent_crude_balance_mbd>0 else 'draw proxy'}</td></tr>" for r in china.itertuples(index=False))}
</tbody></table></div>
<p class='muted'>Imports + domestic crude production − reported refinery processing, using 7.33 barrels/tonne. This is directional only: it excludes exports, processing gains/losses, coverage differences and a complete strategic-plus-commercial inventory series. The key point is that May/June draws coincided with collapsing runs; they are not clean evidence of strong Chinese end demand. <a href='https://www.stats.gov.cn/english/PressRelease/202607/t20260717_1964155.html'>China NBS</a></p>

<h2>The thesis from here</h2><div class='answer'><strong>The cycle is not proven over.</strong> Current U.S./OECD inventory tightness, non-crowded positioning and strong equity cash returns argue against calling a completed endpoint. But the precedent within this very cycle says pure upstream torque already stopped leading. The investable question is now whether <strong>refining and infrastructure scarcity plus capital discipline can preserve returns as the global crude balance loosens</strong>.</div>
<div class='two'><article class='callout'><h3>Continuation evidence</h3><p><span class='tag'>Realized stocks keep drawing</span><span class='tag'>China imports + runs recover</span><span class='tag'>Refining margins remain adequate</span><span class='tag'>Capex stays below cash flow</span><span class='tag'>Distributions persist</span></p><p>Midstream/LNG and high-quality refiners remain the cleaner historical expressions if these conditions hold.</p></article><article class='callout warning'><h3>Break conditions</h3><p><span class='tag'>Several quarters of builds</span><span class='tag'>China demand stays weak</span><span class='tag'>Producer capex reaccelerates</span><span class='tag'>Buybacks/distributions cut</span><span class='tag'>Product inventories rise</span></p><p>That combination would move the classification from forward warning toward actual secular resolution.</p></article></div>

<h2>New identities kept separate</h2><p class='muted'>Post-bankruptcy relistings, mergers and IPOs do not inherit predecessor performance. They are excluded from the fixed 9 Nov 2020 ranking.</p><div class='table-scroll'><table><thead><tr><th>Company</th><th>Subsection</th><th>Current identity starts</th><th>Return since</th><th>Max DD</th></tr></thead><tbody>{new_rows(new)}</tbody></table></div>

<h2>Methodology and limitations</h2><ul>
<li><strong>Universe:</strong> current official XLE and XOP common-equity holdings plus manual additions for global majors, Canada, midstream/LNG and services. 80 included names; 66 have comparable current-identity histories at the breakout.</li>
<li><strong>Returns:</strong> Yahoo Finance adjusted closes, a total-return proxy, from 9 Nov 2020 through 24 Jul 2026. This correctly gives distributions a role but does not reflect investor-specific MLP taxation.</li>
<li><strong>Ranking:</strong> robust subsection calls require at least five comparable stocks. Median, breadth and drawdown outrank arithmetic mean because distressed bases and single-name events create very large right tails.</li>
<li><strong>Survivorship:</strong> current holdings are not a historical constituent file. Delisted failures and acquired winners are not fully reconstructed. Manual additions improve coverage but do not remove this bias.</li>
<li><strong>Alternative data:</strong> COT is lagged; U.S. inventories are not global; STEO after June 2026 is forecast; the China balance is explicitly a directional proxy.</li>
<li><strong>Scope:</strong> this is an oil-and-gas physical/cash-return cycle. Clean-energy equities are an adjacent secular theme and are not mixed into the ranking.</li>
</ul>

<h2>Research artifacts</h2><div class='artifacts'>
<a href='processed/subsector_window_performance.csv'>Subsection windows</a><a href='processed/stock_rankings.csv'>Stock rankings</a><a href='processed/stock_universe.csv'>Universe</a><a href='processed/stock_manifest.json'>Stock manifest</a><a href='processed/cftc_wti_positioning.csv'>WTI COT</a><a href='processed/ice_brent_positioning.csv'>Brent COT</a><a href='processed/eia_us_crude_inventory.csv'>U.S. inventories</a><a href='processed/eia_steo_world_balance.csv'>World balance</a><a href='processed/china_apparent_crude_balance_proxy.csv'>China proxy</a><a href='events.csv'>Event ledger</a><a href='sources.csv'>Source ledger</a><a href='decision.json'>Decision card</a><a href='coverage.json'>Coverage audit</a>
</div>
<footer>Prepared 25 Jul 2026 · Market data through 24 Jul 2026 · Physical data vintages disclosed in the source and dataset ledgers · Research analysis, not investment advice.</footer>
</main></body></html>"""
    (CASE / "report.html").write_text(html, encoding="utf-8")
    print(CASE / "report.html")


if __name__ == "__main__":
    main()
