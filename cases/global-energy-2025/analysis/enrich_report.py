#!/usr/bin/env python3
"""Insert the case-specific expression decomposition into the standard report."""

from html import escape
from pathlib import Path
import json

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "processed"


def pct(x):
    return "—" if pd.isna(x) else f"{100*x:+.1f}%"


def table(headers, rows):
    head = "".join(f"<th>{escape(str(x))}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


bench = pd.read_csv(PROC / "benchmark_performance.csv").set_index("ticker")
groups = pd.read_csv(PROC / "group_performance.csv")
rank = pd.read_csv(PROC / "company_rankings.csv")
composition = pd.read_csv(PROC / "ixc_composition_proxy.csv")
physical = json.loads((PROC / "physical_summary.json").read_text())

benchmark_order = ["IXC", "SPY", "CRAK", "XOP", "OIH", "AMLP", "FCG", "USO", "BNO", "UNG"]
benchmark_labels = {
    "IXC": "Global energy anchor", "SPY": "Broad market", "CRAK": "Refiners", "XOP": "U.S. E&P",
    "OIH": "Oil services", "AMLP": "Midstream", "FCG": "U.S. gas equities", "USO": "WTI proxy",
    "BNO": "Brent proxy", "UNG": "Henry Hub proxy",
}
brows = []
for ticker in benchmark_order:
    r = bench.loc[ticker]
    brows.append([f"<strong>{ticker}</strong><br><span class='muted'>{benchmark_labels[ticker]}</span>", pct(r.return_2025), pct(r.return_2026_ytd), pct(r.return_2025_current)])


def grouped_rows(dimension, labels):
    d = groups[(groups.dimension == dimension) & (groups.group.isin(labels))]
    rows = []
    for label in labels:
        x = d[d.group == label].set_index("window")
        if x.empty:
            continue
        rows.append([
            f"<strong>{escape(label)}</strong>", str(int(x.loc["2025_current", "n"])),
            pct(x.loc["2025", "median_return"]), pct(x.loc["2026_ytd", "median_return"]),
            pct(x.loc["2025_current", "median_return"]), pct(x.loc["2025_current", "positive_rate"]),
        ])
    return rows


value_rows = grouped_rows("value_chain", ["Refining", "Integrated", "Offshore driller", "Midstream", "Oilfield services", "E&P"])
commodity_rows = grouped_rows("primary_commodity", ["Refining & products", "Diversified oil & gas", "Oil-linked", "Upstream capex-linked", "Gas & LNG-linked", "Gas & NGL-linked"])
frack_rows = grouped_rows("fracking_exposure", ["Low", "Mixed", "Shale-linked", "High"])

geo = groups[(groups.dimension == "geography_bucket") & (groups.window == "2025_current")]
geo_labels = ["Europe", "Canada", "Asia-Pacific", "Emerging markets", "Global services", "United States", "Global offshore"]
geo_rows = []
for label in geo_labels:
    x = geo[geo.group == label]
    if x.empty:
        continue
    r = x.iloc[0]
    geo_rows.append([f"<strong>{escape(label)}</strong>", str(int(r.n)), pct(r.median_return), pct(r.median_fx_translation_2025_current), pct(r.positive_rate)])

comp = composition[(composition.dimension == "value_chain")].sort_values("current_ixc_weight_pct", ascending=False)
comp_rows = []
for _, r in comp.head(7).iterrows():
    comp_rows.append([f"<strong>{escape(r.group)}</strong>", f"{r.current_ixc_weight_pct:.1f}%", pct(r.current_weighted_return_2025_current), f"{r.members.count('|')+1}"])

core = rank[~rank.primary_commodity.str.startswith("Adjacent")].copy()
top = core.sort_values("return_2025_current", ascending=False).head(12)
top_rows = []
for _, r in top.iterrows():
    caveat = "Satellite diagnostic" if r.source == "satellite expression" else f"IXC weight {r.ixc_weight_pct:.2f}%"
    top_rows.append([
        f"<strong>{escape(str(r.ticker))}</strong><br><span class='muted'>{escape(str(r['name']))}</span>",
        escape(str(r.value_chain)), escape(str(r.primary_commodity)), escape(str(r.geography_bucket)),
        pct(r.return_2025), pct(r.return_2026_ytd), pct(r.return_2025_current), escape(caveat),
    ])

section = f'''
<h2>Expression Analysis: What Actually Drove the Move</h2>
<p class="lead">IXC is the right broad anchor, but it is not a neutral energy basket. The move was a sequence: downstream scarcity and conventional/integrated cash returns led in 2025; oil, E&amp;P and services broadened after January 2026. Gas infrastructure participated, while the gas commodity itself did not.</p>
<div class="insight-grid">
  <article><span>IXC construction</span><strong>54.2% integrated</strong><small>Exxon + Chevron alone are 28.0%. Current weights are a composition proxy, not historical attribution.</small></article>
  <article><span>2025 leader</span><strong>Refiners +26.9%</strong><small>Median return while WTI and Brent proxies fell. This was conversion-capacity scarcity, not broad oil beta.</small></article>
  <article><span>2026 broadening</span><strong>E&amp;P +30.4%</strong><small>Oil-linked and upstream-capex subsections joined after IXC's January breakout and the later Hormuz shock.</small></article>
  <article><span>Gas divergence</span><strong>LNG exports +37.2%</strong><small>U.S. dry-gas output rose 7.0%, but UNG lost 37.6% over the full window: volume/infrastructure beat commodity beta.</small></article>
</div>

<h3 class="subhead">Anchor and expression returns</h3>
{table(["Asset / role", "2025", "2026 YTD", "2025–current"], brows)}
<p class="callout"><strong>Read-through.</strong> IXC rose 12.8% in 2025 but still lagged SPY. The internal evidence was stronger than the headline: CRAK gained 37.9% while crude, E&amp;P and gas proxies fell. In 2026, IXC gained 34.0% versus 8.8% for SPY as leadership broadened.</p>

<div class="two-col">
  <article><h3 class="subhead">By value chain — median USD returns</h3>{table(["Subsection", "N", "2025", "2026 YTD", "Full", "Breadth"], value_rows)}</article>
  <article><h3 class="subhead">By economic exposure — median USD returns</h3>{table(["Exposure", "N", "2025", "2026 YTD", "Full", "Breadth"], commodity_rows)}</article>
</div>
<p class="callout"><strong>The distinction is causal.</strong> Refiners monetize product-conversion scarcity; integrateds combine upstream, LNG, refining and buybacks; E&amp;P depends more directly on commodity realization and reinvestment; services require producer capex and utilization. They should not be treated as one trade.</p>

<div class="two-col">
  <article><h3 class="subhead">Fracking intensity</h3>{table(["Exposure", "N", "2025", "2026 YTD", "Full", "Breadth"], frack_rows)}<p class="muted">High-fracking names returned a 19.3% median over the full window versus 60.8% for low-fracking names. The advantage belonged to asset duration, integration and lower reinvestment intensity—not simply more production growth.</p></article>
  <article><h3 class="subhead">Geography and currency</h3>{table(["Region", "N", "Full return", "FX translation", "Breadth"], geo_rows)}<p class="muted">Europe led with an 84.4% median USD return, but roughly 9.9 percentage points came from currency translation. Corporate resets and refining exposure remain the larger equity mechanism.</p></article>
</div>

<h3 class="subhead">What IXC currently owns</h3>
{table(["Value chain", "Current IXC weight", "Current-weighted full return", "Members"], comp_rows)}
<p class="muted">This table answers “what does IXC represent today?” It does not claim those current weights explain historical fund performance; doing so would introduce end-weight and survivorship bias.</p>

<h3 class="subhead">Strongest core stock expressions</h3>
{table(["Company", "Value chain", "Exposure", "Region", "2025", "2026 YTD", "Full", "Status"], top_rows)}
<p class="muted">The rank table excludes adjacent renewable-fuel and uranium holdings. It includes clearly labeled satellite diagnostics to reveal subsections that IXC underweights; use the full cross-section artifact for all 74 names and taxonomy fields.</p>

<h3 class="subhead">Alternative-data state check</h3>
<div class="insight-grid">
  <article><span>Refining economics</span><strong>${physical['crack_proxy']['latest']:.1f}/bbl</strong><small>Simplified 3-2-1 proxy; 2025 average ${physical['crack_proxy']['2025_average_usd_per_bbl']:.1f}, 2026 YTD ${physical['crack_proxy']['2026_ytd_average']:.1f}.</small></article>
  <article><span>U.S. crude stocks</span><strong>{physical['inventories']['us_commercial_mmbbl']:.1f}m bbl</strong><small>{abs(physical['inventories']['us_vs_5y_mmbbl']):.1f}m below the rolling five-year norm at 17 July.</small></article>
  <article><span>Managed-money crowding</span><strong>WTI 22nd pctile</strong><small>Brent is at the 45th three-year percentile. Price strength is not paired with euphoric speculative length.</small></article>
  <article><span>Balance inflection</span><strong>Q4 build +{physical['inventories']['q4_2026_world_build_mbd']:.1f} mb/d</strong><small>EIA moves from a Q3 draw to builds in Q4 and 2027; this is the main continuation test.</small></article>
</div>
<p class="callout"><strong>Current thesis.</strong> The secular case is not “oil always rises.” It is that scarce conversion capacity, LNG throughput, advantaged export access and disciplined conventional assets created multiple durable cash-flow channels. The live risk is that restored supply and weak China processing overwhelm those channels. Watch realized inventories, cracks and cash returns—not the oil price alone.</p>
'''

path = ROOT / "report.html"
html = path.read_text(encoding="utf-8")
needle = "<h2>Phase Evidence</h2>"
if needle not in html:
    raise SystemExit("standard report insertion point not found")
html = html.replace(needle, section + needle, 1)
css = '''
.insight-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;margin:12px 0 18px}.insight-grid article{border-top:3px solid var(--green);background:#f4f8f6;padding:12px;min-width:0}.insight-grid span,.insight-grid small{display:block;color:var(--muted)}.insight-grid span{font-size:11px;text-transform:uppercase}.insight-grid strong{display:block;font-size:19px;margin:4px 0}.insight-grid small{font-size:12px}.two-col{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}.subhead{margin:20px 0 7px;color:var(--blue);font-size:13px;letter-spacing:.06em}.callout{border-left:4px solid var(--blue);background:#f1f6fa;padding:12px 15px;margin:13px 0}.table-wrap{width:100%;overflow-x:auto}.table-wrap table{white-space:normal}.table-wrap td,.table-wrap th{padding:7px}
@media(max-width:900px){.insight-grid,.two-col{grid-template-columns:minmax(0,1fr)}}
'''
html = html.replace("</style>", css + "</style>", 1)
path.write_text(html, encoding="utf-8")
print(path)
