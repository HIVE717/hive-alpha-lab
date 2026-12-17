# HIVE Alpha — Shorting & Leverage Research (Oregon retail, Freqtrade)

Prepared: 2026-12-16 · Analyst role: Short & Leverage Research · Status: research only, no accounts opened, no credentials used.

**Labels used:** **[V]** = verified on a primary source fetched today · **[S]** = secondary source (press) · **[U]** = UNVERIFIED / inferred — confirm before acting.
Note: this sandbox's network blocks direct exchange APIs (api.kraken.com, futures.kraken.com, Coinbase), so no endpoint was live-tested.

---

## 0. Bottom line (TL;DR)

1. **The landscape changed in 2026.** Oregon retail now has several *onshore, CFTC-regulated* ways to short/leverage crypto: Kraken US spot margin (May 2026), Kraken US perpetuals on Bitnomial (June 2026), Coinbase US perpetual-style + dated nano futures (since 2025), Robinhood perps (phased rollout from late 2026), and CME micro BTC/ETH futures via brokers (IBKR etc.).
2. **Freqtrade can short only in `futures` mode** — `margin` mode is "currently unavailable" [V]. Supported futures exchanges (stable 2026.11): Binance, Bitget, Bybit, Gate, Hyperliquid, Kraken (`krakenfutures`), OKX [V]. **None of Coinbase, Robinhood, IBKR/CME, or Kraken spot margin is usable by Freqtrade for shorts.**
3. **Key open question:** Freqtrade's `krakenfutures` adapter talks to `futures.kraken.com` (Kraken's *international* derivatives venue). Whether **US** Kraken Derivatives US (KDUS) perps are reachable through that API is **[U] — not documented anywhere I could find.** If yes, it is the cleanest path (same Kraken relationship, Freqtrade-native). If no, the US options require a custom adapter or another engine.
4. **Research now, no account changes:** backtest shorts in Freqtrade futures mode on Kraken Futures public data (OHLCV + mark + funding are public), or download-only Binance/Bybit futures data as a proxy. Paper/dry-run only.
5. **Offshore venues (Binance.com, Bybit, OKX, Bitget, Gate, Hyperliquid) are NOT legitimate options for a US person** — their terms restrict US users; using them via VPN breaches terms and US law exposure. Use their *public data* only.

---

## 1. Venues available to an Oregon retail resident

None of the primary pages below lists Oregon as excluded; Kraken says "certain states may be restricted" and confirms eligibility at sign-up [V]. Treat Oregon availability as **likely but confirm at onboarding [U]**.

### 1a. Kraken — US spot margin (Kraken Pro) — *short via borrow*
- Live since **2026-05-06** for "all eligible US Kraken Pro traders"; previously ECP-only (USD 10M threshold). Long **or short** supported. Provided by NinjaTrader Clearing LLC d/b/a **Kraken Derivatives US** (CFTC FCM / NFA), financing by Payward Accredited LLC [V] — https://blog.kraken.com/product/margin/cftc-regulated-spot
- Eligibility: verified Kraken account + unlock flow (short financial/experience questionnaire, risk disclosures); futures and margin unlock together [V] — https://support.kraken.com/articles/unlock-us-derivatives ; US retail vs ECP split [V] — https://support.kraken.com/articles/4402532394260-client-eligibility-for-margin-trading-services
- Max leverage: **20x BTC/USD; 10x/5x/3x/2x tiers** on ~25–28 pairs. Margin call at equity = 80% of required margin; **auto-liquidation may occur at 40%** [V] — https://support.kraken.com/articles/getting-started-us-margin (blog says "up to 10x" — the support page is newer; leverage "may vary by asset").
- Fees: opening fee (on margin extended) + normal maker/taker + **rollover every 4h**, rate locked at entry and shown on the order form; actual rates not published on the page [V] — https://support.kraken.com/articles/us-margin-fees
- Collateral: USD and supported crypto in the Kraken Pro balance [V].
- API for bots: Kraken's spot REST has historically supported a `leverage` order parameter; **whether US retail margin is exposed via API: [U]**. **Freqtrade: not supported** (margin mode unavailable).

