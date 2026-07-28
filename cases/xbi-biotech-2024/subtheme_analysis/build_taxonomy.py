#!/usr/bin/env python3
"""Attach a primary therapeutic-area and company-maturity taxonomy."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
PROCESSED = ROOT / "processed"

THERAPEUTIC_GROUPS = {
    "Oncology": "ERAS RVMD CGON COGT RLAY SMMT SLS EXEL CELC IBRX IDYA TNGX RCUS SNDX IOVA IMNM TYRA CGEM CRVS PGEN XNCR ORIC KURA OLMA BCAX JANX REPL AVBP CTMX VSTM CADL IMMX CMPX BBOT NUVL BPMC".split(),
    "Immunology / inflammation": "APGE ORKA KYMR DNTH SYRE IMVT VERA ARQT VRDN CLDX NRIX GLUE ANAB ZBIO AVTX CABA SPRY".split(),
    "Neuroscience": "PRAX ALKS NBIX BIIB ACAD DNLI BHVN ANNX MPLT PRTA VNDA OVID ACHV".split(),
    "Rare / genetic medicine": "BBIO ARWR MIRM SRRK DYN RARE CRSP QURE ALNY BCRX BEAM IONS SRPT NTLA STOK CAPR TSHA SLDB RGNX FDMT PRME LXEO SION KRYS BMRN PTCT".split(),
    "Metabolic / cardiovascular / liver": "VKTX CYTK RYTM MDGL MLYS ALT SGMT AKRO ETNB".split(),
    "Pulmonary": "INSM UTHR MNKD SVRA INBX VRNA".split(),
    "Ophthalmology": "KOD OCGN CATX".split(),
    "Infectious disease / vaccines": "MRNA PCVX GILD ADMA NVAX VIR ABUS EBS".split(),
    "Hematology": "PTGX AGIO IRON GERN RIGL".split(),
    "Diagnostics / tools / discovery": "TWST NTRA GRAL VCYT RXRX ABSI CDNA MYGN HALO".split(),
    "GI / renal": "TVTX ARDX IRWD".split(),
    "Regenerative / cell therapy": "VCEL SANA ALLO VOR MDXG".split(),
    "Multi-therapeutic commercial": "ROIV ABBV INCY AMGN VRTX REGN".split(),
    "Other / insufficiently classified": "TGTX PVLA PURR TRAX DMRA JBIO".split(),
}

PLATFORM_TOOLS = set("TWST NTRA GRAL VCYT RXRX ABSI CDNA MYGN HALO".split())
COMMERCIAL = set("MRNA ROIV BBIO ARWR NTRA CYTK MIRM TVTX ALKS RYTM TGTX INSM MDGL HALO ABBV INCY AMGN VRTX REGN NBIX GILD PTCT EXEL KRYS BMRN BIIB ACAD UTHR ALNY BCRX VCYT ARQT IOVA ADMA NVAX VCEL CDNA ARDX MNKD AGIO SNDX IBRX PGEN GERN RIGL IRWD SPRY EBS VNDA MDXG MYGN".split())

# Current ticker histories that contain a predecessor company are not valid
# full-cycle records for the current enterprise. Dates are first practical
# sessions for the current identity and are intentionally conservative.
IDENTITY_START = {
    "ORKA": "2024-09-03",
    "PVLA": "2024-12-16",
    "JBIO": "2025-05-02",
    "DMRA": "2025-10-07",
}

EXCLUDE = {
    "PURR": "Position is not a biotechnology operating company.",
    "TRAX": "When-issued security lacks a stable operating-company history for the selected window.",
}


def taxonomy_map() -> dict[str, str]:
    out: dict[str, str] = {}
    duplicates: list[str] = []
    for group, tickers in THERAPEUTIC_GROUPS.items():
        for ticker in tickers:
            if ticker in out:
                duplicates.append(ticker)
            out[ticker] = group
    if duplicates:
        raise ValueError(f"Duplicate therapeutic mappings: {sorted(set(duplicates))}")
    return out


def identity_return(prices: pd.DataFrame, ticker: str, start: str) -> float | None:
    if ticker not in prices.columns:
        return None
    series = prices[ticker].dropna()
    series = series.loc[series.index >= pd.Timestamp(start)]
    if len(series) < 2:
        return None
    return float(series.iloc[-1] / series.iloc[0] - 1)


def main() -> None:
    performance = pd.read_csv(PROCESSED / "stock_performance.csv")
    prices = pd.read_csv(PROCESSED / "constituent_adjusted_prices.csv", index_col=0, parse_dates=True)
    mapping = taxonomy_map()
    missing = sorted(set(performance["ticker"]) - set(mapping))
    if missing:
        raise ValueError(f"Missing therapeutic mappings: {missing}")
    rows = []
    for row in performance.itertuples(index=False):
        identity_start = IDENTITY_START.get(row.ticker, row.first_price_date)
        maturity = "tools / diagnostics / platform" if row.ticker in PLATFORM_TOOLS else (
            "commercial / recurring revenue" if row.ticker in COMMERCIAL else "clinical-stage"
        )
        rows.append({
            "ticker": row.ticker,
            "therapeutic_area": mapping[row.ticker],
            "maturity_bucket": maturity,
            "identity_start": identity_start,
            "identity_continuity_full_cycle": row.ticker not in IDENTITY_START and bool(row.full_cycle_comparable),
            "return_since_current_identity": identity_return(prices, row.ticker, identity_start) if identity_start else None,
            "include_in_subtheme_analysis": row.ticker not in EXCLUDE,
            "classification_note": EXCLUDE.get(row.ticker, "Primary exposure only; multi-program companies may span other categories."),
        })
    taxonomy = pd.DataFrame(rows)
    taxonomy.to_csv(PROCESSED / "company_taxonomy.csv", index=False)
    merged = performance.merge(taxonomy, on="ticker", how="left")
    merged.to_csv(PROCESSED / "classified_stock_performance.csv", index=False)
    summary = {
        "companies": int(len(merged)),
        "included": int(merged["include_in_subtheme_analysis"].sum()),
        "therapeutic_groups": sorted(merged.loc[merged["include_in_subtheme_analysis"], "therapeutic_area"].unique()),
        "identity_overrides": IDENTITY_START,
        "exclusions": EXCLUDE,
        "limitations": [
            "Therapeutic area is a primary-exposure label, not a revenue-segment decomposition.",
            "Maturity is a coarse current-state bucket; marketed-product companies can retain substantial clinical-stage risk.",
            "Classification is point-in-time as of the research cutoff and should be refreshed after pipeline or corporate changes.",
        ],
    }
    (PROCESSED / "taxonomy_manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
