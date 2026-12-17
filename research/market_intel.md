# HIVE Alpha — Market Intelligence Research (v1, 2026-12-16)

Scope: non-price intel for a Freqtrade bot that trades BTC/ETH/SOL against USD on Kraken spot, on 1h–1d candles. PAPER trading only.
How the facts were checked: web search and fetch on 2026-12-16. **[V]** means verified on the vendor's own page or docs. **[3P]** means it comes from a third-party write-up only. **[U]** means unverified, from general knowledge, or the sources conflict. Prices are in USD and can change; check them again before paying.
Network note: from this sandbox, every data host below was **refused by the agent proxy (HTTP 403, host not allowed)**. That includes api.alternative.me, Kraken, Binance, Bybit, OKX, Deribit, Coinbase, FRED, GDELT, Farside, Reddit and CryptoPanic. No live API call was made; the facts come from documentation pages. See §4.

---
## 1. Data-source catalogue

"Backtestable" means timestamped history reachable back to at least 2021-01-01 with the access tier shown.

### 1a. Sentiment indices
| Source | Provides | History / backtestable? | Access & limits | Paid | Terms | Reliability |
|---|---|---|---|---|---|---|
| **alternative.me Crypto Fear & Greed** | One BTC-centric 0–100 score per day | Yes. `limit=0` returns the full series [V]. The series starts in Feb 2018 [U, widely reported, not stated on the page] | `GET https://api.alternative.me/fng/?limit=0&format=json\|csv`, no key [V]. Rate limit not published [V] | Free | Commercial use allowed with attribution next to the data; must not impersonate them [V] | Long-running and widely used. The method is opaque and may have been re-weighted over time [U]. It is one daily print, so treat its timing carefully (§2) |
| CoinGlass F&G endpoint | Same idea, CoinGlass version | Daily all-time on paid plans [V] | Needs an API key [V] | From $29/mo | See CoinGlass | Not needed if you use alternative.me |
| CoinGecko / CoinStats F&G charts | Mirrors of the alternative.me data | [U] | Keys required | Freemium | Vendor ToS | Derived data; only useful as a cross-check |

Refs: https://alternative.me/crypto/fear-and-greed-index/ · https://docs.coinglass.com/reference/cryptofear-greedindex · https://ideas.repec.org/a/eme/rbfpps/rbf-08-2023-0224.html. That paper finds the F&G index predicts weekly BTC/ETH returns, but its sample is only Jul 2022–Jun 2023 and the authors warn the result is sensitive to the period. Treat it as a hypothesis to test, not proof.

### 1b. Derivatives positioning (funding, OI, liquidations)
| Source | Provides | History / backtestable? | Access & limits | Paid | Terms | Reliability |
|---|---|---|---|---|---|---|
| **Kraken Futures public API** (same venue as HIVE) | Historical funding for perps (`fundingRate`, `relativeFundingRate`, period-start timestamp) | **Partial.** The docs give no depth [V]. A third-party tool says it is a rolling window of about 1 year [3P]. Doc sample rows date from 2022 | `GET https://futures.kraken.com/derivatives/api/v3/historical-funding-rates?symbol=PF_…`, no auth [V]. The guide also lists `/derivatives/api/v3/historicalfundingrates` and futures OHLCV at `/api/charts/v1/...` [V]. No bulk dump [V] | Free | Kraken API ToS | Authoritative for the Kraken venue. Kraken funding is hourly, so normalise it before comparing with 8h venues [3P]. **Start archiving it daily now.** |
| **Binance USDⓈ-M public futures** | Funding history, OI statistics, long/short ratios, taker buy/sell volume, basis | Funding: no retention limit stated, paged from `startTime` [V], so 2021+ is likely available. **OI statistics and ratios: latest 30 days only** [V]. Daily OI and ratios CSVs exist on data.binance.vision (`metrics`). An example row is from 2023, start date [U] [V-issue] | `fapi.binance.com`, no key for most endpoints [V] | Free | **US caveat:** Binance.com futures endpoints return "Service unavailable from a restricted location" to US-hosted servers, and Binance.US has no futures [V-forum]. Pulling data from a non-US host to get around this can breach Binance ToS. This applies if the owner or the bot host is in the US; get legal or ToS clearance or skip it | The deepest market by volume, so it is the best positioning proxy, but access is the problem |
| **Bybit v5 public** | OI history (`/v5/market/open-interest`, intervals 5min–1d, start/end time, cursor) [V]; funding history | OI from symbol launch [V, "launch time"]. A third party says funding and OI are full history [3P] | `api.bybit.com`, no key | Free | Bybit restricts US users for trading. Whether public data is geo-blocked from US IPs is [U] | Good free OI history. US ToS question as with Binance |
| **Coinbase International / derivatives API** | Funding-rate records per session date | Depth not stated [V] | Host `api.exchange.fairx.net` in the docs [V]. Auth unclear [V] | [U] | US availability not stated [V] | Low priority |
| **CoinGlass API v4** | Aggregated funding, OI, liquidations and heatmaps, long/short ratios, ETF flows (BTC/ETH/SOL…), F&G [V] | **1d interval: all-time on every plan.** Intraday is limited: Hobbyist 4h=180d and no 1h; Startup 1h=180d; Standard 1h=360d; Professional 1h=720d [V] | `open-api-v4.coinglass.com`, `CG-API-KEY` header. No free tier [V]. 30 / 80 / 300 / 1,200 requests/min | $29 / $79 / $299 / $699 a month (annual $348 / $948 / $3,588 / $8,388) [V] | Commercial use only from Standard up; Hobbyist and Startup are personal use [3P] | The best single source for cross-exchange liquidations and aggregated OI. Methods are proprietary |
| Deribit / OKX public APIs | Funding, OI, DVOL (implied volatility) | [U] | Public | Free | Offshore venues; US ToS caveats | Optional later |