### 1b. Kraken — US perpetual futures (KDUS, listed on Bitnomial)
- Announced 2026-05-29, launched ~2026-06-15; listed on **Bitnomial Exchange (CFTC DCM, acquired by Kraken parent Payward)**; 8-hour funding convention per announcement [V/S] — https://blog.kraken.com/product/kraken-derivatives-us/first-cftc-regulated-perpetual-futures-for-us-traders ; https://www.theblock.co/news/markets/2026-06-15-kraken-launches-crypto-perps-trading-in-us-on-kraken-pro-404751
- Coins: 16–17 USD-quoted perps incl. BTC, ETH, SOL, XRP, ADA, AAVE, XLM, LTC, DOT, BCH, LINK, DOGE, HBAR, AVAX, XTZ, SHIB, TRX [V] — https://kraken.com/features/futures ; https://support.kraken.com/ua/articles/us-perpetual-futures
- Collateral **USD only** at launch; same account/wallet as Kraken's CME futures; funding **netted and cash-settled once daily at 3:00 pm CT** [V] (support article).
- Leverage: "varies by contract", BTC/ETH higher tiers; intraday margin (reduced) vs higher overnight requirement [V]. Exact max: **[U]**.
- Fees — **sources conflict:** features page says **0.25% of notional to open + 0.25% to close** [V]; support article says exchange + NFA + clearing fee + flat per-contract commission [V]. **Confirm the live schedule [U].** 0.25%/side would be ~10x Kraken spot maker fees — a serious drag for a high-turnover bot.
- Liquidation fee: **$10** if trading perps only; $25/$50 if also trading other futures [V].
- API: **not stated on any page found [U]**. KDUS eligibility page: KDUS serves US clients only; Kraken's non-US derivatives (futures.kraken.com) is a separate product [V] — https://support.kraken.com/articles/360023786632-kraken-derivatives-eligibility

