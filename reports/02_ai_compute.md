# AI Compute: 2022-Present

> **Canonical detailed report:** [`html/ai_compute.html`](html/ai_compute.html). It contains the full Causal Spine, Mechanism Audit, Capex and ROI Audit, Pullback Read-Through, Event Register, and linked root sources.

## Theme Framing

Generative AI turned accelerated computing from a specialized workload into a strategic infrastructure priority. The early demand signal was training and inference workloads from cloud providers, AI-model builders, and consumer-internet platforms, not proven broad application monetization by implementers. The cycle is validated by exceptional compute demand and hyperscaler investment, but remains exposed to a self-destructive transition if capacity commitments grow faster than utilization, monetization, power availability, or model-compute demand.

## Anchor Asset

| Item | Result |
| --- | --- |
| Anchor / window | `SMH`, 2022-01-03 to 2026-07-23 |
| Cumulative return | 276.9% |
| Annualized return / volatility | 34.1% / 37.2% |
| Annualized Sharpe | 0.92 |
| Maximum drawdown | -45.1% |
| Relative return vs. `^GSPC` | 144.0% |
| Price peak in window | 2026-06-22, 668.91 |

Source: saved MCP metric artifacts in `data/processed`; see [methodology](00_methodology.md).

## Current Decision Framework

| Field | Research implication |
| --- | --- |
| Continuation question | Will incremental AI capex produce enough durable revenue and cash flow to sustain or exceed hyperscaler spending expectations? |
| Validated evidence | AI compute workloads, supplier revenue, cloud demand, and multi-company capex are validated; application-level ROI and asset-level returns are not. |
| Next validation | AI revenue, cloud consumption, utilization, contract quality, gross-margin dollars, and free-cash-flow conversion as capacity comes online. |
| Counter-condition | Persistent capex cuts, weaker workload or cloud revenue, falling utilization or price, declining gross-margin dollars, inventory stress, or commitments that no longer match demand. |
| Dotcom link | Real usage can coexist with inadequate marginal returns; the key differences are hyperscaler cash generation, platform concentration, and potential inference demand. |

## Dotcom Comparison: Current Evidence as of July 2026

| Dotcom test | Current AI-compute evidence | Read-through |
| --- | --- | --- |
| Is operating demand still validating the buildout? | NVIDIA reported fiscal-2026 data-center revenue of $193.7 billion, up 68%. OpenAI reported available compute increasing from 0.2 GW in 2023 to about 1.9 GW in 2025 while ARR increased from $2 billion to more than $20 billion. | Workload demand and supplier revenue remain validated; this is not yet analogous to a broad demand collapse. |
| Are customers still committing to incremental capacity? | CoreWeave reported $99.4 billion of revenue backlog at 2026-03-31. CoreWeave and Meta expanded their AI-infrastructure agreement to approximately $21 billion through 2032. SpaceXAI also announced an external compute partnership with Anthropic. | Large commitments indicate that substantial new capacity remains contracted, although contract quality, customer concentration, and delivery economics still matter. |
| Are marginal returns under pressure? | CoreWeave's adjusted operating margin fell to 1% in Q1 2026 from 17% a year earlier. NVIDIA's fiscal-2026 non-GAAP gross margin fell 4.2 percentage points to 71.3%. | Compression is a genuine early warning, but neither the absolute return level nor the demand evidence yet confirms the dotcom resolution state. |
| What would confirm a dotcom-like end state? | Persistent unused capacity, falling like-for-like contract or rental prices, weaker backlog and renewals, capex cuts, or a closed financing window. | The key test is whether revenue and gross-margin dollars absorb the next capex and depreciation cohort—not whether margins decline from unusually high levels. |

GPU rental-price evidence should be compared on a same-generation, same-provider, and like-for-like contract basis. Current public series mix spot, on-demand, reserved, and negotiated pricing and should not be used to claim that all GPU rental prices are rising.

## Phase Timeline

| Phase | Evidence and interpretation |
| --- | --- |
| Preconditions | GPUs, high-bandwidth networking, cloud infrastructure, and large-model research existed before broad commercial demand was visible. Semiconductor shares sold off with the 2022 rate and inventory reset; SMH's maximum drawdown occurred on 2022-10-14. |
| Breakout | ChatGPT's 2022-11-30 launch made generative AI legible to consumers and enterprises. NVIDIA's May 2023 outlook then translated the narrative into an immediate data-center demand signal: $11.0 billion of guided next-quarter revenue versus $4.28 billion of first-quarter data-center revenue. |
| Validation | NVIDIA reported fiscal-2024 Data Center revenue up 217%; Microsoft said it would raise FY25 capex to meet AI and cloud demand. These are demand and spending confirmations, not merely valuation signals. |
| Pullback | The 2022 drawdown predated the earnings inflection. Later product-transition and rate-driven volatility was digestible while capacity constraints, orders, and customer capex stayed intact. |
| Maturity / excess | Supply commitments and faster platform transitions are now the key reflexive risk. NVIDIA disclosed $16.1 billion of inventory-purchase and capacity obligations at FY24 end and warned that demand mis-estimation can create excess inventory. |
| Current status | Active. The evidence supports a validated buildout, not a completed cycle. Invalidation would require persistent utilization or order deterioration, hyperscaler capex cuts, supply commitments exceeding demand, or lower compute intensity from model efficiency without offsetting inference growth. |

## Driver Lens

| Driver | Why it mattered early | Destructive turn / signal |
| --- | --- | --- |
| Visible product adoption | Made AI workload demand concrete beyond research use cases | Workload growth without paid or productivity outcomes |
| Compute bottlenecks | Supported pricing and supplier earnings | New supply, competing architectures, or lower compute intensity remove scarcity |
| Hyperscaler capex | Validated demand and funded the ecosystem | Capex rises while utilization, cloud growth, or return on invested capital weakens |
| Supplier commitments | Secured scarce capacity | Long lead-time commitments become inventory or margin risk after a demand reset |

## Sources

- [OpenAI: Introducing ChatGPT, 2022-11-30](https://openai.com/index/chatgpt/)
- [NVIDIA Q1 FY2024 results and outlook](https://investor.nvidia.com/news/press-release-details/2023/NVIDIA-Announces-Financial-Results-for-First-Quarter-Fiscal-2024/)
- [NVIDIA FY2024 Form 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)
- [Microsoft FY2024 Q4 earnings call](https://www.microsoft.com/en-us/investor/events/fy-2024/earnings-fy-2024-q4)
- [NVIDIA fiscal-2026 results](https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Financial-Results-for-Fourth-Quarter-and-Fiscal-2026/)
- [OpenAI: A business that scales with the value of intelligence](https://openai.com/index/a-business-that-scales-with-the-value-of-intelligence/)
- [CoreWeave Q1 2026 results](https://investors.coreweave.com/news/news-details/2026/CoreWeave-Reports-Strong-First-Quarter-2026-Results/)
- [CoreWeave and Meta expanded infrastructure agreement](https://investors.coreweave.com/news/news-details/2026/CoreWeave-and-Meta-Announce-21-Billion-Expanded-AI-Infrastructure-Agreement/default.aspx)
- [SpaceXAI and Anthropic compute partnership](https://x.ai/news/anthropic-compute-partnership)