Refs: https://docs.kraken.com/api/docs/futures-api/trading/historical-funding-rates · https://docs.kraken.com/exchange/guides/general/historical-data · https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics · https://github.com/binance/binance-public-data/issues/211 · https://dev.binance.vision/t/base-url-for-futures-data/32952 · https://bybit-exchange.github.io/docs/v5/market/open-interest · https://download-crypto-currencies-data.readthedocs.io/en/latest/how-to/derivatives.html · https://docs.cdp.coinbase.com/api-reference/derivatives-api/rest-api/funding-rate/get-historical-funding-rates.md · https://coinglass.com/pricing · https://docs.coinglass.com/ · https://dev.to/great-time-flies/coinglass-api-review-2026-is-it-worth-it-for-crypto-quant-traders-2bcf

### 1c. On-chain flows
| Source | Provides | History / backtestable? | Access & limits | Paid | Terms | Reliability |
|---|---|---|---|---|---|---|
| **CryptoQuant** | Exchange net flows and reserves, miner flows, stablecoin flows, plus market data | The pricing page says Basic (free) gives daily data with 3 years of history, and Advanced gives hourly with full history. **The MCP page says** Basic gets 30 days and Advanced/Professional get 1 year [V, conflicting]. On-chain API only on Professional and above [V] | Credits: Basic 10K, Advanced 300K, Pro 500K a month. Pro 120 requests/min [V] | Advanced $29/mo yearly or $39 monthly (market data only). **Professional $99/mo yearly or $109 monthly (on-chain API)**. Premium $799/mo [V] | Downloads fall under the "personal-use licence of your plan"; redistribution not stated [V] | Respected. Exchange-flow labels change over time, so history is **not point-in-time** (address relabelling restates the past) [U, industry-known] |
| **Glassnode** | Deep on-chain metrics (BTC/ETH; SOL more limited [U]) | The full API is only on Professional. Advanced gets "API Light": 14 days, daily, 50 calls/day [V] | Credits: 1 for BTC, 2 for altcoins [V] | Advanced $49/mo. **Professional from $584/mo** (annual) [V] | Vendor ToS | Gold standard, but too expensive for this stage. Same relabelling caveat |
| Coin Metrics Community | Free on-chain metrics and reference rates | History back to genesis for many metrics [U] | Docs now redirect to Talos's knowledge base [observed]; details [U] | Free community tier [U] | Historically non-commercial licence [U] | Worth a look as a free on-chain baseline. Verify before use |
| Santiment | On-chain, social volume, dev activity | **Free/no plan: restricted metrics only give data older than 1 year and exclude the last 30 days** (the page also says 2 years elsewhere) [V] | Rate limits by plan, numbers not shown [V] | Sanbase Pro $49/mo, Max $249/mo ("full API access to real-time data") [V]. Which plan includes the API is unclear [V] | Vendor ToS | Free tier is fine for backtests but useless live because of the 30-day lag |