### 1c. Kraken — CME micro futures via KDUS / NinjaTrader
- KDUS (CFTC FCM) connects to CME/CBOT/NYMEX/COMEX; launch micros: **MBT (Micro BTC), MET (Micro ETH)**, MES, MNQ. Commissions via NinjaTrader as low as **$0.09/side with a $1,499 lifetime licence**, free tier exists; free L1 CME data for non-pros [V] — https://www.kraken.com/learn/futures-trading-us-futures-compliance
- Bot path: NinjaTrader platform (NinjaScript C#) — not Freqtrade.

### 1d. Coinbase Financial Markets (CFM) — dated + perpetual-style nano futures
- CFM is FCM + DCM. Nano BTC = 1/100 BTC, nano ETH = 1/10 ETH; whole contracts only; 24/7 with Friday 5–6 pm ET break [V] — https://help.coinbase.com/coinbase/derivatives/us-derivatives-intro
- Eligibility: US resident, Coinbase spot account first, photo ID, **SSN/TIN required**, suitability review (age, experience, employer, income, net worth); position limits scale with income/net worth [V] (same page). No states listed as excluded.
- Perpetual-style: launched 2025-07-21, **up to 10x**, taker fees "as low as 0.02%" [S] — https://cryptoslate.com/coinbase-starts-cftc-regulated-perpetuals-for-us-traders-offering-10x-leverage-and-0-02-fees/ . Funding **calculated hourly**, settled daily ~12 am ET weekdays [V] — https://help.coinbase.com/coinbase/derivatives/us-perpetual-futures-overview
- Margin: clearinghouse-set; opt-in intraday leverage (e.g. 10% intraday vs 20% overnight margin); margin ratio ≥100% → liquidation; **can jump at the 4 pm ET overnight transition with no price move** [V] — https://help.coinbase.com/zh-us/coinbase/derivatives/us-derivatives-leverage-margin
- API: Advanced Trade API has futures endpoints (balance summary, sweeps, intraday margin settings); fee = Advanced Trade structure (beta doc cited 0.05%) [V] — https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/guides/futures . Current US futures fee schedule not on public help page **[U]**.
- **Freqtrade: not a supported futures exchange.**

### 1e. Robinhood perps (Robinhood Derivatives, FCM)
- Unveiled 2026-09-29; phased rollout; BTC/ETH up to **10x**, SOL/XRP/DOGE/ADA/LINK/HYPE up to **3x**; 0.01% promo fee to 2026-12-31; P&L settles every 15 min [S] — https://cryptobriefing.com/robinhood-launches-crypto-perpetual-futures-us/
- **No public trading API for derivatives found [U]** → unsuitable for an automated bot.

### 1f. CME micro BTC/ETH via Interactive Brokers (or Schwab, NinjaTrader, etc.)
- MBT = **0.10 BTC**; Globex Sun–Fri 6 pm–5 pm ET with daily 1-hour break (not 24/7); futures permission required, typically approved overnight [V] — https://investors.interactivebrokers.com/en/trading/cme-micro-bitcoin.php
- Dated, cash-settled monthlies — **no funding rate, but basis + roll cost**. IBKR commissions/margin: **[U]** (see IBKR commissions page). Notional per MBT is ~0.1 BTC, so even 1 contract is large relative to "small capital" — check margin before planning.
- API: IBKR TWS/Client Portal API; QuantConnect LEAN and NautilusTrader both have IBKR integrations [U — confirm versions].
- Tax note [U, consult a CPA]: CME futures are Sec. 1256 contracts (60/40). Whether DCM-listed perps (Coinbase/Bitnomial) get the same treatment is not settled in sources reviewed.

### 1g. Bitnomial direct
- CFTC DCM; Bitcoin perps (market "pbuc"); accepts crypto as margin; direct sign-up via Bitnomial Clearing (FCM) with extra verification; dev docs at bitnomial.com/exchange/docs [V] — https://bitnomial.com/market/perpetuals . Retail fees/leverage/API suitability **[U]**. Kraken's US perps route to the same order book.

### 1h. Not legitimate for a US person
- **Hyperliquid** (Freqtrade-supported DEX): terms classify US residents/citizens as Restricted Persons and prohibit VPNs [S] — https://www.datawallet.com/crypto/is-hyperliquid-available-in-the-usa
- **Binance.com, Bybit, OKX, Bitget, Gate**: not available to US persons (general knowledge, **[U] not re-verified today**). Use public market data only.

### Summary table

| Venue | Short how | Max lev. (crypto) | Funding/borrow | Fees | Bot API | Freqtrade |
|---|---|---|---|---|---|---|
| Kraken US spot margin | borrow & sell | 20x BTC, 2–10x others [V] | rollover /4h [V] | opening + maker/taker [V] | [U] | **No** (margin mode unavailable) |
| Kraken US perps (Bitnomial) | perp | varies, BTC/ETH highest [V] | daily net settle [V] | 0.25%/side **or** per-contract [conflict] | [U] | **Unclear** — `krakenfutures` targets futures.kraken.com [U] |
| Coinbase CFM nano perps/dated | perp/dated | 10x [S] | hourly calc [V] | ~0.02–0.05% [S/V] | Yes (Advanced Trade) [V] | No |
| Robinhood perps | perp | 10x BTC/ETH, 3x alts [S] | — | 0.01% promo [S] | No public API [U] | No |
| CME micros via IBKR | dated futures | exchange margin | basis/roll | broker comm. [U] | Yes (TWS) | No |

---

## 2. Freqtrade compatibility

Sources: https://github.com/freqtrade/freqtrade/blob/stable/docs/index.md , https://github.com/freqtrade/freqtrade/blob/develop/docs/leverage.md , https://github.com/freqtrade/freqtrade/blob/develop/docs/exchanges.md (raw files fetched; stable `__version__ = "2026.11"`).

- **Shorting requires `trading_mode: futures`** with `margin_mode` isolated/cross; strategy must set `can_short = True`. `margin` mode is "currently unavailable" [V].
- **Kraken Futures** support was merged 2026-03-22 (PR #12706): exchange id `krakenfutures`, **isolated** mode, USD-settled (`stake_currency: USD`), `stoploss_on_exchange` with mark/last/index trigger; standard OHLCV download (no `--dl-trades` needed) [V].
- Freqtrade assumes it is the **only user of the account** when leveraged (liquidation math) [V].
- Freqtrade computes liquidation prices but **does not model liquidation fees** [V].

**Decision tree**
1. Ask Kraken support (owner action): *"Can a US KDUS client trade US perpetuals via API, and is it the futures.kraken.com v3 API (ccxt `krakenfutures`)?"* If yes → Freqtrade works natively (best case). Validate first on `demo-futures.kraken.com` (no account needed for demo) [V] — https://docs.kraken.com/exchange/guides/futures/introduction
2. If no → options, cheapest first:
   - **Coinbase CFM via custom code**: CCXT's `coinbase` class covers Advanced Trade; futures order/position coverage in CCXT and Freqtrade **[U]**. A Freqtrade futures adapter for Coinbase is a non-trivial fork (leverage tiers, liquidation price, funding fetch). Est. effort: weeks.
   - **Separate small executor**: keep Freqtrade for signals (dry-run, webhook/REST API out), and a thin Python service places perp orders via Coinbase Advanced Trade SDK. Simpler than a fork; you lose Freqtrade's position accounting on that leg.
   - **Different engine**: QuantConnect LEAN (IBKR → CME micros; Coinbase brokerage historically spot-only [U]) or NautilusTrader (IBKR adapter; Coinbase/Bitnomial adapters [U]). Good for CME dated futures, heavier to learn.

---

## 3. Backtesting shorts — data required

| Data | Why | Free source |
|---|---|---|
| Futures/perp OHLCV | trade prices | Freqtrade `download-data --trading-mode futures` on `krakenfutures` (public endpoints) [V docs]; Binance public dumps (data.binance.vision) as proxy [U: access from US for download] |
| Mark price candles | liquidation & stop triggers | auto-downloaded by Freqtrade in futures mode (`mark`) [V] |
| Funding rate history | carry cost/income of perps | auto-downloaded (`funding_rate` candles) [V]; Kraken Futures public `historicalfundingrates` endpoint [U, not live-tested] |
| Borrow/rollover rates | spot-margin shorts | Kraken shows rates per order; no free history found [U] → assume conservative constant (e.g. 0.02%/4h, **placeholder**, not a quoted rate) |
| Basis (perp − spot, or future − spot) | perp ≠ spot; dated futures roll | compute from perp OHLCV vs Kraken spot OHLCV you already have |
| Open interest (optional) | regime/crowding signal | `--candle-types open_interest` on supported exchanges [V] |
| Fees + slippage | realism | set from venue schedule; for Kraken US perps test both 0.25%/side and a low per-contract case |

Where funding data is missing, Freqtrade errors with "No data found"; workaround `futures_funding_rate: 0` — but this makes results optimistic for shorts in down-trends where shorts pay funding [V] (leverage.md "Unavailable funding rates").

**Can spot OHLCV approximate an early price study?** Yes, for a *directional signal study only* (does the short signal predict falling prices?). Caveats:
- Ignores funding (often ±0.01%/8h normally, much larger in squeezes) — on multi-day holds this can dominate edge.
- Ignores perp–spot basis and the fact that **liquidation and stops trigger on mark price**, not spot.
- US perps launched mid-2026 → **very short native history**; international Kraken/Binance perps are proxies with different liquidity and funding regimes.
- Spot can't be shorted in Freqtrade spot mode — you'd research by inverting signals in analysis notebooks, or by running futures-mode backtests on Kraken Futures/Binance futures data.
- Different fee level (0.25%/side vs spot maker) can flip a marginal strategy negative.

---

## 4. Leverage risk controls

**Mechanics**
- Liquidation when equity < maintenance margin. Kraken US margin: call at 80%, liquidation at 40% of required margin [V]. Coinbase: margin ratio ≥100% → liquidation; overnight-margin step-up at 4 pm ET can trigger it with zero price movement [V].
- Approx. adverse move to liquidation ≈ (1/leverage − maintenance margin rate). At 2x ≈ 40–45%; at 3x ≈ 28–30% (illustrative; depends on venue MMR) [U].
- **Isolated** margin caps loss to the position's collateral; adding funds to the account does **not** move an isolated position's liquidation price [V]. **Cross** shares collateral — one bad trade moves every position's liquidation price; cross effects are not fully simulated in dry-run/backtest [V].
- Liquidation fees ($10–$50 at Kraken US [V]) and Freqtrade not modelling them [V].

**Recommended guardrails for HIVE's bot**
1. `margin_mode: isolated` only. `leverage()` callback hard-capped at **2x** (3x only after ≥3 months of clean paper results).
2. Stoploss well inside liquidation: `liquidation_buffer ≥ 0.10`, stoploss ≤ ~1/3 of distance to liquidation; **`stoploss_on_exchange: true`** with mark-price trigger.
3. Enable `liquidation_warn_ratio` (default 0.2) + Telegram — as last-resort alert only [V].
4. Dedicated sub-account/API key used **only** by the bot (Freqtrade requirement) [V]; API key with trade permission, **no withdrawal permission**, IP-whitelisted.
5. Portfolio caps: max total notional ≤ 1.5× equity; max 2–3 concurrent shorts; per-trade risk ≤ 1% of equity.
6. Funding guard: skip/close shorts when funding is strongly negative (shorts paying) beyond a threshold.
7. Time guards: avoid holding through Coinbase/CME session breaks and overnight-margin transitions; flatten before scheduled maintenance.
8. Kill switch: daily loss limit (e.g. −3%) and max-drawdown (e.g. −10%) → `/stopentry` and flatten; alert human.
9. Short-squeeze guard: no new shorts after +X% 1h spikes or on illiquid alts; BTC/ETH (and maybe SOL) only at first.
10. Paper first: ≥ 4–8 weeks dry-run on the target venue before live; live start with ≤ $500–1,000 risk capital.

---

## 5. Recommendation

### (a) Research shorts now — no account changes (cost: $0)
1. Keep Kraken spot live/paper as is.
2. Create a separate Freqtrade config with `trading_mode: futures`, `margin_mode: isolated`, `exchange: krakenfutures`, `stake_currency: USD`, `dry_run: true`, no API keys.
3. `freqtrade download-data --exchange krakenfutures --trading-mode futures -t 5m 1h --pairs BTC/USD:USD ETH/USD:USD` (pair symbols [U] — check `freqtrade list-markets`). This fetches OHLCV + mark + funding from public endpoints (needs network access to futures.kraken.com, which is blocked in this sandbox).
4. Backtest `can_short = True` strategies at 1x and 2x, with fees at **0.25%/side (pessimistic)** and **0.05%/side (optimistic)**; report funding P&L separately.
5. Optional cross-check on Binance/Bybit futures public data (download only; never trade there).

### (b) Later: trade shorts/leverage with small capital
**Preferred route — Kraken US (one relationship, possible Freqtrade-native):**
- Owner signs up: in Kraken Pro → unlock US Derivatives (questionnaire + disclosures; margin and futures unlock together) [V]. Account cost $0.
- **Before funding:** get written answer from Kraken on API access for US perps and the live fee schedule. If API = futures.kraken.com → run Freqtrade `krakenfutures` dry-run with real keys (read-only first), then small live.
- Costs: per-trade fees (0.25%/side per features page, or per-contract — confirm), funding, $10 liquidation fee. Capital: start $500–$1,000.

**Fallback — Coinbase CFM nano perps (best documented US API):**
- Owner: Coinbase account → apply for US Derivatives (ID, SSN, income/net-worth suitability) [V]. $0 to open; fees ~0.02–0.05% [S/V].
- Requires custom executor or Freqtrade fork (weeks of engineering). Nano BTC (0.01 BTC) suits small capital.

**Not recommended for HIVE now:** Robinhood (no bot API), CME micros (0.1 BTC contract too large for small capital, not 24/7, different engine), Kraken US spot margin (Freqtrade can't use margin mode), any offshore venue.

### Owner actions checklist (none performed by this analyst)
- [ ] Ask Kraken support: US perps API availability + endpoint + fee schedule + Oregon eligibility.
- [ ] Allow network access to futures.kraken.com / api.kraken.com for research downloads.
- [ ] Decide fallback (Coinbase CFM) only if Kraken API answer is "no".
- [ ] CPA consult on tax treatment of perps vs Sec. 1256 futures.

## Open items / unverified
- US perps API (Kraken, Robinhood); Kraken US perp max leverage & definitive fees; IBKR MBT margin/commissions; CCXT Coinbase futures coverage; Binance data download from US; Oregon not explicitly confirmed by any venue.
