"""Generate detailed standalone HTML secular-trend research reports."""

from __future__ import annotations

import html
import json
import re
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from case_study_mcp.metrics import calculate_metrics
from case_study_mcp.storage import (
    PROCESSED_DATA_DIR,
    load_saved_prices,
    load_saved_return_index,
    save_metrics,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "html"

CASES = [
    {
        "slug": "dotcom_infrastructure",
        "title": "Dot-com Infrastructure",
        "subtitle": "Internet capital formation, productivity, and the telecom overbuild | 1995-2001",
        "asset": "^IXIC",
        "anchor": ("price", "^IXIC", "1994-08-09", "2003-01-02"),
        "benchmark": ("^GSPC", "1994-08-09", "2003-01-02"),
        "breakout": "1995-08-09",
        "trough": "1995-01-03",
        "peak": "2000-03-10",
        "end": "2001-12-31",
        "resolution": "2001-12-31",
        "overview": "The internet was a genuine productivity and infrastructure transition, not merely a speculative episode. Fiber and wavelength-division multiplexing (WDM) were central to the telecom-infrastructure leg: they enabled real growth in traffic and adoption, but equity-financed construction brought capacity ahead of paid utilization and acceptable returns.",
        "snapshot": [("Cycle status", "Completed"), ("Core catalyst", "Internet commercialization and equity financing"), ("Key validations", "Live traffic, system sales, and supplier earnings"), ("Counter-condition", "Price erosion, overbuild, and capital-market closure")],
        "thesis": "The decisive reflexive loop was equity appreciation lowering the cost of capital, which funded additional fiber networks, optical equipment, and entrants. Demand and usage were real, but the supply response plus WDM's capacity multiplication outran paid utilization and pricing, destroying returns on incremental network capital.",
        "decision_framework": {
            "title": "Transferable Resolution Test",
            "intro": "A completed infrastructure precedent is useful because it identifies the economic relationship that must be tested in a live capacity cycle. The relevant question is not whether the technology will be used, but whether the marginal capacity cohort can earn an acceptable return before financing and supply outrun paid utilization.",
            "rows": [
                ("Resolution question", "Can paid utilization and price realization support the incremental network or compute capacity being financed?"),
                ("What validated the run-up", "Live traffic, system revenue, customer breadth, and supplier earnings validated deployment and equipment demand."),
                ("What broke", "Lower selling prices, margin compression, dark fiber, carrier capex cuts, and financing withdrawal broke the marginal return case."),
                ("Reusable monitor", "Track utilization, unit economics, capex commitments, capacity added, financing access, and the difference between supplier revenue and buyer return on capital."),
            ],
        },
        "events": [
            ("1995-04-30", "0", "NSFNET backbone retirement completes the commercial transition", "S22"),
            ("1995-08-09", "1", "Netscape IPO: equity-financing channel opens", "S3"),
            ("1997-12-10", "2", "Ciena: live traffic and DWDM-system revenue validate deployment", "S19"),
            ("1998-12-10", "3", "Ciena: deployment broadens, but price pressure appears", "S20"),
            ("1999-08-09", "4", "SDL Q2: supplier orders and margins validate optical demand", "S16"),
            ("1999-12-10", "5", "Ciena: customer breadth rises while pricing erodes", "S17"),
            ("2000-03-10", "6", "Nasdaq peak: market boundary, not proof of the end", "PRICE"),
        ],
        "spine": [
            ("0", "Apr. 1993-Apr. 1995", "Open standards and commercial infrastructure make scale possible", "Precondition: CERN released the Web software for free use, Mosaic simplified graphical browsing, NSFNET traffic reached 17.8tn bytes per month by end-1994, and the backbone shifted to commercial operation in April 1995.", "Implication: software friction fell, latent traffic was visible, and private providers had a market to serve before internet equities broke out. [S21][S22][S23]"),
            ("1", "Aug. 1995", "Netscape opens the equity-financing channel", "Positive impulse: Netscape priced at $28 and closed at $58.25, showing that public markets would fund a young internet company before durable profitability.", "Implication: price appreciation could finance capacity before the economics of that capacity were proven. Netscape validated the funding mechanism; it did not directly finance the whole buildout. [S3][S26]"),
            ("2", "1996-1999", "Repeated issuance and operating growth validate the cycle", "Positive continuation: operating-company IPOs reached 689 in 1996; 1999 IPO gross proceeds reached $64.8bn; Amazon sales rose 169%; and IT/software investment reached about $407bn in 1999.", "Implication: repeated financing success and real adoption reinforced forward expectations and spending, while remaining insufficient to prove the return on every marginal investment. [S1][S24][S25]"),
            ("3", "Dec. 1997", "Ciena confirms DWDM reaches live networks", "Positive impulse: Ciena reported $373.8m of FY1997 DWDM-system revenue versus $54.8m in 1996, with live traffic on Sprint and live traffic after field acceptance on WorldCom, Teleway, and DTI networks.", "Implication: this is a direct continuation validation: the technology had moved from promise into deployed carrier networks and paid equipment revenue. [S19]"),
            ("4", "Dec. 1998", "Deployment broadens and the first price warning appears", "Mixed impulse: Ciena reported FY1998 revenue of $508.1m, up from $413.2m, and DWDM customers growing from five to fourteen; gross margin fell to 49.6% from 59.7%, largely because of lower selling prices.", "Implication: quantity and customer breadth were still validating the trend, but the economic quality of incremental capacity was already deteriorating. [S20]"),
            ("5", "Aug. 1999", "SDL supplier earnings validate optical demand", "Positive impulse: SDL reported Q2 revenue up 52%, product revenue up 65%, and gross margin at 42% versus 31% a year earlier, led by fiber-optic communications products.", "Implication: this was a hard order-and-earnings confirmation that optical capacity was being purchased. It did not prove carrier returns or future pricing. [S16]"),
            ("6", "Dec. 1999", "Ciena shows demand breadth and deeper price erosion", "Mixed impulse: revenue-generating optical-transport customers rose from 14 to 27, but revenue fell 5.1% and gross margin fell from 49.6% to 37.8%, largely because of lower selling prices.", "Implication: the secular technology was broadening, but unit economics were already weakening. A validation in quantity can be an early counter-condition in price. [S17]"),
            ("7", "1999-Mar. 2000", "Issuer quality and unused capacity warn before the peak", "Negative divergence: 76% of 1999 IPOs had negative earnings, negative-earnings issuers averaged 81% first-day returns, and major local carriers reported 10.2m dark-fiber miles at year-end.", "Implication: capital access was strongest as marginal issuer economics and paid utilization evidence weakened. Demand was real; capital formation was outrunning monetization. [S13][S24]"),
            ("8", "Mar. 2000", "Cash-runway and accounting shocks break confidence", "Negative inflection: the Nasdaq peaked on March 10; on March 20 Barron's identified at least 51 of 207 firms with no more than twelve months of cash and MicroStrategy announced a restatement.", "Implication: the price peak is a boundary; the cash and credibility shocks made external-capital dependence visible and began closing the financing window. [S27][S28]"),
            ("9", "2001", "Operating data resolves the cycle", "Negative resolution: operating-company IPOs fell from 382 in 2000 to 80 in 2001; JDS Uniphase cited deployment and capex cuts after capacity outran demand; Nortel shifted toward utilization and return on invested capital.", "Implication: financing closure and operating retrenchment jointly confirmed the end of the capital-formation regime. [S7][S11][S24]"),
        ],
        "mechanism_audit": {
            "title": "Mechanism Audit: Fiber Buildout",
            "intro": "Every case uses the same causal test: identify the enabler, observed demand, economic validation, capital or supply response, return test, and counter-condition. In this infrastructure case, fiber and WDM were genuine enablers, but adoption and supplier demand did not by themselves prove that the marginal network build would earn an acceptable return.",
            "rows": [
                ("Enabler", "JDS Uniphase described fiber as the preferred long-haul medium and WDM as transmitting multiple signals at different wavelengths through a single fiber.", "The technology genuinely lowered the cost and expanded the capacity of the network, making new applications possible.", "The same capacity multiplier meant supply could grow faster than paid traffic and pricing. [S12]"),
                ("Observed demand", "NTIA reported household internet access rising from 26.2% in December 1998 to 41.5% in August 2000, or 43.6m households. U.S. Census reported retail e-commerce at $15.0bn, or 0.5% of retail sales, in 1999.", "Internet usage and commercial activity were real and expanding quickly.", "NTIA and Census observations establish the demand base, but were published after much of the price move. They do not prove that each incremental route or carrier could be profitably utilized. [S14][S15]"),
                ("Deployed usage", "Ciena's FY1997 10-K said its MultiWave system began carrying live traffic on Sprint in October 1996, with field acceptance and live traffic during FY1997 on WorldCom, Teleway, and DTI networks.", "WDM had moved from a laboratory or projected-demand story into live carrier deployment.", "Live traffic and field acceptance prove technical and commercial deployment, not the return earned by the carrier or the durability of equipment pricing. [S19]"),
                ("Economic validation", "Ciena reported FY1997 DWDM-system revenue of $373.8m versus $54.8m in 1996. In FY1998 it reported $508.1m of revenue versus $413.2m in 1997, with DWDM customers rising from five to fourteen. SDL's 1999-08-09 Q2 filing then reported revenue up 52%, product revenue up 65%, and gross margin up to 42% from 31%.", "Deployment, customer breadth, and supplier income-statement results independently confirmed that the optical buildout was commercially active.", "These results largely describe equipment suppliers. They do not establish carrier utilization, price realization, or return on capital for the marginal network asset. [S16][S19][S20]"),
                ("Demand breadth / price test", "Ciena's FY1998 gross margin fell to 49.6% from 59.7%, largely because of lower selling prices. Its FY1999 report showed customers rising from 14 to 27, while revenue fell 5.1% and gross margin fell further to 37.8%.", "Deployment was broadening, while price competition was already weakening the economic quality of demand before the Nasdaq peak.", "More customers, installed systems, or traffic should not be scored as unambiguously positive when unit economics are deteriorating. [S17][S20]"),
                ("Capital and supply response", "The FCC said U.S. fiber miles had doubled since 1995 and that local exchange carriers serving about 90% of customers held 10.2m fiber miles of dark fiber at year-end 1999.", "Capacity had been installed ahead of active use; dark fiber was a measurable supply response, not evidence of zero traffic.", "The investable question was marginal utilization and price, not whether the internet would eventually use more bandwidth. [S13]"),
                ("Resolution / return test", "In 2001, JDS Uniphase cited capacity outrunning demand and tighter capital markets; Nortel cited a shift to utilization and return on invested capital, with gross margin down to 19.1% from 45.9% in 2000.", "The fundamental break was a return and financing failure in the incremental buildout, rather than the disappearance of internet usage.", "Treat a capacity cycle as resolved only when supplier margins, carrier capex, inventory, financing access, utilization, and pricing have jointly deteriorated. [S7][S11]"),
            ],
        },
        "top_events": [
            ("Internet financing opens", "Aug. 1995", "The commercialization and financing wave made the infrastructure buildout investable, not merely technically possible."),
            ("Live deployment validates", "1996-1997", "Ciena recorded live WDM traffic on carrier networks and DWDM-system revenue scaling from $54.8m to $373.8m."),
            ("Demand broadens", "1998-1999", "Customer counts, system sales, and supplier earnings continued to validate the infrastructure buildout."),
            ("Price warns early", "1998-1999", "Ciena showed lower selling prices and material margin pressure before the Nasdaq peak, despite broader deployment."),
            ("Capex becomes supply", "1999-2000", "Equity-funded telecom investment shifted from satisfying demand to creating excess future network capacity."),
            ("Operating turn confirms end", "2001", "Carrier deployment, inventory, financing, and return-on-capital evidence confirmed that the 2000 market peak had become an industry resolution."),
        ],
        "sequence": [
            ("1993-1995", "Precondition", "CERN releases the Web for free use; Mosaic simplifies browsing; NSFNET traffic reaches 17.8tn bytes per month by end-1994; the backbone shifts to commercial operation on 1995-04-30.", "Reduces adoption friction, demonstrates latent network demand, and creates a commercial market for connectivity before the public-equity breakout.", "[S21][S22][S23]"),
            ("1995-08-09", "Breakout", "Netscape prices at $28 and closes at $58.25 despite lacking durable profitability.", "Proves that public equity can fund internet firms earlier than traditional profitability standards allowed, creating a credible exit and financing channel.", "[S3][S26]"),
            ("1996-1999", "Validation", "Operating-company IPOs reach 689 in 1996; 1999 IPO proceeds reach $64.8bn; Amazon sales rise 169%; IT/software investment reaches about $407bn.", "Repeated financing success and real operating adoption reinforce spending and forward expectations. This validates the cycle's core without proving the return on every marginal capacity addition.", "[S1][S24][S25]"),
            ("1997-10", "Pullback", "Asian financial stress interrupts risk appetite without breaking domestic IT investment momentum.", "A pullback rather than an end because the demand and funding mechanisms recover.", "[S2]"),
            ("1997-12-10", "Validation / deployed usage", "Ciena's FY1997 10-K reported $373.8m of DWDM-system revenue versus $54.8m in FY1996. It said MultiWave began carrying live traffic on Sprint in October 1996, with field acceptance and live traffic during FY1997 on WorldCom, Teleway, and DTI networks.", "This is the missing continuation evidence: the technology was operating in carrier networks and producing rapidly growing paid equipment revenue. It validates deployment, not the carrier's eventual return on the network asset.", "[S19]"),
            ("1998-08 to 10", "Pullback", "Russia/LTCM risk shock causes a deeper valuation reset; Federal Reserve easing and resumed capital access support recovery.", "Shows that macro drawdowns can be retraced while the cycle's operating evidence remains positive.", "[S2]"),
            ("1998-12-10", "Validation / early price warning", "Ciena's FY1998 10-K reported revenue of $508.1m versus $413.2m in FY1997 and DWDM customers rising from five to fourteen. Gross margin fell to 49.6% from 59.7%, largely because of lower selling prices; the company expected continued pricing pressure.", "The trend was continuing through broader deployment and revenue growth, but the first economic warning was already observable. This is precisely the distinction between validation of quantity and validation of return.", "[S20]"),
            ("1999-08-09", "Validation / supplier earnings", "SDL's Q2 filing reported revenue up 52% year over year to $43.2m, product revenue up 65%, and gross margin at 42% versus 31%. Management attributed the improvement in part to the mix of fiber-optic communications products and increased pump-laser shipments for undersea fiber cable.", "This is a dated, income-statement-level validation: optical demand was producing orders, revenue, and improved supplier margin. It remains insufficient as a carrier return-on-capital test because it measures the equipment supplier, not the buyer's utilization or price realization.", "[S16]"),
            ("1999-12-10", "Validation / early counter-condition", "Ciena's FY1999 report showed revenue-generating optical-transport customers rising from 14 to 27, yet revenue declined 5.1% to $482.1m and gross margin fell to 37.8% from 49.6%, largely because of lower selling prices. The company expected continued gross-margin pressure from competitor discounting.", "This is the key mixed signal: demand breadth and installed base still validated the technology, but the earnings quality was already weakening. It should not be compressed into an unqualified validation event.", "[S17]"),
            ("1999-2000", "Maturity / supply response", "Telecom spending and entrant activity accelerate; fiber routes and WDM capacity multiply faster than paid utilization and pricing evidence. The FCC identified significant unused high-capacity fiber, including 10.2m fiber miles of dark fiber at local exchange carriers serving about 90% of customers at year-end 1999.", "The key transition: capex becomes a forecast of supply, not a confirmation of demand. Dark fiber is not evidence of zero usage; it is evidence that installed capacity has outrun active use and must earn its return through future utilization and price.", "[S6][S9][S13]"),
            ("1999-Mar. 2000", "Early warning / financing quality", "The negative-earnings share of IPOs reaches 76% in 1999, and those issuers average 81% first-day returns versus 40.2% for profitable issuers.", "Capital access is improving as marginal issuer economics deteriorate, showing that financing success has become an unreliable proxy for business sufficiency.", "[S24]"),
            ("2000-03", "Peak / market boundary", "Nasdaq reaches its cycle peak on 2000-03-10.", "The peak dates the market turn but is not, by itself, evidence that underlying network economics had already failed. The end case must rest on the later operating and financing data.", "Saved price data"),
            ("2000-03-20", "Financing break / credibility shock", "Barron's identifies at least 51 of 207 internet firms with no more than twelve months of cash; MicroStrategy announces a revenue restatement.", "Makes external-capital dependence and accounting risk visible, helping close the equity window that had financed losses and capacity.", "[S27][S28]"),
            ("2000-03-30", "Retrospective operating confirmation", "SDL's FY1999 Form 10-K reported fiber-optic communications product revenue up 179% year over year and said DWDM demand accelerated significantly in 1999. The filing came 20 days after the Nasdaq peak.", "The result confirms that the 1999 optical buildout was real. Its timing limits causal use for the run-up: it is evidence about the preceding operating period, not a catalyst for a move that had already peaked.", "[S18]"),
            ("2001-04", "Counter-condition / end evidence", "JDS Uniphase said the industry had experienced a dramatic downturn since the beginning of 2001: carrier network deployment and capital spending fell because installed capacity had outrun bandwidth demand and capital markets had tightened. It began restructuring in April, with planned workforce reduction from about 29,000 to 13,000.", "This is hard evidence that the feedback loop had reversed: the same low-cost capital and buildout that expanded capacity now left carriers and suppliers cutting inventory, deployment, and fixed costs.", "[S11]"),
            ("2001", "Resolution", "Nortel described carrier focus shifting from new networks to utilization and return on invested capital, with reduced purchases, excess network assets and shared bandwidth, bankruptcies, and pricing pressure. Its 2001 gross margin fell to 19.1% from 45.9% in 2000.", "Demand for the internet survives, but returns on incremental network capital do not. The end is demonstrated by simultaneous deterioration in financing, deployment, utilization economics, inventory, and supplier margins, rather than the price peak alone.", "[S7][S8]"),
        ],
        "phases": [
            ("Preconditions", "1993-1995", "CERN put the Web software in the public domain in April 1993, Mosaic made graphical browsing accessible, NSFNET traffic reached 17.8tn bytes per month by end-1994, and the backbone shifted to commercial operation in April 1995. These enabling events occurred before the August 1995 equity breakout.", "The setup was not later productivity data. It was open standards, lower usage friction, visible traffic, and a private market for connectivity that made a commercial investment cycle possible. [S21][S22][S23]"),
            ("Breakout", "1995-08-09", "Netscape priced at $28 and closed at $58.25 despite lacking durable profitability. The debut made the internet theme investable and demonstrated unusual public-market receptivity to early-stage web companies.", "The breakout opened a financing mechanism. Netscape did not finance the whole infrastructure cycle directly; its IPO showed founders, venture investors, underwriters, and suppliers that public equity could fund growth before profitability. [S3][S26]"),
            ("Continuation and validation", "1996-mid 1999", "Validation came from both financing and operations. Operating-company IPOs reached 689 in 1996; 1999 IPO proceeds reached $64.8bn; Amazon sales rose 169%; IT/software investment reached about $407bn; Ciena documented live WDM traffic and rapidly growing system revenue; and SDL reported strong optical supplier earnings.", "Repeated issuance success validated access to capital, while users, sales, deployments, IT spending, and supplier earnings validated real demand. Together they reinforced forward expectations and further capex, without proving the return on every marginal asset. [S1][S16][S19][S24][S25]"),
            ("Early warning and excess", "1998-2000-03-09", "The strongest warning was divergence. Ciena's gross margin fell from 59.7% to 49.6% and then 37.8% as selling prices weakened. The negative-earnings share of IPOs reached 76% in 1999, while negative-earnings issuers averaged 81% first-day returns. The FCC documented 10.2m dark-fiber miles at year-end 1999.", "Capital access was improving while issuer quality, pricing, and paid utilization evidence weakened. Dark fiber is especially important because it is physical proof that installed supply was not yet carrying monetized traffic. [S13][S17][S20][S24]"),
            ("Resolution", "2000-03-10 to 2002-10-04", "The Nasdaq peaked on March 10. Ten days later, Barron's identified 51 of 207 firms with no more than twelve months of cash and MicroStrategy announced a restatement. The Fed funds target reached 6.5%; operating-company IPOs fell from 382 in 2000 to 80 in 2001; carrier capex cuts, restructuring, and margin collapse then confirmed the overbuild.", "The end required both market and operating proof: the financing window closed, weaker firms could not refinance losses, and infrastructure buyers cut spending. Internet usage survived, but the externally subsidized capital-formation regime did not. [S7][S11][S24][S27][S28]"),
        ],
        "drivers": [
            ("IT productivity", "High", "Falling technology cost and higher capability expanded the set of economically viable projects.", "It validated the technology, but not the profitability of every supplier.", "Productivity and IT-capital contribution accelerated in 1995-2000; SDL's Q2 1999 earnings later showed actual optical component demand. [S1][S2][S16]", "No"),
            ("Equity financing", "Critical", "Rising share prices reduced the cost of funding and enabled new competitors to build quickly.", "This was reflexive: valuation created the future supply that later impaired returns.", "The post-2000 capital-market tightening immediately reduced network spending. [S7]", "Yes"),
            ("Telecom capex", "Critical", "Network investment was needed to carry rising traffic and enable new services.", "Capex became destructive when it outran paid utilization and pricing power.", "Industry spending exceeded $120bn in 2000; Ciena documented 1999 price and margin pressure before later filings described excess capacity. [S6][S7][S17]", "Yes"),
            ("Falling equipment prices", "High", "Lower cost per unit of computing and bandwidth supported adoption.", "Fast capacity growth also lowered barriers to entry and increased commoditization.", "Fed commentary links declining IT prices to stronger investment. [S4]", "Partly"),
        ],
        "pullbacks": [
            ("Oct.-Dec. 1997", "-14.1%", "Risk reset", "Asian financial stress reduced risk appetite after the Nasdaq's 1997-10-09 high.", "The productivity, IT-investment, and financing backdrop remained intact; the drawdown did not yet coincide with a telecom utilization, pricing, or carrier-capex break.", "The Nasdaq recovered to new highs before the 1998 shock, while technology investment continued. [S1][S2]", "Recovered before the 1998 cycle high; no new end evidence emerged during the drawdown"),
            ("Aug.-Oct. 1998", "-29.5%", "Risk reset", "Russia's default and LTCM stress produced a broad liquidity and risk-aversion shock, not a discrete collapse in internet adoption.", "IT investment and productivity evidence remained positive; the Federal Reserve cited global and U.S. financial-market adjustments when it lowered rates in September 1998.", "Risk appetite and capital access recovered while IT investment resumed. [S2][S10]", "+255.8% from the 1998-10-08 trough to the 2000-03-10 peak"),
            ("Mar. 2000-Dec. 2001", "-61.4%", "End signal", "The price decline followed the market peak, but the decisive change was later: carrier deployment and capex fell as capacity, inventory, financing, and supplier margins deteriorated.", "The evidence that had made 1997 and 1998 retraceable no longer held. Carrier purchases moved from new construction to utilization and return on invested capital; suppliers reported excess capacity, pricing pressure, and restructuring.", "JDS Uniphase and Nortel recorded the operating break in 2001. [S7][S11]", "Resolution, not a buy-the-dip classification within the original cycle"),
        ],
        "lessons": [
            ("Real, Wrong Vehicle", "A genuine productivity transition can coexist with poor returns for the firms that overbuild its infrastructure."),
            ("Capital Creates Supply", "When equity appreciation directly finances capacity, price strength can become a leading indicator of future oversupply."),
            ("Utilization First", "Track traffic, pricing, and return on invested capital alongside capex; capex alone is not demand validation."),
            ("Financing Is Cyclical", "A trend can reverse quickly when the capital market that funded the buildout closes."),
        ],
        "sources": [
            ("S1", "BEA/BLS industry production account", "https://apps.bea.gov/scb/issues/2022/06-june/0622-integrated-industry-level-production.htm", "IT-capital and productivity data for 1995-2000."),
            ("S2", "Federal Reserve: Technology and the economy", "https://www.federalreserve.gov/boarddocs/speeches/2000/200001132.htm", "Contemporaneous account of productivity, investment, and equity-cost feedback."),
            ("S3", "NBER: Size of the dot-com bubble", "https://www.nber.org/papers/w12011", "Research framing for the late-1990s equity bubble."),
            ("S4", "Federal Reserve: Technological innovation and the economy", "https://www.federalreserve.gov/boarddocs/speeches/2000/20000405.htm", "High-tech capital-order evidence and productivity mechanism."),
            ("S5", "NBER: Digital infrastructure welfare effects", "https://www.nber.org/papers/w5770", "Evidence that infrastructure had real economic value."),
            ("S6", "SEC filing: telecom investment and excess capacity", "https://www.sec.gov/Archives/edgar/data/5907/000110465905007989/a05-4004_4425.htm", "Industry capex and excess-capacity evidence."),
            ("S7", "SEC filing: telecom adjustment in 2001", "https://www.sec.gov/Archives/edgar/data/72911/000113031902000168/t06646e10-k.htm", "Customer capex cuts, excess assets, and capital-market tightening."),
            ("S8", "SEC filing: carrier capex and access lines", "https://www.sec.gov/Archives/edgar/data/732717/000073271701000019/exh13.htm", "Carrier capex data during the peak period."),
            ("S9", "NBER: irreversible telecom investment", "https://www.nber.org/papers/w13269", "Why irreversible network capital requires a high return hurdle."),
            ("S10", "Federal Reserve: 1998 financial-market response", "https://www.federalreserve.gov/boarddocs/press/general/1998/19980929/", "September 1998 policy response to global and U.S. financial-market stress."),
            ("S11", "JDS Uniphase 2001 proxy and restructuring disclosure", "https://www.sec.gov/Archives/edgar/data/912093/000089155401505680/a70605.htm", "Carrier deployment and capex collapse, network overcapacity, inventory correction, and April 2001 restructuring evidence."),
            ("S12", "JDS Uniphase FY2000 Form 10-K", "https://www.sec.gov/Archives/edgar/data/912093/000091209300500006/body10k.htm", "Fiber and WDM technology, carrier equipment demand, and the traffic-growth thesis."),
            ("S13", "FCC: Deployment of Advanced Telecommunications Capability", "https://docs.fcc.gov/public/attachments/FCC-00-290A1.pdf", "Fiber-route expansion and documented unused high-capacity fiber at year-end 1999."),
            ("S14", "NTIA: Falling Through the Net", "https://www.ntia.gov/sites/default/files/data/fttn00/falling.htm", "Household internet-access data through August 2000."),
            ("S15", "U.S. Census: E-Commerce 1999", "https://www.census.gov/content/dam/Census/library/publications/2001/econ/1999estatstext.pdf", "Retail e-commerce scale and comparability caveat for 1999-2000 estimates."),
            ("S16", "SDL Q2 1999 Form 10-Q", "https://www.sec.gov/Archives/edgar/data/934741/000093474199000008/0000934741-99-000008-d1.html", "Filed 1999-08-09: supplier revenue, product shipments, and gross-margin validation for fiber-optic communications."),
            ("S17", "Ciena FY1999 Form 10-K", "https://ir.ciena.com/static-files/f28a5298-9db0-4ed1-9e29-ccae49ae8212", "Signed 1999-12-10: optical-customer breadth, lower selling prices, and margin compression before the Nasdaq peak."),
            ("S18", "SDL FY1999 Form 10-K", "https://www.sec.gov/Archives/edgar/data/934741/000093474100000002/0000934741-00-000002-d1.html", "Filed 2000-03-30: FY1999 fiber-optic communications revenue and DWDM-demand evidence, with timing after the market peak."),
            ("S19", "Ciena FY1997 Form 10-K", "https://www.sec.gov/Archives/edgar/data/936395/000095013397004148/0000950133-97-004148.txt", "Filed 1997-12-10: live WDM traffic, carrier field acceptance, and early DWDM-system revenue."),
            ("S20", "Ciena FY1998 Form 10-K", "https://www.sec.gov/Archives/edgar/data/936395/000095013398004086/0000950133-98-004086.txt", "Filed 1998-12-10: revenue and customer breadth alongside lower-selling-price margin pressure."),
            ("S21", "CERN: Licensing the Web", "https://home.cern/science/computing/birth-web/licensing-web/", "CERN's 1993 release of the Web software for free public use."),
            ("S22", "National Science Foundation: The Internet", "https://www.nsf.gov/about/history/nsf0050/pdf/internet.pdf", "NSFNET traffic growth and the April 1995 transition to commercial backbone service."),
            ("S23", "NCSA: Mosaic adoption history", "https://www.ncsa.illinois.edu/2022/05/03/a-32-year-superstar-in-cyberinfrastructure-retires/", "Contemporaneous Mosaic download growth and browser-distribution evidence."),
            ("S24", "Jay Ritter: IPO Statistics", "https://site.warrington.ufl.edu/ritter/files/IPO-Statistics.pdf", "Operating-company IPO counts, proceeds, first-day returns, and negative-earnings issuer share."),
            ("S25", "Amazon 1999 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1018724/000089102000000622/0000891020-00-000622.txt", "Amazon sales, customer accounts, and operating-loss evidence for 1999."),
            ("S26", "Los Angeles Times: Netscape first trading day", "https://www.latimes.com/archives/la-xpm-1995-08-10-fi-33590-story.html", "Contemporaneous Netscape offer and first-day closing prices."),
            ("S27", "Barron's: Burning Up", "https://www.barrons.com/articles/SB953335580704470544", "Contemporaneous March 2000 cash-runway warning for internet companies."),
            ("S28", "SEC: MicroStrategy accounting proceeding", "https://www.sec.gov/enforcement-litigation/administrative-proceedings/34-43724", "Accounting-restatement and revenue-recognition credibility evidence."),
        ],
    },
    {
        "slug": "ai_compute",
        "title": "AI Compute",
        "subtitle": "Generative AI adoption, hyperscaler capex, and accelerated-computing supply | 2022-present",
        "asset": "SMH",
        "anchor": ("price", "SMH", "2021-11-30", "2026-07-24"),
        "benchmark": ("^GSPC", "2021-11-30", "2026-07-24"),
        "breakout": "2023-05-24",
        "trough": "2022-10-14",
        "peak": "2026-06-22",
        "end": "2026-07-23",
        "overview": "Generative AI turned accelerated compute into a strategic infrastructure category. The early demand signal was AI training and inference workloads, initially led by cloud providers, AI-model builders, and consumer-internet platforms; supplier earnings then confirmed those workloads were consuming scarce compute. The next question is capital efficiency: whether the unusually large, partly non-AI-specific hyperscaler buildout is converting into durable revenue, utilization, and returns.",
        "snapshot": [("Cycle status", "Active: capacity and ROI test"), ("Core catalyst", "AI-workload demand becomes supplier revenue"), ("Key validations", "Earnings, capex, and capacity commitments"), ("Current test", "Utilization, margins, and payback")],
        "thesis": "AI workloads have repeatedly validated compute demand. The harder question is whether workload growth, utilization, and monetization can absorb the capacity and long-dated supply commitments now being made across the stack. Spend alone validates urgency, not return on capital; that requires revenue conversion, margins, and contracted or observed utilization.",
        "spine": [
            ("1", "Nov. 2022", "ChatGPT makes AI workloads strategically urgent", "Positive adoption impulse: the public launch made generative-AI capability legible to consumers, boards, and enterprise buyers.", "Implication: urgency to secure compute rose before downstream application ROI was proven. [S1]"),
            ("2", "May 2023", "NVIDIA converts workload demand into a financial breakout", "Positive earnings impulse: NVIDIA reported $4.28bn of Data Center revenue and guided the following quarter to $11.0bn of total revenue.", "Implication: this is the single price-confirmed breakout because it translated workloads into an unexpected supplier order and revenue signal; it did not prove implementer monetization. [S2]"),
            ("3", "May 2024", "Data Center revenue validates demand breadth", "Positive continuation impulse: NVIDIA Q1 FY25 Data Center revenue reached $22.6bn, up 427% year over year, while Microsoft maintained higher AI and cloud investment intent.", "Implication: supplier revenue and customer capex independently confirmed that the compute buildout had broadened beyond an initial product launch. [S4][S5]"),
            ("4", "2025", "Capex and commitments turn demand into a capacity buildout", "Mixed reflexive impulse: Alphabet, Meta, and Amazon reported $291.9bn of 2025 capex or cash capex in aggregate, while NVIDIA's capacity and inventory commitments reached $30.8bn.", "Implication: the scale validates urgency and capital availability, but the figures are not pure AI spend and increasingly embed future utilization assumptions. [S6][S7][S8][S9][S13]"),
            ("5", "Apr. 2026", "Microsoft supplies the clearest monetization read-through", "Mixed economic impulse: Microsoft disclosed $37bn of AI annual revenue run rate, up 123% year over year, alongside $31.9bn of quarterly capex and roughly $190bn expected calendar-2026 capex; Microsoft Cloud gross margin fell to 66% because of AI infrastructure and usage.", "Implication: demand is converting into revenue, but the capex and margin burden makes this a payback test rather than a clean asset-level ROI validation. [S12]"),
            ("6", "Jun. 2026", "SMH reaches its selected high as the return test becomes central", "Current-state inflection: the anchor reaches its selected cycle high after the buildout has shifted from an early scarcity trade to a capacity, power, utilization, and payback test.", "Implication: persistent capex cuts, declining cloud or AI revenue, lower gross-margin dollars, inventory stress, or weaker contract visibility would be counter-conditions, not ordinary volatility. [S7][S10][S12]"),
        ],
        "mechanism_audit": {
            "title": "Mechanism Audit: AI Compute",
            "intro": "The same causal layers used in dotcom separate a genuine compute-demand surge from the still-unproven return on the marginal infrastructure cohort. AI-workload demand and supplier revenue can validate the buildout while remaining insufficient to prove application-level ROI or asset-level return on capital.",
            "rows": [
                ("Enabler", "GPUs, high-bandwidth networking, cloud platforms, and large-model research existed before the public breakout. NVIDIA's FY2024 filing described accelerated-computing demand and supply constraints. [S3]", "A deployable technical stack could turn a sharp increase in model-training and inference workloads into immediate infrastructure demand.", "Technical capability does not establish paid workload growth, application adoption, or returns on capacity. [S3]"),
                ("Observed workload demand", "NVIDIA's May 2023 guidance and FY2024 Data Center growth tied AI demand to cloud providers, consumer-internet platforms, enterprise customers, and model builders; Q1 FY25 Data Center revenue reached $22.6bn, up 427%. [S2][S3][S5]", "The demand was broader than a single customer or demonstration and was consuming scarce compute.", "Supplier demand does not by itself prove that end users or implementers earn sufficient returns from AI products. [S2][S3][S5]"),
                ("Economic validation", "Alphabet reported 2025 Google Cloud revenue of $58.7bn and $13.9bn of segment operating income; Amazon reported AWS revenue of $128.7bn and $45.6bn of operating income; Microsoft reported $37bn of AI annual revenue run rate. [S8][S12][S13]", "Cloud and AI-related revenue is providing evidence of absorption and monetization beyond chip sales.", "Cloud segments include non-AI demand, AI ARR is not an asset-level return, and no major platform discloses a clean AI-only ROIC. [S8][S12][S13]"),
                ("Capital and supply response", "Alphabet, Meta, and Amazon reported $91.4bn, $72.22bn, and $128.3bn of 2025 capex or cash capex, respectively. NVIDIA disclosed $30.8bn of capacity and inventory commitments; Microsoft expects roughly $190bn of calendar-2026 capex. [S7][S8][S9][S12][S13]", "The buildout has become broad, capital-intensive, and reinforced by supplier and customer commitments.", "Reported capex includes non-AI infrastructure and, standing alone, is a supply response rather than demand validation. [S8][S9][S12][S13]"),
                ("Return test", "Microsoft's AI annual revenue run rate exceeded $37bn, but Microsoft Cloud gross margin fell to 66% year over year because of AI infrastructure investment and product usage. [S12]", "The cycle now has measurable monetization and cost-of-capacity read-throughs that can be monitored.", "A revenue run rate, cloud operating income, or management statement about contracted GPUs does not establish the return on each data-center or GPU cohort. [S12]"),
                ("Counter-condition", "NVIDIA warns that demand mis-estimation can leave excess inventory or capacity obligations; hyperscaler disclosures show rapidly rising commitments and depreciation exposure. [S7][S8][S9][S12]", "The destructive mechanism would be capacity and commitments scaling faster than utilization, revenue, price, and gross-margin dollars.", "One weak quarter or architecture transition is not an end signal without persistent deterioration in spend, utilization, contract quality, or economics."),
            ],
        },
        "decision_framework": {
            "title": "Current Decision Framework",
            "intro": "The dotcom precedent does not imply that AI compute repeats its outcome. It identifies the unresolved economic relationship that current evidence must answer.",
            "rows": [
                ("Continuation question", "Will incremental AI capex produce enough durable revenue and cash flow to sustain or exceed hyperscaler spending expectations?"),
                ("Validated evidence", "AI compute workloads, supplier revenue, cloud demand, and multi-company capex are clearly validated; application-level ROI and asset-level returns are not."),
                ("Next validation", "Track AI revenue, cloud consumption, utilization, contract quality, gross-margin dollars, and free-cash-flow conversion as capacity comes online."),
                ("Counter-condition", "Persistent capex cuts, weaker workload or cloud revenue, falling utilization or price, declining gross-margin dollars, inventory stress, or commitments that no longer match demand."),
                ("Precedent link", "Like dotcom, real usage can coexist with inadequate marginal returns; the relevant difference is today's hyperscaler cash generation, platform concentration, and potential inference demand."),
            ],
        },
        "events": [
            ("2022-11-30", "1", "ChatGPT public launch: adoption catalyst", "S1"),
            ("2023-05-24", "2", "NVIDIA guidance: price-confirmed breakout", "S2"),
            ("2024-05-22", "3", "NVIDIA Data Center revenue validation", "S5"),
            ("2025-02-26", "4", "Blackwell and capacity-commitment test", "S6"),
            ("2026-04-29", "5", "Microsoft: $37bn AI ARR and $190bn capex guide", "S12"),
            ("2026-06-22", "6", "SMH cycle high: ROI test intensifies", "PRICE"),
        ],
        "top_events": [
            ("Application catalyst", "Nov. 2022", "ChatGPT made generative AI visible, creating an immediate urgency to secure compute and build products."),
            ("Earnings shock", "May 2023", "NVIDIA's guidance transformed the narrative into an observable order and revenue inflection."),
            ("Hyperscaler confirmation", "2024-2025", "Actual reported spend and commitments broadened validation from one supplier to a large multi-company infrastructure buildout."),
            ("Payback test", "2025-2026", "Cloud revenue, AI run-rate revenue, gross-margin pressure, free cash flow, and contracted utilization matter more than another capex headline."),
        ],
        "sequence": [
            ("2022 H1-H2", "Precondition", "A rate and inventory reset depresses semiconductor expectations while the technical stack for large models already exists.", "Creates an asymmetric starting point if large-model training and inference workloads become economically urgent.", "Saved price data"),
            ("2022-10-14", "Trough", "SMH establishes the identified cycle trough.", "Defines the start of the cycle-return window rather than a claim that the broader technology trend began that day.", "Saved price data"),
            ("2022-11-30", "Precondition / adoption catalyst", "ChatGPT launches publicly.", "Makes generative-AI capability legible to consumers, boards, and enterprise buyers before the investable compute signal is confirmed.", "[S1]"),
            ("2023-05-24", "Price-confirmed breakout", "NVIDIA reports $4.28bn Data Center revenue and guides $11.0bn next-quarter total revenue.", "The surprise converts visible AI workload demand into a direct compute-demand signal and is the report's single breakout boundary; it does not by itself prove downstream application monetization.", "[S2]"),
            ("2023 H2", "Validation", "Accelerated-computing demand broadens through cloud providers, consumer-internet platforms, enterprise customers, and AI-model builders.", "Reduces the risk that compute-workload demand is a one-customer or one-use-case spike; it remains distinct from proving broad application ROI.", "[S3]"),
            ("2024-05", "Validation", "NVIDIA Q1 FY25 Data Center revenue reaches $22.6bn, up 427% year over year; Microsoft maintains higher AI/cloud capex intent.", "Confirms revenue conversion and customer willingness to fund the physical buildout.", "[S4][S5]"),
            ("2024-2025", "Pullback / transition", "Architecture transitions and rate sensitivity create volatility while Hopper and then Blackwell demand remain strong.", "A valid pullback requires the supply constraint, customer capex, and actual revenue to remain intact.", "[S5][S6]"),
            ("2025", "Validation / capex scale", "Alphabet, Meta, and Amazon report $91.4bn, $72.22bn, and $128.3bn of 2025 capital expenditure or cash capital expenditure, respectively: $291.9bn in aggregate across those three companies before Microsoft and other buyers.", "The number demonstrates the scale of the infrastructure buildout, but it is not an AI-only total: Alphabet includes technical infrastructure broadly, Meta includes AI and its core business, and Amazon includes AWS and fulfillment capacity.", "[S8][S9][S13]"),
            ("2025", "Reflexive expansion", "Blackwell ramps; NVIDIA revenue and hyperscaler commitments accelerate alongside supplier supply-capacity commitments.", "Funding and orders reinforce each other, but increasingly embed forecasts of future utilization.", "[S6][S7][S8][S9]"),
            ("2026-04-29", "ROI / capex test", "Microsoft reports $37bn AI annual revenue run rate, up 123% year over year, alongside $31.9bn quarterly capex and a roughly $190bn calendar-2026 capex expectation.", "It is the clearest disclosed direct-monetization signal, but also shows the scale of the payback burden. Microsoft Cloud gross margin is 66%, down year over year because of AI infrastructure and growing AI usage.", "[S12]"),
            ("2026-06-22", "Peak / current test", "SMH reaches its identified cycle high before the report cutoff.", "The issue shifts from scarcity to payback, utilization, power, and the durability of contracted demand.", "Saved price data; [S10][S12]"),
        ],
        "phases": [
            ("Preconditions", "2022", "GPU compute, cloud platforms, high-bandwidth networking, and large-model research existed before the public breakout. Semiconductor equities were also coming out of a rate and inventory reset, creating a depressed-expectations setup in the anchor asset.", "The prerequisite was technical capability plus deployable infrastructure. It made a rapid increase in training and inference workloads capable of producing immediate hardware demand rather than only a long-duration software narrative."),
            ("Breakout", "Nov. 2022-May 2023", "ChatGPT made generative AI visible to consumers and enterprises on 2022-11-30. The decisive financial catalyst came in May 2023, when NVIDIA reported $4.28bn quarterly Data Center revenue and guided the next quarter to $11.0bn of total revenue.", "The second event mattered more for the capex cycle: it translated AI-workload demand into an unexpected order and revenue impulse for the compute supplier. It did not demonstrate that software implementers had already monetized AI at scale. [S1][S2]"),
            ("Validation", "2023-2024", "NVIDIA fiscal-2024 Data Center revenue rose 217%, driven by cloud providers, consumer-internet platforms, enterprise customers, and AI-model builders. Microsoft said it would increase FY25 capital expenditures to meet AI and cloud demand; NVIDIA then reported Q1 FY25 Data Center revenue of $22.6bn, up 427% year over year.", "This was operating validation of compute-workload demand. It linked the thematic story to supplier revenue, margins, customer investment, and an observable physical bottleneck rather than relying on model demonstrations. Broad application monetization and implementer ROI remained separate, later-stage evidence. [S3][S4][S5]"),
            ("Broadening buildout", "2025", "The buildout broadened from Hopper to Blackwell and from a supplier-only story to hyperscaler infrastructure. NVIDIA reported $115.2bn fiscal-2025 Data Center revenue, up 142%, while its capacity and inventory commitments rose to $30.8bn. Alphabet, Meta, and Amazon then reported $91.4bn, $72.22bn, and $128.3bn of 2025 capex or cash capex, respectively.", "The $291.9bn three-company total establishes an unusually large buildout, but it is deliberately not called AI capex: the disclosures also cover core cloud, technical infrastructure, and, for Amazon, fulfillment capacity. Its evidentiary value is the scale of the capital response, not a precise AI-spend total. [S6][S7][S8][S9][S13]"),
            ("Monetization and return read-through", "2025-2026", "The evidence now includes more than supplier sales. Alphabet reported 2025 Google Cloud revenue of $58.7bn, up 36%, and $13.9bn of segment operating income, versus $6.1bn in 2024. Amazon reported AWS revenue of $128.7bn, up 20%, and $45.6bn of operating income. Meta reported $200.97bn of total revenue, up 22%; ad impressions rose 12% and average ad price 9%, with management attributing price improvement largely to ad-targeting and measurement tools. Microsoft reported $37bn of AI annual revenue run rate, up 123%. ", "These are material return read-throughs, but none is a clean AI project IRR. Cloud metrics also include non-AI demand; Meta's advertising improvement is not attributable solely to generative AI; and Microsoft's ARR is a run rate rather than a disclosed asset-level return. The report therefore treats them as evidence of absorption and monetization, not proof that every data-center dollar has earned its cost of capital. [S8][S9][S12][S13]"),
            ("Reflexive expansion", "2025-2026", "Customer and supplier commitments grew together. Alphabet disclosed $149.1bn of commitments at year-end 2025, mainly technical infrastructure and inventory orders; Meta disclosed $131.05bn of contractual commitments, largely cloud capacity, servers, networks, and data centers. Microsoft expects roughly $190bn of calendar-2026 capex, including about $25bn from higher component pricing.", "This is reflexive when supplier earnings strengthen customer willingness to spend and customer spending strengthens supplier guidance. It is productive while utilization and monetization validate the loop; it becomes self-destructive if each party is underwriting the other's projected demand, or if new capacity is placed before demand supports its depreciation and power cost. [S8][S9][S12]"),
            ("Current status", "Active", "The anchor reached its cycle high on 2026-06-22 and remains below it at the report cutoff. Supplier earnings, disclosed cloud economics, and commitments support a validation-phase assessment, but the cycle has moved beyond an early scarcity trade into a capacity-and-ROI test. Microsoft Cloud gross margin was 66% in FY26 Q3, down year over year because of continued AI infrastructure investment and growing AI product usage.", "End signals would be persistent hyperscaler capex cuts, weakening cloud/AI revenue or utilization, declining gross-margin dollars despite higher spend, rising inventory provisions, lower contract visibility, or a compute-efficiency shock not offset by inference demand. [S7][S10][S12]"),
        ],
        "drivers": [
            ("Visible adoption", "Critical", "ChatGPT converted an abstract capability into a broad demand signal.", "It accelerated customer urgency and budget release.", "Public launch and rapid enterprise experimentation. [S1]", "No"),
            ("Compute scarcity", "Critical", "Training and inference required scarce GPUs, networking, data centers, and power.", "Scarcity supported pricing and supplier earnings until supply scales or demand changes.", "NVIDIA repeatedly described strong demand and capacity commitments. [S3][S7]", "Partly"),
            ("Hyperscaler capex", "Critical", "Large platforms could fund infrastructure before end demand fully matured.", "It validates demand only when paired with usage, cloud revenue, and return-on-capital evidence.", "Alphabet, Meta, and Amazon reported $291.9bn of 2025 capex or cash capex in aggregate; Microsoft expects roughly $190bn in calendar 2026. [S8][S9][S12][S13]", "Yes"),
            ("Supply commitments", "High", "Prepayments and long-term agreements secured constrained components.", "They become destructive if the demand forecast resets faster than the commitment can be unwound.", "NVIDIA disclosed $30.8bn of relevant obligations at FY25 end. [S7]", "Yes"),
            ("Monetization and ROI", "Critical", "Infrastructure earns its return only when workload utilization becomes recurring revenue and supports gross profit after depreciation, power, and lease costs.", "The destructive transition is rising capex and depreciation without matching revenue, gross-margin dollars, utilization, or contract quality.", "Cloud and AI revenue, operating income, paid usage, and free cash flow provide partial read-through; no major platform discloses an AI-only ROIC. [S8][S9][S12][S13]", "No"),
        ],
        "capex_audit": {
            "intro": "Reported spend confirms the scale of the buildout, but the accounting categories are not a pure AI-spend measure. This audit separates the capital commitment from evidence that the capacity is being absorbed and from the still-unanswered asset-level return question.",
            "rows": [
                ("Alphabet", "$91.4bn 2025 capex, up from $52.5bn in 2024 (+74%). It also reported $149.1bn of purchase commitments, mostly technical infrastructure and inventory orders.", "Google Cloud revenue reached $58.7bn (+36%) and segment operating income $13.9bn, versus $6.1bn in 2024.", "Positive cloud profitability and rising backlog are evidence of capacity absorption, not an AI-only return. Alphabet does not allocate shared AI R&D or infrastructure by product.", "Technical infrastructure supports AI but also Google's existing services; 2025 depreciation was $21.1bn, making the future cost burden material. [S8]"),
                ("Meta", "$72.22bn 2025 capex including finance-lease principal; management guides $115bn-$135bn for 2026 to support AI efforts and the core business.", "2025 operating cash flow was $115.8bn and implied free cash flow after the disclosed capex was about $43.6bn. Revenue rose 22%; ad impressions rose 12% and average ad price 9%.", "Management attributes the price improvement largely to better targeting and measurement tools, a credible internal-ROI signal, but not a disclosed return on generative-AI infrastructure.", "The spend also supports Meta's core business; attribution from ads to AI is not separately disclosed. Track whether ad pricing and cash generation keep covering rising depreciation, power, and lease costs. [S9]"),
                ("Amazon", "$128.3bn 2025 cash capex, up from $77.7bn in 2024 (+65%). Amazon says the majority supports AWS growth, but the total also funds fulfillment capacity.", "AWS revenue was $128.7bn (+20%) and AWS operating income $45.6bn, up from $39.8bn.", "The AWS segment remains highly profitable while infrastructure is expanding, supporting a demand-absorption case. It does not isolate AI revenue, AI utilization, or the return on the 2025 capex cohort.", "Do not compare AWS operating income directly with company-wide capex: the numerator and denominator cover different assets and businesses. [S13]"),
                ("Microsoft", "$31.9bn FY26 Q3 capex; about two thirds was short-lived GPUs and CPUs. Management expects roughly $190bn of calendar-2026 capex, including about $25bn from higher component pricing.", "AI annual revenue run rate surpassed $37bn (+123% year over year); Microsoft Cloud revenue was $54.5bn (+29%) and Azure demand still exceeded available supply.", "This is the clearest direct AI-revenue disclosure in the group. Management says much GPU capacity is contracted for most of its useful life, but that is a management assertion rather than an externally disclosed AI asset-level return.", "Microsoft Cloud gross margin fell to 66% because of AI infrastructure and product usage. Track gross-margin dollars, contract quality, utilization, and counterparty concentration, not ARR alone. [S12]"),
            ],
            "monitor": [
                ("Revenue conversion", "AI ARR, cloud consumption, paid usage, and revenue backlog must continue to grow as capacity comes online."),
                ("Capital yield", "Gross-margin dollars, depreciation, power and lease costs, and free cash flow show whether growth is earning through the asset base."),
                ("Contract quality", "Duration, cancellation rights, counterparty concentration, and the gap between contracted and recognized revenue determine whether utilization is durable."),
                ("Supply response", "GPU availability, data-center delivery, and power capacity should be tracked against demand; falling scarcity without equal inference growth is the destructive transition."),
            ],
        },
        "pullbacks": [
            ("Jul.-Aug. 2024", "-24.8%", "Risk reset", "Rate sensitivity and Blackwell-transition uncertainty drove a sharp semiconductor de-risking from the 2024-07-10 high to the 2024-08-07 trough.", "NVIDIA's Q2 FY25 result, released shortly after the trough, reported $26.3bn of Data Center revenue, up 154% year over year and 16% sequentially; Hopper demand remained strong and Blackwell samples were shipping.", "The supplier's revenue and product-transition evidence remained intact, so the drawdown was an expectations reset rather than a compute-demand break. [S14]", "+22.2% from the 2024-08-07 trough to the 2025-02-19 interim high before the next reset"),
            ("Feb.-Apr. 2025", "-30.1%", "Risk reset", "Model-efficiency, product-transition, and macro-risk concerns again reduced the market's willingness to underwrite sustained hyperscaler spend.", "The test was whether AI workloads and customer spend deteriorated. NVIDIA's post-trough Q1 FY2026 results reported $39.1bn of Data Center revenue, up 73% year over year, despite a $4.5bn H20 inventory and purchase-obligation charge.", "Supplier revenue reaccelerated, distinguishing a capacity-and-expectations reset from a completed demand-cycle break. [S11]", "+272.9% from the 2025-04-08 trough to the 2026-06-22 peak"),
        ],
        "lessons": [
            ("Application Then Earnings", "The strongest breakout combines a visible adoption catalyst with a near-term financial confirmation."),
            ("Capex Needs ROI", "Capex is validation only when utilization, revenue, and returns keep pace with it."),
            ("Commitments Matter", "Long lead-time supply agreements convert an upside surprise into a future downside risk if demand normalizes."),
            ("Physical Constraints", "Power, data-center capacity, networking, and packaging are as important as chip demand in a compute cycle."),
        ],
        "sources": [
            ("S1", "OpenAI: Introducing ChatGPT", "https://openai.com/index/chatgpt/", "Public application catalyst."),
            ("S2", "NVIDIA Q1 FY2024 results", "https://investor.nvidia.com/news/press-release-details/2023/NVIDIA-Announces-Financial-Results-for-First-Quarter-Fiscal-2024/", "Initial revenue and guidance inflection."),
            ("S3", "NVIDIA FY2024 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm", "Data Center growth, supply constraints, and risk factors."),
            ("S4", "Microsoft FY2024 Q4 earnings call", "https://www.microsoft.com/en-us/investor/events/fy-2024/earnings-fy-2024-q4", "Hyperscaler capex rationale."),
            ("S5", "NVIDIA Q1 FY2025 results", "https://investor.nvidia.com/news/press-release-details/2024/NVIDIA-Announces-Financial-Results-for-First-Quarter-Fiscal-2025/default.aspx", "Data Center revenue acceleration."),
            ("S6", "NVIDIA FY2025 CFO commentary", "https://investor.nvidia.com/files/doc_financials/2025/Q425/Q4FY25-CFO-Commentary.pdf", "Blackwell ramp and Data Center revenue."),
            ("S7", "NVIDIA FY2025 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm", "Purchase and capacity obligations."),
            ("S8", "Alphabet 2025 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm", "Technical-infrastructure commitments."),
            ("S9", "Meta 2025 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1326801/000162828026025534/meta-12312025x10kars.htm", "Cloud, server, network, and data-center commitments."),
            ("S10", "NVIDIA FY2026 results", "https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Financial-Results-for-Fourth-Quarter-and-Fiscal-2026/", "Latest earnings validation and inference-cost trend."),
            ("S11", "NVIDIA Q1 FY2026 results", "https://investor.nvidia.com/news/press-release-details/2025/NVIDIA-Announces-Financial-Results-for-First-Quarter-Fiscal-2026/", "Post-pullback Data Center revenue, H20 charge, and workload-demand evidence."),
            ("S12", "Microsoft FY2026 Q3 earnings call", "https://www.microsoft.com/en-us/investor/events/fy-2026/earnings-fy-2026-q3", "AI ARR, capex composition and guide, cloud margins, capacity constraints, and management's contracted-GPU-payback statement."),
            ("S13", "Amazon 2025 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm", "Cash capex, AWS revenue and operating income, and the AWS-versus-fulfillment allocation caveat."),
            ("S14", "NVIDIA Q2 FY2025 results", "https://investor.nvidia.com/news/press-release-details/2024/NVIDIA-Announces-Financial-Results-for-Second-Quarter-Fiscal-2025/default.aspx", "Post-July-2024-pullback Data Center revenue, Hopper demand, and Blackwell shipment evidence."),
        ],
    },
    {
        "slug": "russia_uranium",
        "title": "Uranium Fuel Security",
        "subtitle": "Physical-fund demand, supply discipline, and fuel-cycle security | 2021-2024",
        "asset": "URA",
        "anchor": ("price", "URA", "2020-01-01", "2025-08-06"),
        "benchmark": ("^GSPC", "2020-01-01", "2025-08-06"),
        "breakout": "2021-08-17",
        "trough": "2020-03-23",
        "peak": "2024-05-20",
        "resolution": "2024-08-05",
        "end": "2024-12-31",
        "overview": "The uranium cycle began before Russia's invasion. U.S. reserve policy, producer supply discipline, utility contracting, and the creation of a large physical-uranium buyer tightened the market in 2021; Russia's invasion then elevated the same thesis into a fuel-security and enrichment-risk narrative. URA is a broad uranium-equity proxy, not a Russia-specific asset.",
        "snapshot": [("Cycle status", "Completed: selected Aug. 2024 resolution"), ("Core catalyst", "SPUT capital-to-physical-buyer channel"), ("Key validations", "Term contracts, supply discipline, and fuel security"), ("Counter-condition", "Capacity support, inventories, and waiver mechanisms")],
        "thesis": "The first cycle began with a physical-market and contracting repricing, was amplified by fuel-security policy after 2022, and is treated as resolved at the August 2024 URA trough. Its self-destructive risk was capacity support and inventories reducing scarcity before long-term demand absorbed the new supply. The later deregulation and power-demand narrative is adjacent, not a continuation by assumption.",
        "spine": [
            ("1", "Aug. 2021", "SPUT opens a recurring capital-to-physical-buyer channel", "Positive breakout impulse: the trust's US$300m ATM program could issue units and purchase physical uranium, connecting investor capital directly to spot-market demand.", "Implication: this is the single breakout boundary because higher investor demand could reinforce physical buying and price expectations before the Russia shock. [S11][S12]"),
            ("2", "Oct. 2021", "Cameco validates pricing, contracting, and supply discipline", "Positive continuation impulse: Cameco reported spot prices up about 46%, term prices up almost 28%, and more than 20m pounds placed under long-term contracts year to date.", "Implication: the cycle had producer-price and utility-contract validation, rather than only a physical-fund or retail-flow narrative. [S13]"),
            ("3", "Feb. 2022", "Contracting and idle capacity validate the pre-invasion cycle", "Positive continuation impulse: Cameco reported 70m pounds of long-term contract additions since the start of 2021 and production about 75% below productive capacity.", "Implication: commercial demand and supply discipline preceded Russia's invasion; the geopolitical event extended the mechanism rather than creating it from nothing. [S14]"),
            ("4", "Feb. 2022", "Russia turns scarcity into a fuel-security question", "Positive security impulse: the invasion raised the strategic cost of dependence on Russian fuel-cycle services.", "Implication: policy, procurement, conversion, and enrichment became as important as mine supply; this was a major validation, not the initial breakout. [S2][S9]"),
            ("5", "May 2024", "Russian-LEU ban converts concern into a legal constraint", "Mixed policy impulse: the U.S. ban and waiver framework made fuel-security policy concrete while the DOE's domestic procurement response began funding the alternative capacity cure.", "Implication: policy supported the original scarcity thesis but also moved the cycle toward a capacity, inventory, and implementation-timing test. [S5][S6]"),
            ("6", "Aug. 2024", "URA reaches the selected resolution trough", "Negative resolution boundary: the original 2021-24 fuel-security cycle is designated resolved at the 2024-08-05 trough after the market began weighing waivers, inventories, implementation timing, and supported supply response.", "Implication: later URA strength must be tested as a separate nuclear-power, deregulation, and electricity-demand narrative rather than assumed to extend the first cycle. [S5][S6][S7]"),
        ],
        "mechanism_audit": {
            "title": "Mechanism Audit: Uranium Fuel Security",
            "intro": "This resource cycle must separate physical pounds, utility contracting, fuel-cycle security, and government-funded capacity response. A policy shock can validate a strategic constraint while simultaneously financing the future supply that reduces the scarcity premium.",
            "rows": [
                ("Enabler", "FY2021 funding included $75m for a domestic Uranium Reserve, while producers remained disciplined after years of weak economics. [S10][S14]", "Primary supply was less responsive and a policy backstop existed before the market repricing.", "Low prices or reserve funding alone do not create durable demand without a physical buyer, contracts, or utility procurement."),
                ("Observed physical demand", "SPUT formed with approximately US$600m of initial assets and then launched a US$300m ATM program to acquire physical uranium. [S11][S12]", "Investor demand could be transmitted directly into physical uranium purchases and tighten an already constrained market.", "Trust demand is a capital-market channel and can reverse if flows or the premium to NAV weaken. [S11][S12]"),
                ("Economic validation", "Cameco reported spot prices up about 46%, term prices up almost 28%, and over 20m pounds of long-term contracts in October 2021; it later reported 70m pounds of contract additions since the start of 2021. [S13][S14]", "Pricing and multi-year contracting showed that utilities and producers were responding to the physical-market repricing.", "Contract growth does not eliminate inventory buffers, waivers, or the time required for fuel-cycle projects to reach physical delivery. [S1][S5]"),
                ("Security and policy response", "Russia's invasion raised fuel-security concern; the U.S. Russian-LEU ban and waiver framework then made the policy constraint concrete. [S2][S5]", "The investable bottleneck extended beyond mined uranium to conversion and enrichment services.", "Policy implementation can be delayed or softened by waivers, inventories, and alternate supply arrangements. [S5][S9]"),
                ("Capital and supply response", "DOE launched a $2.7bn domestic LEU procurement effort and continued HALEU availability work. [S6][S7]", "Government support recognized the bottleneck and reduced financing risk for alternative fuel-cycle capacity.", "Support is also the potential scarcity cure; it does not prove near-term commercial demand will absorb future capacity. [S6][S7]"),
                ("Return test and counter-condition", "The selected resolution window coincided with attention shifting toward waiver mechanics, inventories, implementation timing, and domestic capacity response. [S5][S6][S7]", "The original premium becomes vulnerable when scarcity is no longer transmitted cleanly into contracting, price, or uranium-equity earnings.", "The end is not nuclear-power disappearance. It is evidence that inventories, waivers, and supported capacity reduce the original fuel-security scarcity premium before a new demand narrative independently validates itself."),
            ],
        },
        "decision_framework": {
            "title": "Transferable Resolution Test",
            "intro": "This completed resource cycle shows that the policy response to a strategic bottleneck can be both a validation and a future invalidation mechanism.",
            "rows": [
                ("Resolution question", "Does physical scarcity continue to translate into contracting, pricing, and earnings after inventory, waiver, and capacity responses are considered?"),
                ("What validated the run-up", "Physical-fund purchases, term contracting, producer supply discipline, and the security premium reinforced the scarcity mechanism."),
                ("What weakened", "Waiver mechanics, inventories, implementation lag, and government-supported conversion and enrichment capacity increasingly reduced the immediate scarcity premium."),
                ("Reusable monitor", "For any strategic resource, separate the policy catalyst from implementation, commercial offtake, inventory, capacity delivery, and the timing of the future supply cure."),
            ],
        },
        "events": [
            ("2021-08-17", "1", "SPUT ATM: persistent physical-buyer channel opens", "S11"),
            ("2021-10-29", "2", "Cameco: price, contracting, and supply-discipline validation", "S13"),
            ("2022-02-24", "3", "Russia invades Ukraine: fuel-security premium broadens", "S2"),
            ("2024-05-13", "4", "Russian LEU import ban signed", "S5"),
            ("2024-05-20", "5", "URA cycle peak", "PRICE"),
            ("2024-08-05", "6", "Selected resolution trough", "PRICE"),
        ],
        "top_events": [
            ("Fuel security repriced", "2022", "The Russia shock made security of fuel-cycle supply more important than short-run commodity price optimization."),
            ("Demand case broadens", "2023", "Nuclear-growth forecasts and renewed policy support moved the thesis beyond an immediate geopolitical shock."),
            ("Policy becomes demand", "May-Aug. 2024", "The Russian LEU ban and domestic procurement converted concern into a defined U.S. supply-chain program."),
            ("Supply response matters", "Late 2024", "Policy-supported enrichment and conversion capacity are the eventual cure for the scarcity premium."),
        ],
        "sequence": [
            ("2020-2021 H1", "Precondition", "Congress funded a $75m domestic Uranium Reserve in FY2021, while producers maintained supply discipline after years of weak economics.", "It created an early policy backstop and left primary supply less responsive before the price move.", "[S10][S14]"),
            ("2021-07-19", "Precondition / capital channel", "Sprott completed the creation of the Physical Uranium Trust, initially adding about US$600m of assets under management.", "It created an investable vehicle able to convert equity demand into physical-uranium purchases.", "[S12]"),
            ("2021-08-17", "Price-confirmed breakout", "SPUT launched a US$300m at-the-market equity program to issue units and acquire physical uranium; URA closed at $14.88.", "This is the report's single breakout boundary because it opened a recurring capital-to-physical-demand feedback channel.", "Saved price data; [S11]"),
            ("2021-10-29", "Validation", "Cameco reported spot uranium up about 46% and term prices up almost 28% since end-June; it had placed over 20m pounds under long-term contracts year to date.", "The data connected the physical-buyer impulse to producer pricing, utility contracting, and constrained supply rather than a purely retail narrative.", "[S13]"),
            ("2022-02 onward", "Validation / security catalyst", "Russia's invasion raises the strategic cost of dependence on Russian fuel-cycle services.", "It broadened the original uranium-scarcity thesis into security of supply and enrichment resilience; it was a major validation, not the cycle's initial breakout.", "[S2]"),
            ("2022-02-09", "Validation", "Cameco reported adding 70m pounds of long-term contracts since the start of 2021 and said 2021 production was about 75% below productive capacity.", "This showed that contract-backed demand and supply discipline preceded the Russia shock and could extend the cycle beyond a headline event.", "[S14]"),
            ("2023", "Validation", "WNA's reference scenario projects 28% uranium-demand growth from 2023 to 2030; nuclear output outlook improves.", "Adds a reactor-demand leg to the security and scarcity thesis.", "[S3][S4]"),
            ("2022-2024", "Pullbacks", "URA experienced volatile corrections while the hard checks remained contracting, producer supply discipline, inventories, and fuel-cycle availability.", "A drawdown was buyable only while those physical and commercial indicators stayed intact; price alone was not enough.", "Saved price data; [S1][S13][S14]"),
            ("2024-05 to 08", "Policy validation", "U.S. law bans Russian LEU imports from 2024-08-11 with constrained waiver mechanics.", "It converted security concern into a dated legal constraint, but the same policy response also accelerated the future supply cure.", "[S5]"),
            ("2024-06 onward", "Supply response", "DOE launches a $2.7bn domestic LEU procurement effort and expands HALEU activity.", "It validates the bottleneck while increasing the risk that public support, waivers, and inventories reduce scarcity before demand absorbs new capacity.", "[S6][S7]"),
            ("2024-05-20", "Peak / maturity", "URA reaches the selected-cycle peak at $30.83, a 107.2% return from the 2021-08-17 breakout.", "The cycle had moved from a scarcity and contracting repricing to a test of capacity delivery, inventories, and durable reactor demand.", "Saved price data; [S8][S9]"),
            ("2024-08-05", "Resolution boundary", "URA reaches the selected 2024 trough at $22.25. The 2021-24 uranium fuel-security cycle is treated as ended here.", "Subsequent performance must be assessed against a separate nuclear-power, deregulation, and electricity-demand narrative, while recognizing that fuel-security capacity policy can contribute to it.", "Saved price data; [S5][S6]"),
        ],
        "phases": [
            ("Preconditions", "2020-mid 2021", "The cycle's conditions existed before Russia's invasion. The FY2021 spending bill allocated $75m for a Uranium Reserve, while producers remained disciplined after years of weak economics and limited primary-supply flexibility.", "This made the market sensitive to a new source of physical demand. The key condition was not merely low prices; it was the combination of constrained supply, policy support, and a vehicle capable of acquiring physical pounds. [S1][S10][S14]"),
            ("Breakout", "Aug.-Sep. 2021", "On 2021-08-17 SPUT launched a US$300m ATM program. Its units could be issued to fund physical-uranium purchases, creating a direct channel from capital-market demand to the spot market. URA closed at $14.88 on the event date and rose sharply in the subsequent sessions.", "This is a more defensible cycle breakout than the 2022 invasion because it identifies the mechanism that began the market repricing. It is also reflexive: higher trust demand could create higher uranium prices, which supported further investor demand for units. [S11][S12]"),
            ("Validation", "Late 2021-2023", "Cameco's October 2021 release reported spot uranium up about 46% and term prices up almost 28% since end-June, with more than 20m pounds placed under contract. Its February 2022 results reported 70m pounds of added term contracts since the beginning of 2021 and 2021 production about 75% below productive capacity. Russia's invasion subsequently expanded the thesis from scarcity to fuel security, while WNA and IEA evidence added reactor-demand validation.", "This is the densest validation phase: physical demand, term contracting, producer supply discipline, security of supply, and reactor-demand evidence independently pointed in the same direction. It should not be summarized as a single policy headline. [S2][S3][S4][S13][S14]"),
            ("Policy conversion", "2024", "The U.S. Prohibiting Russian Uranium Imports Act was signed in May 2024 and took effect on 2024-08-11, with waivers available under defined conditions. DOE subsequently issued a $2.7bn domestic LEU RFP to help build alternative enrichment capacity.", "This was implementation, not merely rhetoric. It increased future demand visibility for non-Russian fuel-cycle capacity while also planting the seeds of the eventual supply response. [S5][S6]"),
            ("Maturity and resolution", "May-Aug. 2024", "URA reached the selected-cycle peak on 2024-05-20 and the 2021-24 fuel-security cycle is designated resolved at its 2024-08-05 trough. The policy response was increasingly focused on conversion, enrichment, and HALEU, precisely the downstream bottlenecks that had supported the security premium.", "The counter-condition was not that nuclear power disappeared. It was that public capacity support, inventories, and waiver mechanisms increasingly reduced the scarcity premium before new demand could establish a fresh, independent cycle. The later deregulation and power-demand narrative should be tested separately. [S5][S6][S7][S8]"),
            ("Proxy and adjacent narrative", "Post-Aug. 2024", "URA is a broad uranium-equity proxy. It does not isolate Russia-related exposure and can respond to company-specific execution, uranium prices, country risk, financing conditions, and broader nuclear-power narratives.", "Treat later URA strength as new-cycle evidence only if it has distinct catalysts and validation, such as policy changes, electricity demand, reactor economics, or new commercial contracts. The linkage should be described, not assumed to make both narratives one cycle."),
        ],
        "drivers": [
            ("Physical-buyer channel", "Critical", "SPUT's ATM could turn investor capital into physical-uranium purchases.", "The channel reinforced scarcity while capital flowed into the trust; it could reverse when flows or the premium to NAV weakened.", "SPUT launch and US$300m ATM program. [S11][S12]", "Yes"),
            ("Producer supply discipline", "Critical", "Cameco kept production below productive capacity while contracting strengthened.", "Production normalization and new supply were the key counter-condition, not merely a lower spot price.", "Cameco reported production about 75% below productive capacity in 2021 and 70m pounds of added term contracts. [S13][S14]", "Partly"),
            ("Fuel-cycle concentration", "Critical", "Dependence on a concentrated set of enrichment and conversion providers created a supply-security premium.", "The constraint is downstream as well as at the mine.", "IEA identifies conversion and enrichment as immediate constraints. [S9]", "No"),
            ("Security policy", "Critical", "Import restrictions and domestic procurement converted geopolitical concern into investable demand.", "Waivers and long implementation timelines can soften the near-term impulse.", "Russian LEU ban and DOE procurement actions. [S5][S6]", "No"),
            ("Long-term contracting", "High", "Utilities buy reliability over multi-year periods, transmitting policy into durable demand.", "Contracting weakness despite high prices would undermine the thesis.", "WNA documents 3-15 year term-contract structure. [S1]", "No"),
            ("Public capacity support", "High", "Government support can overcome the financing hurdle for enrichment capacity.", "It becomes an oversupply risk when supported capacity outpaces commercial demand.", "DOE funding and HALEU program design. [S6][S7]", "Yes"),
        ],
        "pullbacks": [
            ("Nov. 2021-Jul. 2022", "-37.9%", "Risk reset", "Macro risk, recession concerns, and volatile uranium-equity financing conditions drove the decline after the 2021 physical-market repricing.", "The core checks did not fail: Cameco's 2021 long-term contract additions and supply discipline remained in place, and the Russia shock subsequently broadened the fuel-security case.", "Cameco's 2022 results described new long-term contracts and a continuing contracting pipeline, while production expansion remained conditional on further market improvement and contract homes. [S14][S15]", "+95.7% from the 2022-07-06 trough to the 2024-05-20 peak"),
            ("Sep. 2022-Mar. 2023", "-21.6%", "Risk reset", "The 2022 trough recovery stalled as uranium equities again priced macro risk and the time required for security policy to become utility procurement and physical delivery.", "Cameco's February 2023 results described continued contracting activity and a pipeline of long-term opportunities, while retaining a disciplined production-expansion condition rather than adding uncontracted supply.", "The 2023 demand outlook and subsequent term-contracting evidence restored the scarcity and security case without a broad producer supply response. [S3][S15]", "+88.7% from the 2023-03-24 trough to the 2024-05-20 peak"),
            ("May-Aug. 2024", "-27.9%", "End signal", "After the selected 2024-05-20 peak, the market weighed the implementation timing of the Russian-LEU ban, waiver mechanics, inventories, and the growing domestic capacity response.", "The original fuel-security narrative remained strategically relevant, but the scarce-input premium no longer had the same clean transmission to URA: policy was now also funding the supply cure.", "The August 2024 trough is the report's selected resolution boundary; later strength must be attributed to a separate nuclear-power, deregulation, and electricity-demand narrative unless independently evidenced. [S5][S6][S7]", "Resolution of the selected 2021-24 cycle at the 2024-08-05 trough"),
        ],
        "lessons": [("Find The Bottleneck", "The investable constraint may sit in conversion or enrichment rather than the headline commodity."), ("Policy Needs Timing", "A law, waiver process, procurement program, and physical delivery have different market consequences."), ("Inventory Delays Pain", "Stockpiles can postpone a shortage and make a strategic thesis appear wrong before it becomes binding."), ("Support Creates Supply", "Government funding validates a strategic problem while increasing the later risk of capacity overshoot.")],
        "sources": [
            ("S1", "World Nuclear Association: Uranium markets", "https://world-nuclear.org/information-library/nuclear-fuel-cycle/uranium-resources/uranium-markets", "Supply coverage, inventories, and contracting structure."),
            ("S2", "IEA: Nuclear power and secure energy transitions", "https://www.iea.org/reports/nuclear-power-and-secure-energy-transitions", "Security-driven nuclear policy context."),
            ("S3", "World Nuclear Association: Nuclear Fuel Report 2023", "https://world-nuclear.org/news-and-media/press-statements/nuclear-fuel-report-2023-decarbonization-energy-s", "Demand growth outlook."),
            ("S4", "IEA: Electricity 2024", "https://www.iea.org/reports/electricity-2024/executive-summary", "Nuclear generation outlook and policy momentum."),
            ("S5", "DOE: Russian uranium ban guidance", "https://www.energy.gov/ne/russian-uranium-ban-waiver-guidance", "Ban date and waiver mechanics."),
            ("S6", "DOE: $2.7bn domestic nuclear fuel RFP", "https://www.energy.gov/articles/doe-announces-27-billion-president-bidens-investing-america-agenda-boost-domestic-nuclear", "Domestic LEU procurement and capacity support."),
            ("S7", "DOE: HALEU availability program", "https://www.energy.gov/ne/haleu-availability-program", "Program purpose and capacity-development mechanism."),
            ("S8", "Kazatomprom 2024 integrated annual report", "https://www.kazatomprom.kz/storage/b6/kap_iar_2024_eng_publication.pdf", "Major-producer context."),
            ("S9", "IEA: Global Critical Minerals Outlook 2026", "https://www.iea.org/reports/global-critical-minerals-outlook-2026/executive-summary", "Fuel-cycle bottleneck and concentration analysis."),
            ("S10", "DOE: 2021 uranium reserve funding", "https://www.energy.gov/ne/articles/5-nuclear-energy-storylines-watch-2021", "FY2021 appropriation and domestic uranium-reserve rationale."),
            ("S11", "SPUT ATM program", "https://www.globenewswire.com/news-release/2021/08/17/2282105/0/en/Sprott-Physical-Uranium-Trust-Launches-At-The-Market-Equity-Program.html", "US$300m ATM program that created a capital-to-physical-purchase channel."),
            ("S12", "SPUT formation", "https://www.globenewswire.com/news-release/2021/07/19/2264707/35318/en/Sprott-Announces-Completion-of-the-Arrangement-of-Uranium-Participation-Corporation-to-Form-the-Sprott-Physical-Uranium-Trust.html", "July 2021 creation of the physical-uranium trust and approximately US$600m initial AUM."),
            ("S13", "Cameco Q3 2021 results", "https://www.cameco.com/invest/financial-information/quarterly-reports/2021/q3", "Spot and term-price increases, term contracting, and producer supply discipline."),
            ("S14", "Cameco Q4 2021 results", "https://www.cameco.com/invest/financial-information/quarterly-reports/2021/q4", "Term-contract additions and disciplined production plan."),
            ("S15", "Cameco Q4 2022 results", "https://www.cameco.com/invest/financial-information/quarterly-reports/2022/q4", "Post-drawdown contracting pipeline and disciplined production expansion criteria."),
        ],
    },
    {
        "slug": "china_rare_earths",
        "title": "China Rare Earths",
        "subtitle": "Supply concentration, export controls, and alternative-capacity financing | 2024-present",
        "asset": "China rare-earths equal-weight basket",
        "anchor": ("index", "china_rare_earths_equal_weighted", "2023-12-03", "2026-07-24"),
        "benchmark": ("^GSPC", "2023-12-03", "2026-07-24"),
        "breakout": "2025-04-04",
        "trough": "2024-08-07",
        "peak": "2025-10-14",
        "end": "2026-07-23",
        "overview": "Rare-earth exposure became a strategic-supply-chain theme because China dominates the value chain, especially separation and several heavy rare earths. The anchor is an equal-weight alternative-supply basket, not a pure China proxy; it captures the market's repricing of potential non-Chinese capacity.",
        "snapshot": [("Cycle status", "Active: policy-validated, execution-dependent"), ("Core catalyst", "April 2025 MOFCOM licensing controls"), ("Key validations", "Defense financing and October control escalation"), ("Current test", "Qualified output, offtake, and policy durability")],
        "thesis": "Export controls and public support can create an investable scarcity premium, but the eventual return depends on the slow conversion of projects into qualified, financeable production. The selected basket is therefore highly exposed to execution and financing reflexivity.",
        "spine": [
            ("1", "Dec. 2024", "Processing concentration identifies the binding bottleneck", "Structural precondition: China controlled most rare-earth separation and near-all heavy-rare-earth separation, while its 2024 mine output was 270,000 tonnes against 380,000 tonnes globally.", "Implication: the key strategic exposure is processing, magnets, qualification, and customer acceptance, not simply mine production. [S1][S2]"),
            ("2", "Apr. 2025", "MOFCOM controls create a price-confirmed procurement shock", "Positive breakout impulse: controls on specified medium and heavy rare-earth items moved concentration from an abstract geopolitical issue to a near-term licensing and availability risk.", "Implication: the event can change procurement behavior and reprice alternative capacity, but its durability depends on licensing, inventories, and downstream implementation. [S3][S4]"),
            ("3", "Jul. 2025", "Defense financing validates strategic capacity", "Positive continuation impulse: DoD support for MP Materials' heavy-rare-earth separation increased the credibility of funded non-Chinese processing capacity.", "Implication: public capital validates the bottleneck and improves financing access, but is not evidence that every basket constituent will achieve qualified output or attractive economics. [S5][S7]"),
            ("4", "Oct. 2025", "MOFCOM escalation broadens the strategic-control perimeter", "Positive policy impulse: the October measures extended controls to rare-earth-related technologies and certain foreign items using Chinese rare-earth content or technology.", "Implication: this is a second policy validation of strategic leverage, not commercial validation of alternative-supply projects. [S11][S12]"),
            ("5", "Oct. 2025", "The basket peak shifts the burden to execution", "Maturity inflection: the selected basket high follows the policy escalation and capitalizes substantial future alternative capacity.", "Implication: the next proof becomes qualification, binding offtake, funded processing, and earnings rather than a further policy headline. [S7][S9][S10]"),
            ("6", "Dec. 2025-current", "The execution reset tests the scarcity premium", "Negative thesis-stress impulse: the basket's 56.0% drawdown exposed heterogeneous business models, financing needs, and project-execution risk.", "Implication: policy intensity alone is insufficient to call the drawdown buyable; durable licensing constraints and commercial conversion are required to revalidate the active theme. [S3][S9][S10][S11][S12]"),
        ],
        "mechanism_audit": {
            "title": "Mechanism Audit: Rare-Earth Alternative Supply",
            "intro": "This strategic-resource case must separate mine supply from the processing and qualification bottlenecks that create commercial leverage. Policy controls can validate strategic urgency while leaving project-level return, timing, and financing unresolved.",
            "rows": [
                ("Enabler / bottleneck", "USGS estimated China produced 270,000 tonnes of rare earths in 2024 against 380,000 tonnes globally. DOE described China as controlling almost 90% of rare-earth separation and near-100% of heavy-rare-earth separation. [S1][S2]", "The strategic bottleneck is integrated separation and magnet capacity, especially in heavy rare earths.", "Mine-production concentration does not by itself measure inventory, licensing, qualified alternative capacity, or the economics of a listed basket constituent. [S1][S2]"),
                ("Observed strategic demand", "MOFCOM's April 2025 controls imposed licensing requirements on specified medium and heavy rare-earth items; October measures extended the scope toward related technology and certain foreign items. [S3][S11][S12]", "Procurement urgency and the value of non-Chinese processing optionality increased as controls affected availability and supply-chain planning.", "A policy announcement is not a measured end-market volume, binding customer order, or proof that licensing will remain equally restrictive. [S3][S4][S12]"),
                ("Commercial validation", "DoD's MP Materials support referenced heavy-rare-earth separation and a long-term GM relationship, while mine-to-magnet policy work focused on commercial domestic supply chains. [S5][S6]", "There is evidence of strategic customer and government interest in qualified non-Chinese capacity.", "Public support and a strategic relationship do not establish volumes, pricing, margin, or commercial success for the selected basket as a whole. [S5][S6]"),
                ("Capital and supply response", "DoD's strategic-capital action provided a $150m loan to MP Materials for heavy-rare-earth separation, while policy programs support processing and magnet capacity. [S7][S8]", "Capital availability can shorten the path from strategic scarcity to alternative capacity.", "Financing can be destructive when it supports dilution, uneconomic projects, or future supply that arrives before profitable offtake. [S7][S9][S10]"),
                ("Return test", "The selected basket includes heterogeneous assets, including a Canadian-dollar listing and a deep-sea polymetallic developer; the post-peak 56.0% drawdown highlights differing exposure and financing risk. [S9][S10]", "The market is distinguishing strategic optionality from project-level execution and economics.", "The basket's price is not evidence that any constituent has achieved qualified output, binding volumes, or an adequate return on processing capital. [S9][S10]"),
                ("Counter-condition", "Durable export-license normalization, substitution or thrifting, failed qualification/offtake conversion, or subsidized capacity outpacing profitable demand would weaken the scarcity premium. [S3][S8][S9][S10][S11][S12]", "The active thesis is conditional on policy durability and commercial conversion.", "One policy headline or a price rebound cannot establish that the execution test has been passed."),
            ],
        },
        "decision_framework": {
            "title": "Current Decision Framework",
            "intro": "The uranium precedent is useful here because it directs attention to the link between a strategic-policy catalyst and the commercial mechanisms that either sustain or dissolve the scarcity premium.",
            "rows": [
                ("Continuation question", "Will China maintain meaningful constraints while ex-China projects convert policy support into qualified output, commercial offtakes, and forward earnings?"),
                ("Validated evidence", "Processing concentration, April and October control actions, and strategic-capital support are validated; basket-wide project economics are not."),
                ("Next validation", "Binding offtake volumes, qualification milestones, funded separation/magnet capacity, durable licensing constraint, and company earnings that demonstrate conversion."),
                ("Counter-condition", "Policy easing or broad license normalization, inventory release, substitution/thrifting, failed qualification, or subsidized supply that outpaces profitable demand."),
                ("Precedent link", "As with uranium, policy support can validate the strategic bottleneck while also building the supply response that later reduces the scarcity premium; rare earths differ in processing complexity and qualification requirements."),
            ],
        },
        "events": [
            ("2024-12-03", "1", "Processing concentration: precondition", "S2"),
            ("2025-04-04", "2", "MOFCOM controls: price-confirmed breakout", "S3"),
            ("2025-07-10", "3", "DoD financing: alternative capacity validation", "S7"),
            ("2025-10-09", "4", "MOFCOM escalation: controls extend to related technology and foreign items", "S11"),
            ("2025-10-14", "5", "Basket cycle peak", "PRICE"),
            ("2025-12-31", "6", "Execution and financing reset", "PRICE"),
        ],
        "top_events": [
            ("Processing concentration", "2024", "The structural bottleneck is separation and magnet capacity, not simply rare-earth ore."),
            ("Export controls", "Apr. 2025", "China's controls converted a geopolitical concentration problem into an immediate procurement and licensing issue."),
            ("Capital follows scarcity", "2025", "Policy support and higher equity valuations made alternative capacity more financeable."),
            ("Execution reset", "Late 2025", "The large basket drawdown refocused the thesis on qualification, offtake, and project economics."),
        ],
        "sequence": [
            ("2024", "Precondition", "China leads mine production and, more importantly, controls most separation capacity and almost all heavy-rare-earth separation.", "Identifies an integrated processing bottleneck before the equity move.", "[S1][S2]"),
            ("2024-08-07", "Trough", "The equal-weight alternative-supply basket establishes its identified cycle trough.", "Defines the start for trough-to-peak measurement; it does not erase prior policy work.", "Saved price data"),
            ("2024", "Validation", "DoD and DOE activity continues to fund domestic separation, magnet, and supply-chain work.", "Shows that alternative capacity has strategic sponsorship before the export-control catalyst.", "[S5][S6][S8]"),
            ("2025-04-04", "Breakout", "MOFCOM announces controls on specified medium and heavy rare-earth items.", "Moves the narrative from long-term concentration to near-term licensing risk.", "[S3]"),
            ("2025 Q2", "Validation", "Policy attention and procurement efforts reinforce the value of non-Chinese processing and magnet optionality.", "Validates strategic demand, although not yet the cash flow of each basket constituent.", "[S4][S6]"),
            ("2025-07", "Reflexive financing", "DoD support for MP's heavy-rare-earth separation increases the credibility of funded alternative capacity.", "Higher valuations and public support improve financing access, which can accelerate projects.", "[S7]"),
            ("2025-10-09", "Policy escalation", "MOFCOM announced a further set of export controls covering rare-earth-related items and technologies, including controls on certain foreign items containing Chinese rare-earth content or produced using Chinese technology.", "The escalation extended the April licensing issue beyond specific materials toward processing technology and extra-territorial supply-chain exposure, increasing the strategic value of qualified non-Chinese capacity but also the risk of a later policy de-escalation.", "[S11][S12]"),
            ("2025-10-14", "Peak", "The basket reaches its selected-cycle high.", "The market has priced substantial future execution; the burden shifts to delivery, customer qualification, and economics.", "Saved price data"),
            ("2025-12-31", "Pullback", "The basket's cycle maximum drawdown reaches 56.0% by this date.", "A major reset highlights that early-stage financing and heterogeneous asset exposure can dominate the strategic theme in the short run.", "Saved price data; [S9][S10]"),
            ("2026", "Current status", "Export-control and resilience concerns persist, but basket components face differing operational paths and currencies.", "The next evidence must be binding offtake, qualified output, and funded processing rather than further narrative momentum.", "[S3][S9][S10]"),
        ],
        "phases": [
            ("Preconditions", "2024", "USGS estimated China produced 270,000 tonnes of rare earths in 2024 against a 380,000-tonne global total. The deeper issue was processing: a DOE assessment described China as controlling almost 90% of rare-earth separation and near-100% of heavy-rare-earth separation.", "The scarcity was not simply ore in the ground. It was the integrated mine-to-separation-to-magnet chain, including qualification and customer acceptance. [S1][S2]"),
            ("Breakout", "Apr. 2025", "China's Ministry of Commerce announced export controls on specified medium and heavy rare-earth items on 2025-04-04. The action converted an abstract geopolitical concentration risk into a concrete licensing and availability risk.", "Export controls matter because they can change procurement behavior immediately, but their economic significance depends on scope, licensing, and downstream inventory. [S3][S4]"),
            ("Validation", "2025", "The policy response expanded from rhetoric to financing and capacity work. DoD had already funded MP Materials heavy-rare-earth separation and referenced a long-term GM agreement; later DoD actions supported mine-to-magnet capacity and a $150m MP loan for heavy-rare-earth separation.", "These actions validate the strategic importance of non-Chinese capacity. They do not validate every listed project, because project economics still depend on metallurgy, permitting, qualification, and customer volumes. [S5][S6][S7]"),
            ("Reflexive financing", "2025", "The basket rose from its 2024-08-07 trough to a 2025-10-14 high as policy and supply-security attention increased. Higher share prices made it easier for early-stage businesses to finance processing, mining, and magnet projects, reinforcing the alternative-supply narrative. MOFCOM's 2025-10-09 escalation added a second policy impulse just before the selected peak.", "This is a constructive reflexive loop only if capital produces qualified capacity. The October escalation increased the strategic premium, but it did not validate project economics; if capital is raised into weak projects or policy later normalizes, it becomes dilution and future oversupply rather than validation. [S8][S9][S11][S12]"),
            ("Policy escalation", "Oct. 2025", "MOFCOM's October 9 measures extended controls beyond the April specified-item list toward rare-earth-related technologies and certain foreign items. The event occurred five calendar days before the selected basket peak.", "The escalation is a separate validation of strategic leverage, not a replacement for commercial validation. It should be read alongside the subsequent drawdown and any later licensing implementation or relaxation. [S11][S12]"),
            ("Pullback and execution test", "Late 2025-present", "The basket subsequently experienced a 56.0% maximum drawdown by 2025-12-31. The correction followed both the April controls and October escalation, demonstrating that policy intensity alone does not establish the value of heterogeneous early-stage companies.", "The correct test is whether binding offtake, qualification milestones, funded processing capacity, and the persistence of the licensing regime progress. Price alone cannot distinguish a healthy reset from a cycle end. [S11][S12]"),
            ("Current status", "Active", "The current phase is policy-validated but execution-dependent. The selected basket also contains heterogeneous businesses: `NEO.TO` is a Canadian-dollar listing and `TMC` is a deep-sea polymetallic developer, so it is not a clean rare-earth production index.", "Invalidate the theme if export licensing normalizes durably, substitution/thrifting erodes demand, projects fail to convert into qualified output, or subsidized capacity grows faster than profitable offtake. The October 2025 escalation must be tracked alongside any subsequent implementation or relaxation. [S3][S10][S11][S12]"),
        ],
        "drivers": [
            ("Processing concentration", "Critical", "Separation and magnet capacity, especially for heavy rare earths, are the binding strategic nodes.", "Mine supply alone does not remove dependence.", "DOE assessment: near-90% separation concentration. [S2]", "No"),
            ("Export controls", "Critical", "Controls create immediate procurement urgency and can reprice inventory and alternative capacity.", "Licensing, policy implementation, and later escalation or relaxation determine whether a premium persists.", "MOFCOM's April Announcement No. 18 and October 9 escalation. [S3][S11][S12]", "No"),
            ("Government financing", "High", "Public support reduces the cost and risk of developing domestic processing and magnets.", "It can sustain uneconomic projects or create future capacity overshoot.", "DoD awards and loan support. [S5][S7]", "Yes"),
            ("Offtake and qualification", "High", "Binding customers de-risk revenue and justify capital-intensive processing.", "Announcements without volumes, qualification, and economics are weak validation.", "GM-MP relationship and mine-to-magnet policy focus. [S5][S6]", "No"),
        ],
        "pullbacks": [
            ("Apr.-May 2025", "-20.5%", "Risk reset", "Licensing uncertainty and the heterogeneous financing and execution risk of the basket interrupted the initial April-control repricing.", "The April controls remained a live constraint, while U.S. policy support for non-Chinese capacity continued; the test was not whether the basket fell but whether capacity, offtake, and policy evidence continued to accumulate.", "The July DoD-MP agreement and later October policy escalation supplied further strategic validation, although neither proved individual project economics. [S7][S11][S12]", "+370.4% from the 2025-05-14 trough to the 2025-10-14 peak"),
            ("Jul. 2025", "-16.0%", "Risk reset", "The basket retraced from its 2025-07-17 local high as early-stage project, financing, and execution risk again competed with the strategic-scarcity narrative.", "The policy and capital-response evidence continued: DoD's MP financing action supported heavy-rare-earth separation, while the underlying processing concentration remained unchanged.", "The October export-control escalation provided a second policy validation, but it should be interpreted as strategic leverage rather than proof of basket-company economics. [S2][S7][S11][S12]", "+147.3% from the 2025-07-30 trough to the 2025-10-14 peak"),
            ("Oct.-Dec. 2025", "-56.0%", "Thesis stress", "The post-peak reset exposed the basket's heterogeneous business models, financing needs, and execution risk after the market had already capitalized a large amount of future alternative capacity.", "The export-control and resilience mechanisms did not automatically disappear, but policy intensity alone was no longer enough to classify the drawdown as buyable.", "No broad commercial revalidation is yet sufficient: binding offtake, qualified output, funded processing, and durable licensing constraints are required. [S3][S9][S10][S11][S12]", "Current execution test; do not label as a risk reset on price recovery alone"),
        ],
        "lessons": [("Process, Not Ore", "The durable profit pool may sit in separation, metallization, magnets, and qualification rather than in the mine."), ("Controls Need Follow-Through", "Export controls create a catalyst, but licenses, inventories, and customer procurement determine persistence."), ("Funding Is Double-Edged", "Rising valuations and grants can build strategic capacity or finance dilution and uneconomic supply."), ("Basket Purity Matters", "A thematic basket can be volatile and heterogeneous, so each component's actual economic exposure must be audited.")],
        "sources": [
            ("S1", "USGS: Mineral Commodity Summaries 2025", "https://www.usgs.gov/publications/mineral-commodity-summaries-2025", "Mine-production and supply data."),
            ("S2", "DOE: Rare Earth Permanent Magnets supply-chain assessment", "https://www.energy.gov/sites/default/files/2024-12/Neodymium%2520Magnets%2520Supply%2520Chain%2520Report%2520-%2520Final%5B1%5D.pdf", "Processing and separation concentration."),
            ("S3", "MOFCOM Announcement No. 18 of 2025", "https://english.mofcom.gov.cn/Policies/AnnouncementsOrders/art/2025/art_0dd87cbee7b045bf93fabe6ab2faceee.html", "Export-control scope and date."),
            ("S4", "MOFCOM spokesperson remarks", "https://english.mofcom.gov.cn/News/SpokesmansRemarks/art/2025/art_c202dcc0433d476db52b1e7f7fe53926.html", "Licensing and policy interpretation."),
            ("S5", "DoD: MP Materials heavy rare-earth separation award", "https://www.defense.gov/News/Releases/Release/Article/2941793/dod-awards-35-million-to-mp-materials-to-build-us-heavy-rare-earth-separation-c/", "Processing capacity and GM offtake context."),
            ("S6", "DoD: mine-to-magnet supply chain", "https://www.defense.gov/News/News-Stories/Article/Article/3700059/dod-looks-to-establish-mine-to-magnet-supply-chain-for-rare-earth-materials/", "Capacity and defense-demand rationale."),
            ("S7", "DoD: MP Materials strategic-capital loan", "https://www.defense.gov/News/Releases/Release/Article/4270722/office-of-strategic-capital-announces-first-loan-through-dod-agreement-with-mp/", "2025 funding validation."),
            ("S8", "DOE: Critical Materials Accelerator selections", "https://www.energy.gov/cmei/ammto/funding-selections-2024-critical-materials-accelerator", "Technology and substitution work."),
            ("S9", "USA Rare Earth 2025 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1970622/000197062226000021/usar-20251231.htm", "Early-stage integrated-project and execution context."),
            ("S10", "TMC 2024 Form 10-K", "https://www.sec.gov/Archives/edgar/data/1798562/000141057825000516/tmc-20241231x10k.htm", "Heterogeneous basket-component and permitting risk."),
            ("S11", "MOFCOM: October 9, 2025 export-control policy page", "https://www.mofcom.gov.cn/cms_files/filemanager/policySummary/viewcore_b2ad258652cf4c31858550c3a597b04f.html", "Official Chinese-language policy page for the October 2025 control escalation."),
            ("S12", "MOFCOM spokesperson remarks on October 2025 measures", "https://english.mofcom.gov.cn/News/SpokesmansRemarks/art/2025/art_c202dcc0433d476db52b1e7f7fe53926.html", "Official English-language explanation of the October 9 rare-earth control measures and licensing position."),
        ],
    },
]


def load_series(kind: str, name: str, start: str, end: str) -> pd.Series:
    if kind == "price":
        return load_saved_prices(name, start, end)[0].dropna()
    return load_saved_return_index(name, start, end)[0].dropna()


def chart_window(anchor: pd.Series, benchmark: pd.Series, case: dict) -> tuple[pd.Timestamp, pd.Timestamp, bool]:
    available_start = max(anchor.index.min(), benchmark.index.min())
    available_end = min(anchor.index.max(), benchmark.index.max())
    first_spine_event = min(pd.Timestamp(date_text) for date_text, _, _, _ in case["events"])
    requested_start = first_spine_event - pd.DateOffset(years=1)
    resolution = case.get("resolution")
    requested_end = pd.Timestamp(resolution) + pd.DateOffset(years=1) if resolution else pd.Timestamp(case["end"])
    start = max(available_start, requested_start)
    end = min(available_end, requested_end)
    return start, end, bool(resolution)


def event_price_response(anchor: pd.Series, date: pd.Timestamp, sessions: int = 10) -> str:
    eligible = anchor.loc[anchor.index >= date]
    if len(eligible) <= sessions:
        return "10-session response unavailable"
    start_price = eligible.iloc[0]
    end_price = eligible.iloc[sessions]
    return f"{sessions}-session price response {(end_price / start_price - 1):+.1%}"


def event_market_response(anchor: pd.Series, benchmark: pd.Series, date_text: str, sessions: int = 10) -> str:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_text):
        return "Not calculated for a date range"
    date = pd.Timestamp(date_text)
    frame = pd.concat([anchor.rename("anchor"), benchmark.rename("benchmark")], axis=1).ffill().dropna()
    eligible = frame.loc[frame.index >= date]
    if len(eligible) <= sessions:
        return "Response unavailable"
    start = eligible.iloc[0]
    end = eligible.iloc[sessions]
    absolute = end["anchor"] / start["anchor"] - 1
    benchmark_return = end["benchmark"] / start["benchmark"] - 1
    relative = (1 + absolute) / (1 + benchmark_return) - 1
    return f"{sessions}d {absolute:+.1%}; relative {relative:+.1%}"