Refs: https://cryptoquant.com/pricing · https://cryptoquant.com/mcp · https://docs.glassnode.com/basic-api/api-key · https://studio.glassnode.com/pricing?billingCycle=yearly · https://academy.santiment.net/sanapi/historical-and-realtime-data-restrictions/ · https://app.santiment.net/pricing · https://docs.coinmetrics.io/packages/coin-metrics-community-data

### 1d. ETF flows
| Source | Provides | History / backtestable? | Access | Paid | Terms | Reliability |
|---|---|---|---|---|---|---|
| **Farside Investors** | Daily US spot BTC ETF net flows by ticker in US$m (IBIT, FBTC, GBTC, …, MSBT); ETH/SOL pages [U] | Since the BTC ETFs launched in Jan 2024 [U, launch date is well known]. That is **less than 2021**, so a backtest covers about 3 years. The main page shows recent weeks and links an "all data" table [V] | HTML only, no API [V] | Free | "All rights reserved"; no reuse licence [V]. Scraping for private research is a grey area, so ask Farside or use a licensed feed | Widely cited. Late issuers appear as "-" and are filled in later (revisions) [V], so snapshot daily |
| SoSoValue API | ETF flow history (BTC/ETH…) | [U] | Key required [U]; doc pages exist [V] | Free tier [U] | [U] | Verify |
| CoinGlass ETF endpoints | BTC, ETH, SOL, XRP, HYPE ETF flows [V] | 1d all-time [V] | Key | From $29/mo | Personal use on low tiers | Good licensed option |

Refs: https://farside.co.uk/btc · https://sosovalue.gitbook.io/soso-value-api-doc/history-document · https://docs.coinglass.com/reference/etf-flows-history

### 1e. Macro and calendar
| Source | Provides | History | Access | Cost | Terms | Notes |
|---|---|---|---|---|---|---|
| **FRED / ALFRED** | Rates (DGS2, DGS10), dollar (DTWEXBGS), VIX (VIXCLS), credit spreads, CPI, payrolls | Decades. **ALFRED vintages** (`realtime_start/realtime_end`) show what was known on a past date [V] | Free API key (registration) [U, standard FRED practice]. API host `api.stlouisfed.org` [U] | Free | FRED ToS; some series are third-party copyrighted [U] | Use vintages for revised series like CPI and payrolls |
| **Federal Reserve FOMC calendar** | Meeting and statement dates, minutes (2021–2027 page) | 2021+ on one page [V-title] | HTML | Free | Public | The event list for event studies |
| BLS CPI / jobs release schedule | Release timestamps (08:30 ET) | Long | HTML / ICS [U] | Free | Public | Needed for CPI and NFP event windows |
| TradingView MCP `economic calendar` | Calendar, news, OHLCV, screener | — | OAuth. Daily call caps: Essential about 10, Ultimate 500 [V] | TradingView plan | **Personal use; no bulk download, no AI training, no automated trading** [V] | Not allowed as a bot input. Human research only |

Refs: https://fred.stlouisfed.org/docs/api/fred/fred_vs_alfred.html · https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm · https://www.tradingview.com/mcp/

### 1f. News
| Source | Provides | History | Access | Cost | Terms | Reliability |
|---|---|---|---|---|---|---|
| **GDELT DOC 2.0** | Global news article volume and **tone timelines** for any query ("bitcoin", "SEC crypto") | **Searchable since 2017-01-01** [V]. Timeline modes cover the whole window; ArticleList only the most recent 3 months [V] | `api.gdeltproject.org`, no key | Free | Open; attribution expected [U] | Noisy and English-dominated [U], but free, has timestamps and covers 2021+. A good free news regime proxy |
| CryptoPanic | Aggregated crypto headlines with votes and "panic" scores | Archive depth [U] | Key required | A third party says Pro from $29.99/mo and 100 requests/day free [3P]. The vendor page body could not be read | [U] | Mark as unverified. The free API was reportedly cut back [U] |
| CryptoCompare / CoinDesk Data news | Headline archive since 2014 [3P] | 2014+ [3P] | Key | From $39/mo [3P] | Vendor ToS | Possible backtestable headline archive; verify |
| Messari | Research and news | — | **Lite and Pro plans retired in 2026; Enterprise only; Market Data API only on full Enterprise** [V] | Enterprise (quote) | — | Out of budget |

