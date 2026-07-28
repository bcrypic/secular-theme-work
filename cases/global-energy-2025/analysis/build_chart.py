#!/usr/bin/env python3
"""Build a dependency-free normalized IXC/SPY event chart as SVG."""

from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "processed/ixc_event_chart.svg"
prices = pd.read_csv(ROOT / "processed/usd_adjusted_prices.csv", parse_dates=["date"]).set_index("date")
prices = prices.loc["2025-01-02":"2026-07-24", ["IXC", "SPY"]].dropna()
data = prices / prices.iloc[0] * 100

W, H = 1200, 540
L, R, T, B = 72, 28, 58, 62
PW, PH = W-L-R, H-T-B
ymin = int(data.min().min() // 10 * 10)
ymax = int((data.max().max() // 10 + 1) * 10)
start, end = data.index[0], data.index[-1]

def x(dt): return L + (pd.Timestamp(dt)-start).days / (end-start).days * PW
def y(v): return T + (ymax-v)/(ymax-ymin)*PH
def path(series): return " ".join(("M" if i == 0 else "L") + f"{x(d):.1f},{y(v):.1f}" for i, (d, v) in enumerate(series.items()))

events = [
    ("2025-04-03", "E0004", "OPEC+ supply", "#a83a3a", 24),
    ("2025-04-16", "E0006", "Refinery scarcity", "#237052", -34),
    ("2025-11-02", "E0008", "OPEC+ pause", "#237052", 24),
    ("2026-01-02", "E0009", "IXC breakout", "#237052", -34),
    ("2026-02-28", "E0011", "Hormuz closure", "#237052", 24),
    ("2026-06-18", "E0013", "Restoration MOU", "#a83a3a", -34),
    ("2026-07-07", "E0015", "Build forecast", "#a83a3a", 24),
]

s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="IXC and SPY normalized price event chart">',
     '<style>text{font-family:Arial,sans-serif;fill:#17212b}.muted{fill:#657482}.label{font-size:11px;font-weight:700}.axis{font-size:11px;fill:#657482}</style>',
     f'<rect width="{W}" height="{H}" fill="white"/><rect x="{L}" y="{T}" width="{PW}" height="{PH}" fill="#fbfcfd"/>',
     f'<rect x="{L}" y="{T}" width="{x("2025-12-31")-L:.1f}" height="{PH}" fill="#f2f6f8"/>',
     '<text x="72" y="28" font-size="18" font-weight="700">IXC Price Confirmation and the 2025–2026 Causal Sequence</text>',
     '<text x="78" y="49" class="muted" font-size="11">Adjusted close, 2 January 2025 = 100</text>']
for val in range(ymin, ymax+1, 10):
    yy=y(val); s += [f'<line x1="{L}" y1="{yy:.1f}" x2="{W-R}" y2="{yy:.1f}" stroke="#dbe2e7"/>', f'<text x="{L-10}" y="{yy+4:.1f}" text-anchor="end" class="axis">{val}</text>']
for dt in pd.date_range("2025-01-01", "2026-07-01", freq="2MS"):
    xx=x(dt); s += [f'<line x1="{xx:.1f}" y1="{H-B}" x2="{xx:.1f}" y2="{H-B+5}" stroke="#657482"/>', f'<text x="{xx:.1f}" y="{H-B+19}" text-anchor="middle" class="axis">{dt.strftime("%b")}</text>', f'<text x="{xx:.1f}" y="{H-B+33}" text-anchor="middle" class="axis">{dt.year}</text>']
s += [f'<path d="{path(data.SPY)}" fill="none" stroke="#8a969f" stroke-width="2"/>', f'<path d="{path(data.IXC)}" fill="none" stroke="#1769aa" stroke-width="3"/>',
      '<line x1="78" y1="72" x2="103" y2="72" stroke="#1769aa" stroke-width="3"/><text x="109" y="76" class="label">IXC</text>',
      '<line x1="150" y1="72" x2="175" y2="72" stroke="#8a969f" stroke-width="2"/><text x="181" y="76" class="label">SPY</text>']
for dt, eid, label, color, offset in events:
    session=data.index[data.index>=pd.Timestamp(dt)][0]; xx=x(session); yy=y(data.loc[session,"IXC"]); ly=yy+offset
    boxw=max(92, len(eid+label)*6.2); bx=max(L, min(xx-boxw/2, W-R-boxw)); by=ly-13 if offset>0 else ly-3
    s += [f'<line x1="{xx:.1f}" y1="{T}" x2="{xx:.1f}" y2="{H-B}" stroke="{color}" opacity=".25"/>',
          f'<line x1="{xx:.1f}" y1="{yy:.1f}" x2="{xx:.1f}" y2="{ly:.1f}" stroke="{color}"/>',
          f'<rect x="{bx:.1f}" y="{by:.1f}" width="{boxw:.1f}" height="20" rx="4" fill="white" stroke="{color}"/>',
          f'<text x="{bx+boxw/2:.1f}" y="{by+14:.1f}" text-anchor="middle" class="label" style="fill:{color}">{eid}  {label}</text>']
s += [f'<text x="{x("2025-02-01"):.1f}" y="{T+18}" class="muted" font-size="12" font-weight="700">2025: SELECTIVE SETUP</text>',
      f'<text x="{x("2026-01-12"):.1f}" y="{T+18}" class="muted" font-size="12" font-weight="700">2026: BROAD BREAKOUT + PHYSICAL SHOCK</text>', '</svg>']
OUT.write_text("".join(s), encoding="utf-8")
print(OUT)