def svg_chart(anchor: pd.Series, benchmark: pd.Series, case: dict) -> tuple[str, str]:
    start, end, has_resolution = chart_window(anchor, benchmark, case)
    anchor = anchor.loc[start:end]
    benchmark = benchmark.loc[start:end]
    frame = pd.concat([anchor.rename("anchor"), benchmark.rename("benchmark")], axis=1).ffill().dropna()
    breakout_frame = frame.loc[frame.index >= pd.Timestamp(case["breakout"])]
    normalized = frame / breakout_frame.iloc[0] * 100
    width, height, left, top, bottom = 900, 360, 62, 24, 54
    plot_w, plot_h = width - left - 20, height - top - bottom
    y_min = min(80, normalized.min().min() * 0.92)
    y_max = normalized.max().max() * 1.08
    days = max((normalized.index[-1] - normalized.index[0]).days, 1)

    def xy(series: pd.Series) -> str:
        points = []
        for date, value in series.items():
            x = left + (date - normalized.index[0]).days / days * plot_w
            y = top + (y_max - value) / (y_max - y_min) * plot_h
            points.append(f"{x:.1f},{y:.1f}")
        return " ".join(points)

    grid = []
    for fraction in range(5):
        value = y_min + (y_max - y_min) * fraction / 4
        y = top + (y_max - value) / (y_max - y_min) * plot_h
        grid.append(f'<line x1="{left}" x2="{left + plot_w}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/><text x="8" y="{y + 4:.1f}" class="axis">{value:.0f}</text>')
    markers = []
    key_items = []
    source_map = {sid: (title, url) for sid, title, url, _ in case["sources"]}
    for date_text, event_id, label, source_id in case["events"]:
        date = pd.Timestamp(date_text)
        if normalized.index[0] <= date <= normalized.index[-1]:
            x = left + (date - normalized.index[0]).days / days * plot_w
            label_y = top + 16 if int(event_id) % 2 else top + 42
            markers.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + plot_h}" class="marker"/><circle cx="{x:.1f}" cy="{label_y - 5}" r="9" class="marker-dot"/><text x="{x:.1f}" y="{label_y - 1}" class="marker-number">{html.escape(event_id)}</text>')
            source_html = "Saved yfinance price data" if source_id == "PRICE" else f"<a href='{html.escape(source_map[source_id][1], quote=True)}'>{html.escape(source_map[source_id][0])}</a>"
            key_items.append(f"<li><strong>{html.escape(event_id)}.</strong> <span>{date:%d %b %Y}</span> {html.escape(label)} <em>{event_price_response(anchor, date)}</em><small>{source_html}</small></li>")
    dates = [normalized.index[0], normalized.index[len(normalized) // 2], normalized.index[-1]]
    xlabels = "".join(f'<text x="{left + (d - normalized.index[0]).days / days * plot_w:.1f}" y="{height - 16}" class="axis">{d:%b %Y}</text>' for d in dates)
    context_text = "One year before the first causal-spine event and up to one year after the selected resolution are shown." if has_resolution else "One year before the first causal-spine event is shown; the current report cutoff is used for an active cycle."
    svg = f'''<svg viewBox="0 0 {width} {height}" role="img" aria-label="Normalized {case['asset']} and S&P 500 price chart with numbered event markers">
      <rect width="{width}" height="{height}" class="chart-bg"/>{''.join(grid)}{''.join(markers)}
      <polyline points="{xy(normalized['benchmark'])}" class="benchmark-line"/>
      <polyline points="{xy(normalized['anchor'])}" class="anchor-line"/>
      <text x="{left}" y="{height - 2}" class="axis">Normalized to 100 at price-confirmed breakout</text>{xlabels}
      <rect x="{width - 220}" y="{height - 42}" width="11" height="3" class="anchor-swatch"/><text x="{width - 204}" y="{height - 35}" class="legend">{html.escape(case['asset'])}</text>
      <rect x="{width - 120}" y="{height - 42}" width="11" height="3" class="benchmark-swatch"/><text x="{width - 104}" y="{height - 35}" class="legend">S&P 500</text>
    </svg>'''
    key = f"<p class='chart-context'>{context_text}</p><ol class='chart-key'>{''.join(key_items)}</ol>"
    return svg, key


def report_html(case: dict) -> str:
    anchor = load_series(*case["anchor"])
    benchmark = load_series("price", *case["benchmark"])
    chart_svg, chart_key = svg_chart(anchor, benchmark, case)
    breakout, peak = pd.Timestamp(case["breakout"]), pd.Timestamp(case["peak"])
    cycle_anchor = anchor.loc[breakout:peak]
    cycle_benchmark = benchmark.loc[breakout:peak]
    metrics = calculate_metrics(cycle_anchor)
    benchmark_return = calculate_metrics(cycle_benchmark)["total_return"]
    relative_return = (1 + metrics["total_return"]) / (1 + benchmark_return) - 1
    save_metrics(f"{case['slug']}_breakout_to_peak", str(breakout.date()), str(peak.date()), "1d", {"anchor": case["asset"], "window_type": "price_confirmed_breakout_to_peak"}, metrics, 0.0)
    cards = [
        ("Price-confirmed breakout", f"{breakout:%d %b %Y}"), ("Cycle peak", f"{peak:%d %b %Y}"),
        ("Breakout-to-peak return", f"{metrics['total_return']:.1%}"), ("Annualized Sharpe", f"{metrics['sharpe_ratio']:.2f}"),
        ("Cycle max drawdown", f"{metrics['maximum_drawdown']:.1%}"), ("Relative vs. SPX", f"{relative_return:.1%}"),
    ]
    source_map = {sid: (title, url) for sid, title, url, _ in case["sources"]}

    def cite(value: str) -> str:
        escaped = html.escape(value)
        return re.sub(
            r"\[(S\d+)\]",
            lambda match: f'<a class="cite" href="#{match.group(1)}" title="{html.escape(source_map[match.group(1)][0])}">[{match.group(1)}]</a>',
            escaped,
        )

    def source_evidence(value: str) -> str:
        escaped = html.escape(value)
        return re.sub(
            r"\[(S\d+)\]",
            lambda match: f'<a class="source-ref" href="#{match.group(1)}">{html.escape(source_map[match.group(1)][0])}</a>',
            escaped,
        )

    def phase_events(name: str) -> list[tuple[str, str, str, str, str]]:
        label = name.lower()
        rules = {
            "precondition": ("precondition",),
            "breakout": ("breakout",),
            "continuation": ("validation", "deployed usage", "supplier earnings"),
            "validation": ("validation",),
            "warning": ("early price warning", "early counter-condition", "maturity", "supply response", "peak"),
            "maturity": ("maturity", "excess", "peak", "resolution", "supply response"),
            "broadening": ("capacity", "reflexive"),
            "reflexive": ("reflexive", "capacity"),
            "policy": ("policy", "supply response"),
            "status": ("status", "current", "resolution"),
            "current": ("current", "status", "peak"),
            "proxy": ("resolution",),
        }
        terms = next((values for key, values in rules.items() if key in label), ())
        return [event for event in case["sequence"] if any(term in event[1].lower() for term in terms)]

    def render_phase(name: str, period: str, text: str, why: str, index: int) -> str:
        evidence_items = "".join(
            f"<li><span class='event-date'>{html.escape(date)}</span> <span class='event-type'>{html.escape(event_type)}</span><br><strong>What changed:</strong> {cite(change)}<br><strong>Why it mattered:</strong> {cite(significance)}<br><strong>Root evidence:</strong> {source_evidence(evidence)}</li>"
            for date, event_type, change, significance, evidence in phase_events(name)
        )
        evidence_html = f"<div class='event-evidence'><h4>Event evidence</h4><ul>{evidence_items}</ul></div>" if evidence_items else ""
        return f'''<article class="phase"><div class="phase-head"><span>{index + 1:02d}</span><div><h3>{html.escape(name)}</h3><p>{html.escape(period)}</p></div></div><p>{cite(text)}</p><p class="why"><strong>Why it mattered.</strong> {cite(why)}</p>{evidence_html}</article>'''

    phase_html = "".join(render_phase(name, period, text, why, i) for i, (name, period, text, why) in enumerate(case["phases"]))

    capex_audit_html = ""
    if audit := case.get("capex_audit"):
        capex_rows = "".join(
            f"<tr><td><strong>{html.escape(company)}</strong></td><td>{cite(scale)}</td><td>{cite(absorption)}</td><td>{cite(return_readthrough)}</td><td>{cite(limitation)}</td></tr>"
            for company, scale, absorption, return_readthrough, limitation in audit["rows"]
        )
        capex_monitor = "".join(
            f"<li><strong>{html.escape(label)}.</strong> {html.escape(detail)}</li>"
            for label, detail in audit["monitor"]
        )
        capex_audit_html = f'''<h2>Capex and ROI Audit</h2><p>{cite(audit["intro"])}</p><table class="capex-audit"><thead><tr><th>Company</th><th>Reported capital scale</th><th>Demand / monetization evidence</th><th>Return read-through</th><th>What remains unproven</th></tr></thead><tbody>{capex_rows}</tbody></table><div class="roi-monitor"><strong>Payback monitoring.</strong><ul>{capex_monitor}</ul></div>'''

    mechanism_audit_html = ""
    if audit := case.get("mechanism_audit"):
        mechanism_rows = "".join(
            f"<tr><td><strong>{html.escape(layer)}</strong></td><td>{cite(evidence)}</td><td>{cite(readthrough)}</td><td>{cite(boundary)}</td></tr>"
            for layer, evidence, readthrough, boundary in audit["rows"]
        )
        mechanism_audit_html = f'''<h2>{html.escape(audit["title"])}</h2><p>{cite(audit["intro"])}</p><table class="mechanism-audit"><thead><tr><th>Evidence layer</th><th>Hard evidence</th><th>What it establishes</th><th>What it does not establish</th></tr></thead><tbody>{mechanism_rows}</tbody></table>'''

    decision_framework_html = ""
    if framework := case.get("decision_framework"):
        framework_rows = "".join(
            f"<tr><td><strong>{html.escape(label)}</strong></td><td>{cite(detail)}</td></tr>"
            for label, detail in framework["rows"]
        )
        decision_framework_html = f'''<h2>{html.escape(framework["title"])}</h2><p>{cite(framework["intro"])}</p><table class="decision-framework"><thead><tr><th>Field</th><th>Research implication</th></tr></thead><tbody>{framework_rows}</tbody></table>'''

    pullbacks = "".join(
        f"<tr><td class='date'>{html.escape(period)}</td><td><strong>{html.escape(drawdown)}</strong></td><td><span class='classification'>{html.escape(classification)}</span></td><td>{cite(price_driver)}</td><td>{cite(intact)}</td><td>{cite(revalidation)}</td><td>{html.escape(outcome)}</td></tr>"
        for period, drawdown, classification, price_driver, intact, revalidation, outcome in case["pullbacks"]
    )

    event_register = "".join(
        f"<tr><td class='date'>{html.escape(date)}</td><td><span class='event-type'>{html.escape(event_type)}</span></td><td>{cite(change)}</td><td>{source_evidence(evidence)}</td><td>{cite(significance)}</td><td>{html.escape(event_market_response(anchor, benchmark, date))}</td></tr>"
        for date, event_type, change, significance, evidence in case["sequence"]
    )

    def reflexive_mechanism(reflexive: str) -> str:
        if reflexive == "Yes":
            return "Rising prices and expectations ease financing or accelerate commitments, reinforcing the driver until capacity or funding reverses."
        if reflexive == "Partly":
            return "Scarcity or expectations can reinforce investment and commitment behavior, but the feedback is not primarily a direct financing loop."
        return "This driver operates mainly through fundamentals or policy rather than a material price-to-behavior feedback loop."

    drivers = "".join(f"<tr><td><strong>{html.escape(driver)}</strong><br><span class='importance'>{html.escape(importance)}</span></td><td>{cite(mechanism)}</td><td>{cite(evidence)}</td><td>{html.escape(reflexive_mechanism(reflexive))}</td><td>{cite(significance)}</td></tr>" for driver, importance, mechanism, significance, evidence, reflexive in case["drivers"])
    driver_map_html = f"<h2>Driver Map</h2><table><thead><tr><th>Driver / importance</th><th>Initial mechanism</th><th>Validation evidence</th><th>Reflexive mechanism</th><th>Destructive transition / leading test</th></tr></thead><tbody>{drivers}</tbody></table>"
    sources = "".join(f"<li id='{sid}'><a href='{url}'>{html.escape(title)}</a><span>{html.escape(note)}</span></li>" for sid, title, url, note in case["sources"])
    card_html = "".join(f"<div class='metric'><span>{label}</span><strong>{value}</strong></div>" for label, value in cards)
    snapshot_html = "".join(f"<div class='snapshot-item'><span>{html.escape(label)}</span><strong>{html.escape(value)}</strong></div>" for label, value in case["snapshot"])
    if spine := case.get("spine"):
        spine_html = "".join(
            f"<li><span>{html.escape(event_id)}</span><div><strong>{html.escape(label)}</strong><small>{html.escape(date_text)}</small><p class='spine-move'>{cite(move)}</p><p class='spine-implication'>{cite(implication)}</p></div></li>"
            for event_id, date_text, label, move, implication in spine
        )
    else:
        spine_html = "".join(f"<li><span>{html.escape(event_id)}</span><div><strong>{html.escape(label)}</strong><small>{date_text}</small></div></li>" for date_text, event_id, label, _ in case["events"])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(case['title'])} | Secular Trend Research</title><style>
      :root{{--ink:#17212b;--muted:#617080;--line:#d9e0e5;--paper:#ffffff;--ground:#f5f7f8;--blue:#1769aa;--orange:#d45f16;--green:#2d7757;--navy:#2d3c50}}*{{box-sizing:border-box}}body{{margin:0;background:var(--ground);color:var(--ink);font:15px/1.55 Arial,Helvetica,sans-serif}}main{{max-width:1080px;margin:0 auto;background:var(--paper);padding:42px 54px 64px}}header{{border-bottom:4px solid var(--blue);padding-bottom:24px}}.eyebrow{{color:var(--blue);font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;margin:0 0 10px}}h1{{font-size:38px;line-height:1.08;margin:0 0 10px;letter-spacing:0}}h2{{font-size:23px;margin:38px 0 12px;padding-top:6px;border-top:1px solid var(--line)}}h3{{margin:0;font-size:17px}}h4{{font-size:13px;margin:14px 0 6px;color:var(--navy)}}p{{margin:0 0 12px}}.subtitle{{color:var(--muted);font-size:18px;margin:0}}.lead{{font-size:18px;line-height:1.6;max-width:860px}}.thesis{{border-left:4px solid var(--orange);background:#fff7f1;padding:14px 18px;margin:20px 0 24px}}.snapshot-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}.snapshot-item{{border-top:3px solid var(--green);padding:11px;background:#f5f8f6;min-height:92px}}.snapshot-item span{{display:block;color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.04em}}.snapshot-item strong{{display:block;margin-top:5px;font-size:14px;line-height:1.35}}.causal-spine{{display:flex;gap:0;margin:0;padding:0;list-style:none;overflow-x:auto;border:1px solid var(--line)}}.causal-spine li{{min-width:245px;flex:1;display:flex;gap:8px;padding:12px;border-left:1px solid var(--line)}}.causal-spine li:first-child{{border-left:0}}.causal-spine span{{display:grid;place-items:center;width:22px;height:22px;flex:0 0 22px;border-radius:50%;background:var(--orange);color:#fff;font-weight:700;font-size:11px}}.causal-spine strong{{display:block;font-size:13px;line-height:1.3}}.causal-spine small{{display:block;color:var(--muted);margin-top:3px}}.spine-move,.spine-implication{{font-size:12px;line-height:1.4;margin:6px 0 0}}.spine-move{{color:var(--navy);font-weight:700}}.spine-implication{{color:var(--muted)}}.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.metric{{border:1px solid var(--line);padding:13px 14px;min-height:80px}}.metric span{{display:block;color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em}}.metric strong{{font-size:22px;display:block;margin-top:3px}}.chart-wrap{{border:1px solid var(--line);padding:14px;margin-top:12px}}svg{{width:100%;height:auto}}.chart-bg{{fill:#fbfcfc}}.grid{{stroke:#e0e6e9;stroke-width:1}}.axis,.legend{{fill:#72808d;font-size:11px}}.marker{{stroke:#a7b4bc;stroke-dasharray:4 4}}.marker-dot{{fill:var(--orange);stroke:#fff;stroke-width:2}}.marker-number{{fill:#fff;font-size:10px;font-weight:700;text-anchor:middle}}.anchor-line{{fill:none;stroke:var(--blue);stroke-width:2.5}}.benchmark-line{{fill:none;stroke:#82909a;stroke-width:2}}.anchor-swatch{{fill:var(--blue)}}.benchmark-swatch{{fill:#82909a}}.caption,.chart-context{{font-size:12px;color:var(--muted);margin-top:7px}}.chart-key{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px 18px;margin:12px 0 0;padding:0;list-style:none;font-size:12px}}.chart-key li{{border-top:1px solid #e6ecef;padding-top:6px}}.chart-key strong{{color:var(--orange)}}.chart-key span{{color:var(--muted);font-weight:700}}.chart-key em{{display:block;color:var(--green);font-style:normal;margin-top:2px}}.chart-key small{{display:block;margin-top:2px}}.chart-key a{{color:var(--blue);font-weight:700;text-decoration:none}}.phase-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}}.phase{{border:1px solid var(--line);padding:16px}}.phase-head{{display:flex;gap:10px;align-items:center;margin-bottom:10px}}.phase-head>span{{color:var(--blue);font-weight:700;font-size:18px}}.phase-head p{{color:var(--muted);font-size:12px;margin:0}}.why{{background:#f3f8fb;padding:10px;margin:0;font-size:14px}}.event-evidence{{margin-top:14px;border-top:1px solid var(--line)}}.event-evidence ul{{margin:0;padding:0;list-style:none}}.event-evidence li{{padding:10px 0;border-top:1px solid #e8edef;font-size:13px}}.event-evidence li:first-child{{border-top:0}}.event-date{{font-weight:700}}table{{border-collapse:collapse;width:100%;font-size:13px}}th{{background:#edf2f5;text-align:left}}th,td{{border:1px solid var(--line);padding:10px;vertical-align:top}}.event-type{{color:var(--blue);font-size:11px;font-weight:700;text-transform:uppercase}}.importance,.classification{{font-size:11px;color:var(--orange);font-weight:700;text-transform:uppercase}}.capex-audit th{{min-width:165px}}.capex-audit th:not(:first-child),.mechanism-audit th{{min-width:210px}}.roi-monitor{{background:#f1f5f3;border-left:4px solid var(--green);padding:14px 16px;margin-top:12px;font-size:14px}}.roi-monitor ul{{margin:8px 0 0;padding-left:19px}}.roi-monitor li{{margin:5px 0}}.event-register th{{min-width:110px}}.event-register th:nth-child(3),.event-register th:nth-child(5){{min-width:210px}}.event-register th:nth-child(4){{min-width:155px}}.event-register th:nth-child(6){{min-width:140px}}.sources{{padding-left:20px}}.sources li{{margin-bottom:9px}}.sources a,.source-ref{{color:var(--blue);font-weight:700;text-decoration:none}}.sources span{{display:block;color:var(--muted);font-size:13px}}.method{{background:#f1f5f3;padding:16px;border-left:4px solid var(--green);font-size:14px}}footer{{margin-top:34px;color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:14px}}@media(max-width:720px){{main{{padding:26px 18px}}h1{{font-size:30px}}.snapshot-grid,.metrics,.phase-grid,.chart-key{{grid-template-columns:1fr}}.causal-spine{{display:grid;grid-template-columns:1fr}}.causal-spine li{{border-left:0;border-top:1px solid var(--line)}}.causal-spine li:first-child{{border-top:0}}table{{display:block;overflow-x:auto;white-space:normal}}}}
      .cite{{color:var(--blue);font-weight:700;text-decoration:none;font-size:12px}}
      </style></head><body><main><header><p class="eyebrow">Secular Trend Research Report</p><h1>{html.escape(case['title'])}</h1><p class="subtitle">{html.escape(case['subtitle'])}</p></header>
      <h2>Investment Framing</h2><p class="lead">{case['overview']}</p><p class="thesis"><strong>Core cycle thesis.</strong> {case['thesis']}</p>
      <h2>Cycle Snapshot</h2><div class="snapshot-grid">{snapshot_html}</div>
      <h2>Causal Spine</h2><ol class="causal-spine">{spine_html}</ol>
      {driver_map_html}
      {mechanism_audit_html}
      {decision_framework_html}
      <h2>Cycle Performance</h2><div class="metrics">{card_html}</div><div class="chart-wrap">{chart_svg}<p class="caption">Anchor and S&P 500 are normalized at the price-confirmed breakout. Numbered markers map to the event key, which states the dated catalyst and subsequent price response.</p>{chart_key}</div>
      <div class="method"><strong>Measurement convention.</strong> Headline performance is the return from the price-confirmed breakout through the subsequent cycle peak, using daily adjusted-price data where Yahoo Finance provides it and a 0% annual risk-free rate for Sharpe. This is a cycle-window measure, not a full-period buy-and-hold result. The S&P comparison is a Yahoo Finance price-index comparison. See <a href="../00_methodology.md">methodology</a>.</div>
      {capex_audit_html}
      <h2>Phase Evidence</h2><p class="caption">Each phase synthesizes the retained validations, pullbacks, counter-conditions, and resolution evidence. The Event Register is the report's complete chronological timeline.</p><div class="phase-grid">{phase_html}</div>
      <h2>Pullback Read-Through</h2><table><thead><tr><th>Period</th><th>Drawdown</th><th>Classification</th><th>Price driver</th><th>What remained intact</th><th>Revalidation evidence</th><th>Subsequent outcome</th></tr></thead><tbody>{pullbacks}</tbody></table>
      <h2>Event Register</h2><p class="caption">Complete chronological ledger of retained events. The response uses the first trading session on or after the stated date through the next 10 trading sessions; dated ranges are not assigned an artificial single-session reaction.</p><table class="event-register"><thead><tr><th>Date</th><th>Role</th><th>Hard evidence / observed shift</th><th>Root source</th><th>Causal interpretation</th><th>10-session market response</th></tr></thead><tbody>{event_register}</tbody></table>
      <h2>Sources and Evidence</h2><ol class="sources">{sources}</ol>
      <footer>Generated {datetime.now(UTC).date().isoformat()} from saved project price data and linked public sources. This is research material, not investment advice.</footer></main></body></html>'''


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        (OUTPUT / f"{case['slug']}.html").write_text(report_html(case), encoding="utf-8")
    links = "".join(f"<li><a href='{case['slug']}.html'>{html.escape(case['title'])}</a><span>{html.escape(case['subtitle'])}</span></li>" for case in CASES)
    (OUTPUT / "index.html").write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Secular Trend Research</title><style>body{{font:16px/1.5 Arial,sans-serif;background:#f5f7f8;color:#17212b;margin:0}}main{{max-width:820px;margin:48px auto;background:#fff;padding:42px}}h1{{margin:0 0 8px}}p{{color:#617080}}ul{{list-style:none;padding:0;margin:28px 0 0}}li{{border-top:1px solid #d9e0e5;padding:18px 0}}a{{color:#1769aa;font-size:20px;font-weight:700;text-decoration:none}}span{{display:block;color:#617080;margin-top:4px}}</style><main><h1>Secular Trend Research</h1><p>Detailed HTML case studies with evidence-contained phase sequencing, price-confirmed breakout-to-peak metrics, driver maps, annotated price charts, and source lists.</p><ul>{links}</ul></main></html>''', encoding="utf-8")
    manifest = {"generated_at_utc": datetime.now(UTC).isoformat(), "reports": [case["slug"] for case in CASES]}
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