Refs: https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/ · https://cryptopanic.com/developers/api/about · https://eakdigital.com/top-10-crypto-news-apis-real-time-data-for-trading · https://docs.messari.io/user-guides/welcome/plan-deprecation-faq

### 1g. Social
| Source | Status (2026) | Backtestable? | Cost | Verdict |
|---|---|---|---|---|
| **X (Twitter) API** | Pay-per-use: **$0.005 per post read**, capped at 3M reads a month, then Enterprise. No free tier, only promotional credits [V] | Full-archive pricing not stated [V]; building a 2021+ history would be very expensive | $$$ | Skip for now |
| **Reddit Data API** | Self-service keys closed 2025-11-11. Approval needed. New public requests stop 2026-10-31. Unregistered apps cut off from 2027-01-12 and the public API ends in March 2027. Commercial use needs a contract. Deleted content must be purged from stored data, including derived sets [3P-press] | No legitimate bulk history | Contract | Skip; the purge rule also breaks reproducible backtests |
| **LunarCrush v4** | Galaxy Score, AltRank, social dominance and sentiment across X, YouTube, Reddit and TikTok. **All plans include MCP + API** [V] | History depth not published [V/3P] | Light $90, Medium $300, Heavy $900 a month; 1,000 free trial credits [V]; pay-as-you-go $1 per 1K requests [3P] | Possible later. Check history depth with the trial credits first |
| Santiment social volume | See 1c | Free tier: data older than 30 days | $49+/mo | A cheap backtest-only option |

Refs: https://docs.x.com/x-api/getting-started/pricing · https://www.cpomagazine.com/digital/reddits-2026-api-changes-what-enterprise-data-and-privacy-teams-need-to-know/ · https://lunarcrush.com/support/how-much-does-lunarcrush-cost · https://twitterapi.io/blog/lunarcrush-api (competitor-authored)

### 1h. MCP servers for AI agents
| Server | Endpoint | What it exposes | Access | Fit for HIVE |
|---|---|---|---|---|
| **TradingView MCP (official, beta)** | `https://mcp.tradingview.com/mcp` [V] | OHLCV, economic series, screener, news, filings, economic calendar, alerts, Pine run/backtest [V] | OAuth with a TradingView login; daily call caps by plan [V] | **ToS bans automated trading, bulk download and AI training** [V]. Use only for interactive analyst Q&A, never as a bot feed |
| Community "tradingview-mcp" (atilaahmettaner, mikeh-22, etc.) | PyPI/GitHub | Screener and TA via unofficial scraping [U] | Unofficial | Avoid: ToS risk and fragile |
| **Glassnode MCP (beta)** | `https://mcp.glassnode.com` [V] | Metric discovery and fetch, bulk fetch [V] | **Keyless public access limited to 30 days of history**; an API key removes the limit but uses credits [V] | Good for live "what is on-chain doing" questions; not for backtests without a paid key |
| **CryptoQuant MCP** | `https://mcp.cryptoquant.com/mcp` [V] | 200+ on-chain metrics, research and Quicktake [V] | OAuth or "Keyless" shared limit; plan rules apply [V] | Same as above |
| LunarCrush MCP | Included in every paid plan [V] | Social metrics | Paid | Later |
| CoinGlass MCP (forgequant, community) | glama.ai listing | Wraps the CoinGlass API [U] | Needs a CoinGlass key | Unofficial; review the code before use |
| Santiment MCP connector | Listed on mcpservers.org [U] | Santiment metrics [U] | [U] | Verify |

Refs: https://www.tradingview.com/mcp/ · https://docs.glassnode.com/guides-and-tutorials/glassnode-mcp-server · https://cryptoquant.com/mcp · https://glama.ai/mcp/servers/forgequant/coinglass-mcp · https://mcpservers.org/servers/atilaahmettaner/tradingview-mcp
**MCP rule:** MCP servers suit the *research analyst*, a human or agent asking questions. Backtests need **raw, archived, versioned files**. Do not backtest through an MCP.

---
## 2. Testing whether intel adds value without hindsight bias

