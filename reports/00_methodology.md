# Initial Case Study Methodology

## Scope

These are the initial four supervised case studies. Each uses one declared anchor asset and the fixed sequence: preconditions, breakout, continuation/validation, early warning/excess, and end or current status. Phases may include multiple material continuation validations and early warnings. Pullbacks are assessed separately as price diagnostics. The reports are phase assessments, not trading recommendations.

## Price Method

- Source: `yfinance`, retrieved 2026-07-23 through the local project MCP.
- Return series: `Adj Close` where Yahoo Finance supplies it; otherwise `Close`.
- Annualization: 252 trading days. Sharpe uses a 0% annual risk-free rate.
- Relative return: `(1 + anchor return) / (1 + S&P 500 return) - 1` over the stated window.
- `^IXIC` and `^GSPC` are Yahoo Finance price-index series, so their figures are price returns, not dividend-reinvested total returns.
- The China rare-earths index averages component daily adjusted-price returns and rebalances to equal weight daily. `NEO.TO` is a Canadian-dollar listing; the result is therefore a local-currency-return proxy, not a USD FX-converted portfolio return.

## HTML Report Cycle Metrics

The detailed HTML reports use a headline performance window from the first price-confirmed breakout after the documented fundamental catalyst through the selected cycle peak. The reported cumulative return, annualized return, volatility, Sharpe, maximum drawdown, and S&P relative return are all calculated on that window. The report records both the catalyst and confirmation dates; full-window metrics remain saved in `data/processed` for context.

The chart is distinct from the headline metric window: it shows one year before the first causal-spine event and, for completed cycles, up to one year after the selected resolution. Numbered markers prioritize dated information that drove or tested the run-up through the peak. Resolution evidence remains in the event register unless it is needed to identify the selected endpoint.

Each report also includes a complete event register for every retained sequence entry. For exact-date entries, it records the anchor's first-available-session-through-10-trading-session absolute return and return relative to the S&P 500. Date ranges are left uncalculated rather than converted into an arbitrary single-date reaction.

The Driver Map follows the causal spine because it is the report's compact synthesis of the mechanisms, validations, feedback loops, and destructive-transition tests. Every report then includes a Mechanism Audit that separates the enabler, observed demand, economic validation, capital or supply response, return test, and counter-condition. The evidence is tailored to the archetype; a fiber, technology, or usage table is not mechanically imposed on resource cycles. When a source describes an earlier observation period, the report labels it retrospective and does not treat it as a contemporaneous price catalyst.

Every Causal Spine item states both the direction of impulse and the implication for the next research question. Every completed case then translates its resolution into a reusable economic test; every active case states its continuation question, validated evidence, next validation, counter-conditions, and the historical mechanism it is testing. This makes the precedent a monitoring framework rather than a claim that price paths must repeat.

Phase Evidence is the detailed narrative: it synthesizes each dated continuation validation, early warning, counter-condition, and resolution event. The Event Register remains the complete chronological ledger. A phase is a synthesis of this evidence rather than a substitute for it. Pullbacks are assessed separately with the standardized candidate screen in `../framework/PULLBACK_SCREENING.md`; recovery alone does not make a drawdown buyable.

## Data Artifacts

Raw downloads and retrieval metadata are in `data/raw`. Saved metric outputs and the synthetic rare-earth index are in `data/processed`. Each report names its requested price window; source metadata records the actual first and last available observations.

## Research Rule

Separate a structural driver, a catalyst, a feedback loop, a signal, and an outcome. An active theme is not labeled ended without evidence; it instead receives explicit invalidation conditions.

Every material event must cite root evidence with a date, source locator, hard fact, transmission mechanism, and counterevidence. `URA` is the uranium anchor: it expresses the theme through a broad uranium-equity basket rather than directly measuring Russian supply risk. See `../framework/EVIDENCE_STANDARD.md`.
