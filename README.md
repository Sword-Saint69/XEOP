<div align="center">

<br/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=28&pause=1000&color=00D4FF&center=true&vCenter=true&width=700&lines=SMC+Signal+Bot;6+Strategies+%7C+25+Pairs+%7C+Real-Time+Alerts;Smart+Money+Concepts+%E2%80%94+Engineered" alt="Typing SVG" />

<br/>

![Python](https://img.shields.io/badge/Python-3.10+-000000?style=for-the-badge&logo=python&logoColor=00D4FF&labelColor=0A0A0A&color=111827)
![Binance](https://img.shields.io/badge/Data-Binance_Public_API-000000?style=for-the-badge&logo=binance&logoColor=F0B90B&labelColor=0A0A0A&color=111827)
![Telegram](https://img.shields.io/badge/Interface-Telegram_Bot-000000?style=for-the-badge&logo=telegram&logoColor=29B6F6&labelColor=0A0A0A&color=111827)
![Docker](https://img.shields.io/badge/Container-Docker_Ready-000000?style=for-the-badge&logo=docker&logoColor=4FC3F7&labelColor=0A0A0A&color=111827)
![Railway](https://img.shields.io/badge/Deploy-Railway.app-000000?style=for-the-badge&logo=railway&logoColor=FFFFFF&labelColor=0A0A0A&color=111827)

<br/>

![Strategies](https://img.shields.io/badge/Strategies-6_Active-8B5CF6?style=flat-square)
![Pairs](https://img.shields.io/badge/Watchlist-25_Pairs-0EA5E9?style=flat-square)
![Scan](https://img.shields.io/badge/Scan_Interval-60_Seconds-10B981?style=flat-square)
![Risk](https://img.shields.io/badge/Risk_Per_Trade-1000_INR-F59E0B?style=flat-square)
![Max Trades](https://img.shields.io/badge/Max_Active-5_Trades-EF4444?style=flat-square)
![Balance](https://img.shields.io/badge/Starting_Balance-10,000_INR-EC4899?style=flat-square)

</div>

<br/>

---

<br/>

<div align="center">

### The Problem With Most Signal Bots

They chase candles. They alert on every RSI cross. They ignore structure.

**SMC Bot is built differently.**

It detects where **institutions leave footprints** — and waits for price to return to them.

</div>

<br/>

---

<br/>

## 6 Active Strategies

<br/>

<table>
<tr>
<td width="50%" valign="top" bgcolor="#0D1117">

### `U` Unicorn Setup
**Breaker Block + FVG Confluence**

The highest-conviction SMC entry. Requires a liquidity sweep, a displacement candle >1.5× average size, and a Fair Value Gap that overlaps exactly with the resulting Breaker Block.

![Difficulty](https://img.shields.io/badge/Difficulty-High-EF4444?style=flat-square)
![Frequency](https://img.shields.io/badge/Frequency-Low-6366F1?style=flat-square)
![Win_Rate](https://img.shields.io/badge/Expected_WR-75--85%25-10B981?style=flat-square)

</td>
<td width="50%" valign="top">

### `S` Silver Bullet
**5m Killzone FVG**

Time-based strategy. Scans for 5-minute Fair Value Gaps only during London Open (08–10 UTC) and NY Open (13–15 UTC). High-frequency, high-accuracy within the window.

![Difficulty](https://img.shields.io/badge/Difficulty-Medium-F59E0B?style=flat-square)
![Frequency](https://img.shields.io/badge/Frequency-Medium-6366F1?style=flat-square)
![Win_Rate](https://img.shields.io/badge/Expected_WR-65--75%25-10B981?style=flat-square)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### `T` Turtle Soup
**Stop Hunt Reversal**

Identifies candles that wick above a Swing High or below a Swing Low and immediately close back inside. This is the institutional stop raid — the real move follows in the opposite direction.

![Difficulty](https://img.shields.io/badge/Difficulty-Low-10B981?style=flat-square)
![Frequency](https://img.shields.io/badge/Frequency-Medium-6366F1?style=flat-square)
![Win_Rate](https://img.shields.io/badge/Expected_WR-65--70%25-10B981?style=flat-square)

</td>
<td width="50%" valign="top">

### `F` OTE — Optimal Trade Entry
**Fibonacci 62–79% Zone**

After a structural swing, price retraces into the 62–79% Fibonacci level. Entry at the 70.5% sweet spot. Only valid when the retracement aligns with a discount (bullish) or premium (bearish) zone.

![Difficulty](https://img.shields.io/badge/Difficulty-Medium-F59E0B?style=flat-square)
![Frequency](https://img.shields.io/badge/Frequency-Medium-6366F1?style=flat-square)
![Win_Rate](https://img.shields.io/badge/Expected_WR-60--70%25-10B981?style=flat-square)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### `O` Order Block Retest
**Institutional Candle Zone**

Locates the last bearish candle before a major bullish move (or vice versa). When price returns to this zone, the engine confirms the retest and fires a signal.

![Difficulty](https://img.shields.io/badge/Difficulty-Low-10B981?style=flat-square)
![Frequency](https://img.shields.io/badge/Frequency-High-EF4444?style=flat-square)
![Win_Rate](https://img.shields.io/badge/Expected_WR-60--68%25-10B981?style=flat-square)

</td>
<td width="50%" valign="top">

### `B` Breaker Block
**Failed OB Flip**

An Order Block that was violated — price punched through it. When price returns to this broken zone, it has now flipped polarity. Bullish zones become bearish and vice versa.

![Difficulty](https://img.shields.io/badge/Difficulty-High-EF4444?style=flat-square)
![Frequency](https://img.shields.io/badge/Frequency-Low-6366F1?style=flat-square)
![Win_Rate](https://img.shields.io/badge/Expected_WR-70--80%25-10B981?style=flat-square)

</td>
</tr>
</table>

<br/>

---

<br/>

## Commands — 14 Total

<br/>

<table>
<tr>
<th>Command</th>
<th>Description</th>
<th>Category</th>
</tr>
<tr>
<td><code>/start</code></td>
<td>Initialize bot, set balance to 10,000 INR, start all background jobs</td>
<td><img src="https://img.shields.io/badge/-Core-8B5CF6?style=flat-square"/></td>
</tr>
<tr>
<td><code>/signal</code></td>
<td>Manual full scan — all 25 pairs across all 6 strategies instantly</td>
<td><img src="https://img.shields.io/badge/-Signal-0EA5E9?style=flat-square"/></td>
</tr>
<tr>
<td><code>/pnl</code></td>
<td>Full PNL report with per-strategy breakdown, win rates, and balance</td>
<td><img src="https://img.shields.io/badge/-Finance-10B981?style=flat-square"/></td>
</tr>
<tr>
<td><code>/trades</code></td>
<td>View all currently open and monitored positions</td>
<td><img src="https://img.shields.io/badge/-Finance-10B981?style=flat-square"/></td>
</tr>
<tr>
<td><code>/history</code></td>
<td>Last 10 closed trades with result (TP/SL) and PNL per trade</td>
<td><img src="https://img.shields.io/badge/-Finance-10B981?style=flat-square"/></td>
</tr>
<tr>
<td><code>/stats</code></td>
<td>Overall win rate and strategy rankings sorted by net PNL</td>
<td><img src="https://img.shields.io/badge/-Analytics-F59E0B?style=flat-square"/></td>
</tr>
<tr>
<td><code>/top</code></td>
<td>Single best-performing strategy with trades, win rate, and PNL</td>
<td><img src="https://img.shields.io/badge/-Analytics-F59E0B?style=flat-square"/></td>
</tr>
<tr>
<td><code>/balance</code></td>
<td>Quick one-line balance, PNL delta, and open trade count</td>
<td><img src="https://img.shields.io/badge/-Finance-10B981?style=flat-square"/></td>
</tr>
<tr>
<td><code>/watchlist</code></td>
<td>Display all 25 default pairs plus any custom pairs added</td>
<td><img src="https://img.shields.io/badge/-Config-EC4899?style=flat-square"/></td>
</tr>
<tr>
<td><code>/strategies</code></td>
<td>List all 6 strategies with a one-line description of each</td>
<td><img src="https://img.shields.io/badge/-Config-EC4899?style=flat-square"/></td>
</tr>
<tr>
<td><code>/addpair SYMBOL</code></td>
<td>Add any Binance pair to the live watchlist (e.g. <code>/addpair DOGE/USDT</code>)</td>
<td><img src="https://img.shields.io/badge/-Config-EC4899?style=flat-square"/></td>
</tr>
<tr>
<td><code>/pause</code></td>
<td>Pause the automatic 60-second scanner without stopping the bot</td>
<td><img src="https://img.shields.io/badge/-Control-EF4444?style=flat-square"/></td>
</tr>
<tr>
<td><code>/resume</code></td>
<td>Resume the automatic scanner after a pause</td>
<td><img src="https://img.shields.io/badge/-Control-EF4444?style=flat-square"/></td>
</tr>
<tr>
<td><code>/reset</code></td>
<td>Clear all history, close all trades, restore balance to 10,000 INR</td>
<td><img src="https://img.shields.io/badge/-Control-EF4444?style=flat-square"/></td>
</tr>
</table>

<br/>

---

<br/>

## Watchlist — 25 Pairs

<br/>

<div align="center">

| Tier | Pairs |
|------|-------|
| ![Major](https://img.shields.io/badge/Major-F0B90B?style=flat-square) | `BTC/USDT` `ETH/USDT` `BNB/USDT` `SOL/USDT` `XRP/USDT` |
| ![L1](https://img.shields.io/badge/Layer_1-8B5CF6?style=flat-square) | `ADA/USDT` `AVAX/USDT` `DOT/USDT` `NEAR/USDT` `ATOM/USDT` |
| ![L2](https://img.shields.io/badge/Layer_2-0EA5E9?style=flat-square) | `MATIC/USDT` `ARB/USDT` `OP/USDT` `LDO/USDT` `APT/USDT` |
| ![DeFi](https://img.shields.io/badge/DeFi-10B981?style=flat-square) | `UNI/USDT` `LINK/USDT` `INJ/USDT` `FTM/USDT` `FIL/USDT` |
| ![Alt](https://img.shields.io/badge/Alt-EC4899?style=flat-square) | `LTC/USDT` `BCH/USDT` `TRX/USDT` `ICP/USDT` `RNDR/USDT` |

*Use `/addpair SYMBOL` to add any additional Binance pair at runtime.*

</div>

<br/>

---

<br/>

## Signal Flow

```
[Binance Public API]  →  OHLCV every 60s  →  [Scanner: 25 pairs × 6 strategies]
                                                            |
                              ┌─────────────────────────────┤
                              │                             │
                         Signal Found                  No Signal
                              │                         (wait)
                         Dedup Check
                    (same signal < 1h? skip)
                              │
                       Telegram Alert
                    [Strategy Card + Enter Button]
                              │
                    User clicks "Enter Trade"
                              │
                   ┌──────────┴──────────┐
             Limit check             Balance check
             (max 5 trades)          (≥ 1000 INR)
                              │
                    Trade registered
                    SL / TP set
                    Balance deducted
                              │
                    [Monitor Job — every 60s]
                              │
                   ┌──────────┴──────────┐
               TP Hit                 SL Hit
          +2000 INR profit         -1000 INR loss
          Alert sent               Alert sent
          Trade closed             Trade closed
```

<br/>

---

<br/>

## Setup & Installation

<br/>

**1. Clone the repository**
```bash
git clone https://github.com/your-username/smc-bot.git
cd smc-bot
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure your token**
```bash
cp .env.example .env
# Open .env and paste your token from @BotFather
```

**4. Run**
```bash
python bot.py
```

Open Telegram, find your bot, and send `/start`.

<br/>

---

<br/>

## Deploy to Railway

<br/>

```
1.  Push this repo to GitHub (private recommended)

2.  Go to railway.app  →  New Project  →  Deploy from GitHub Repo

3.  Select your smc-bot repository

4.  Variables tab  →  Add:
      TELEGRAM_BOT_TOKEN = your_token_here

5.  Railway auto-detects the Dockerfile and deploys.
    Your bot runs 24/7 — no computer required.
```

> No credit card needed for the Railway Starter plan. The bot runs well within free-tier limits.

<br/>

---

<br/>

## Dependencies

<br/>

<div align="center">

| Package | Version | Role |
|---------|---------|------|
| `ccxt` | 4.1.84 | Binance market data — OHLCV and live tickers |
| `pandas` | 2.1.3 | Candle manipulation and vectorised analysis |
| `numpy` | 1.26.2 | Rolling statistics and numerical operations |
| `python-telegram-bot` | 13.7 | Bot API, commands, inline buttons, job queue |
| `python-dotenv` | 1.0.0 | Secure `.env` token loading |

</div>

<br/>

---

<br/>

## Risk & Disclaimer

<div align="center">

![Disclaimer](https://img.shields.io/badge/FOR_EDUCATIONAL_USE_ONLY-EF4444?style=for-the-badge)

This bot does not place real trades. All PNL figures are simulated.
Crypto trading involves substantial risk of capital loss.
Past win rates do not guarantee future results.
The authors accept no liability for financial decisions made using this tool.

</div>

<br/>

---

<br/>

<div align="center">

![Footer](https://img.shields.io/badge/Built_with_precision._Designed_for_discipline.-1a1a2e?style=for-the-badge&labelColor=0D1117&color=0D1117)

**SMC Bot** — Wait for the setup. Trust the structure.

</div>