**2.1 Point-in-time ("as-of") discipline**
- Every intel row gets three timestamps: `event_time` (what the value describes), `publish_time` (when it first became public) and `ingest_time` (when HIVE stored it). Backtests join on **`publish_time` plus a safety lag**, never on `event_time`.
- Conservative lags to start with, to be tightened only with evidence:
  - F&G: one value per UTC day, publish time [U]. For a value dated D, assume it is usable from D 01:00 UTC on 1h strategies; on 1d candles use it on the D+1 candle.
  - Farside ETF flows: day-T flows are usable from T+1 12:00 UTC (US issuers report after the close, and late filers appear as "-").
  - Funding: a Kraken rate is stamped at period *start* [V]. Use it only after that period's settlement.
  - FRED: use **ALFRED vintages** for revised series (CPI, payrolls). Market series (DGS10, VIX) are usable on the next day.
  - Exchange-flow on-chain data: vendors relabel addresses and restate history, so their history is not point-in-time. Treat backtests on it as optimistic, or only use data archived by HIVE.
- In Freqtrade, put intel in informative dataframes that are already shifted to their availability time before merging (`merge_informative_pair` only guards against timeframe lookahead, not publication lag). Add a unit test asserting that no intel timestamp is later than the candle open time.
- **Start archiving now.** Pull every free feed daily into append-only Parquet with `ingest_time`. Some histories cannot be bought back later (Binance OI is 30 days, Kraken funding is about 1 year [3P], Farside revisions).

**2.2 Design: filter or regime input, not standalone signals**
- Keep the existing price strategy fixed. Intel may only **veto entries, scale position size, or switch a regime flag**. Compare baseline against baseline plus filter on identical trades. Fewer degrees of freedom means less overfitting.
- Fix thresholds *before* looking, e.g. F&G ≥ 80 or ≤ 20, funding z-score > 2 over 30 days, or **use quantiles computed only on past data** (expanding window).

**2.3 Event studies with matched controls**
- Event study: for each trigger (e.g. funding z > 2, F&G ≥ 80, FOMC day), measure forward returns and drawdown at 4h, 24h and 72h, compared with **matched control times**: same asset, same hour of day and day of week, similar trailing 30-day volatility and trend (e.g. price vs. 50d MA), but no trigger.
- Placebo gates: a random veto that blocks the **same share of trades** as the real filter, repeated 1,000 times. The real filter must beat about the 95th percentile of the random gates.
- Overlap: triggers cluster, so use block bootstrap (blocks of 1–2 weeks) for confidence intervals rather than iid t-tests.

**2.4 Out of sample and multiple testing**
- Split: **2021–2023 for design, 2024 for validation, 2025–2026 as a sealed holdout** touched once. Walk-forward with expanding windows.
- 2021+ contains only about 2–3 regimes (2021 bull, 2022 bear, 2023–24 recovery and ETF era). Report results per regime; a filter that only works in 2022 is a bear-market hedge, not an edge.
- Keep a log of every variant tried, and apply a deflated-Sharpe or Bonferroni-style haircut to the number of variants.
- Include fees and slippage (Kraken taker fees), and judge by **max drawdown, Calmar and time in market**, not only total return. A risk-off filter usually earns its keep by cutting drawdowns.

---
## 3. Recommended starter stack and first experiments

**Starter stack (all free; history from 2021 or earlier except ETF flows):**
1. **alternative.me Fear & Greed**: daily, 2018+, free, licence allows attributed use. *Sentiment regime.*
2. **Funding rates**: Kraken Futures for the live venue, plus one deep-history source for backtests. Options: (a) **CoinGlass Hobbyist $29/mo**, with daily aggregated funding and OI all-time [V] but personal-use licence; or (b) Bybit or Binance public history, **only after the US ToS question is resolved**. *Crowding regime.*
3. **FRED/ALFRED + FOMC/CPI calendar**: free. *Macro risk-off regime (DXY, 10y, VIX) and event blackouts.*
4. **GDELT DOC 2.0 tone and volume for "bitcoin" and "crypto regulation"**: free, 2017+. *News-shock regime.*
5. Optional, from Jan 2024: **Farside ETF flows** (or CoinGlass ETF endpoints): *institutional demand regime*, with a shorter test window.

**Experiment 1: F&G extreme-greed entry veto / extreme-fear size-up (1d and 4h)**
- Rule: with the existing strategy fixed, block new longs when F&G (lagged as in §2.1) ≥ 80. Variant B: allow 1.5× size when ≤ 20. Thresholds are fixed now.
- Proves or disproves: whether a crowd-euphoria gauge cuts drawdowns or bad entries beyond what price trend already captures. Compare against random-veto placebos and the trend-only matched control. **Kill criterion:** no Calmar improvement in 2024 validation, or improvement only in 2022.

