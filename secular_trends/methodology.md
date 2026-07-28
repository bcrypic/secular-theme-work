# Screening and triage method

## Mechanical eligibility

- Source: adjusted daily ETF prices from Yahoo Finance via `yfinance`.
- Minimum duration: 126 trading days (about six months).
- Metric: annualized daily-return Sharpe, using a zero risk-free rate: `mean(daily return) / stdev(daily return) × sqrt(252)`.
- Threshold: whole-period Sharpe of at least 1.0.
- Period definition: begin with qualifying six-month windows and extend each range backward/forward while the *entire* period retains a Sharpe of at least 1.0.

## Drawdown treatment

- A material drawdown that recovers and resumes the trend is retained as a correction.
- A material drawdown with no meaningful recovery or new high after roughly six months is a confirmed break; the preceding peak is the economic trend end.
- `intact_or_unconfirmed` means the test did not establish a terminal break inside the reported range. It does not imply the trend will continue.

## Triage sequence

1. **Deduplicate exposures.** Treat near-substitutes as one candidate (for example, SMH/SOXX or XLE/XOP/OIH).
2. **Identify the causal driver.** State the earnings, supply/demand, policy, or valuation mechanism—not merely price performance.
3. **Test differentiation.** Is the return explained by the same macro factor as another candidate? If yes, choose the cleaner representative.
4. **Assess durability.** Separate a cyclical/re-rating move from a persistent structural change; identify counterarguments and disconfirming signals.
5. **Promote only distinct cases.** Save the final one-page workup in `research/case_studies/`.

## Suggested case-study template

- Trend dates and statistics
- What changed economically
- Why the ETF expressed that change
- Closest overlapping candidates and why this one is the representative
- Evidence for durability, key risks, and trend-break conditions
- Research sources and open questions