**Experiment 2: Funding and OI crowding filter (1h–4h)**
- Rule: block longs when the 30-day z-score of daily aggregated funding is > 2 **and** OI has risen > X% in 7 days (crowded longs). Event study of 72h forward returns and liquidation-cascade drawdowns after triggers, against matched controls.
- Proves or disproves: whether derivatives crowding predicts downside for *spot* BTC/ETH/SOL at HIVE's horizons, and whether Kraken-only funding is enough or aggregated data is needed (compare both over the overlapping last ~12 months). That tells you whether CoinGlass is worth paying for.

**Experiment 3: Macro event blackout and risk-off regime**
- Rule A: no new entries from 12h before to 12h after FOMC statements and CPI releases. Rule B: halve size when VIX > 25 **or** the 20-day change in DXY is above +2% (ALFRED-aligned). Compare with random blackout windows of the same count and length.
- Proves or disproves: whether macro shocks hurt the strategy enough to justify standing aside, and whether a TradFi risk-off flag helps crypto risk management after 2021 (when crypto–equity correlation rose [U]).

After these: GDELT tone shock (experiment 4) and ETF flow momentum (experiment 5, 2024+ only). Paid on-chain data (CryptoQuant Professional) only if experiments 1–3 show that regime filters work at all.

---
## 4. What the owner needs to sign up for or pay for, and hosts to allow

**Sign-ups and costs (nothing has been signed up for; no credentials entered):**
| Item | Needed for | Cost | Action by owner |
|---|---|---|---|
| alternative.me F&G | Experiment 1 | Free, no key | None (show attribution in any UI) |
| Kraken / Kraken Futures public API | Funding (live venue) | Free, no key | None |
| FRED API key | Experiment 3 | Free registration | Register at fred.stlouisfed.org and store the key in HIVE secrets, not in the repo |
| GDELT | Experiment 4 | Free | None |
| Farside | Experiment 5 | Free; no reuse licence | Ideally email Farside for permission, or use the CoinGlass ETF endpoints |
| **CoinGlass Hobbyist** (optional, recommended for experiment 2) | Aggregated funding, OI, liquidations, ETF flows, daily all-time | **$29/mo** ($348/yr). Startup $79/mo for 1h data (180d) | Personal-use licence; upgrade to Standard ($299) if HIVE is ever commercial |
| CryptoQuant Professional (later) | On-chain exchange flows API | $99–109/mo | Only after experiments 1–3 |
| Santiment Pro (optional) | Social and on-chain backtests | $49/mo; API inclusion unclear | Confirm API access before paying |
| LunarCrush (optional) | Social metrics plus MCP | From $90/mo | Use the 1,000 free trial credits to check history depth first |
| Glassnode Professional | Deep on-chain | From $584/mo | Not recommended now |
| X API / Reddit | Social | $0.005/post / contract only | Not recommended |
| Binance / Bybit futures data | Deep OI history | Free | **Decision needed:** confirm ToS for a US-based user. Binance.com futures APIs block US locations |

**Network hosts to allow for the AI agent.** All are currently blocked by the sandbox proxy; this was tested.
- Core (free): `api.alternative.me`, `api.kraken.com`, `futures.kraken.com`, `api.stlouisfed.org` [U host] and `fred.stlouisfed.org`, `alfred.stlouisfed.org` [U], `api.gdeltproject.org`, `www.federalreserve.gov`, `www.bls.gov`, `farside.co.uk`
- Paid, if bought: `open-api-v4.coinglass.com`, `api.cryptoquant.com` [U host], `mcp.cryptoquant.com`, `api.glassnode.com` [U host], `mcp.glassnode.com`, `api.santiment.net`, `lunarcrush.com`, `cryptopanic.com`
- Only after the ToS decision: `api.bybit.com`, `fapi.binance.com`, `data.binance.vision`
- Interactive research only (not the bot): `mcp.tradingview.com`
- Allowed domains are set in claude.ai Settings > Capabilities on individual paid plans, or by an org admin.

**Open items to verify before building:** CryptoQuant free-tier history (3 years vs 30 days, the pages conflict); Kraken Futures funding depth (about 1 year per [3P]); the data.binance.vision metrics start date; CryptoPanic's current plans; SoSoValue terms; Coin Metrics Community licence after the Talos redirect; F&G daily publish time.
