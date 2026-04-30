<div align="center">

<br />

```
 ██████╗ ███╗   ███╗ ██████╗    ██████╗  ██████╗ ████████╗
██╔════╝ ████╗ ████║██╔════╝    ██╔══██╗██╔═══██╗╚══██╔══╝
███████╗ ██╔████╔██║██║         ██████╔╝██║   ██║   ██║   
╚════██║ ██║╚██╔╝██║██║         ██╔══██╗██║   ██║   ██║   
███████║ ██║ ╚═╝ ██║╚██████╗    ██████╔╝╚██████╔╝   ██║   
╚══════╝ ╚═╝     ╚═╝ ╚═════╝    ╚═════╝  ╚═════╝    ╚═╝   
```

<br />

**A fully autonomous Smart Money Concepts signal engine**  
**that monitors 25 crypto pairs and sends high-probability Unicorn setups directly to your Telegram.**

<br />

![Python](https://img.shields.io/badge/Python-3.10+-1a1a2e?style=for-the-badge&logo=python&logoColor=4fc3f7&labelColor=0d0d1a)
![CCXT](https://img.shields.io/badge/Data-Binance_API-1a1a2e?style=for-the-badge&logo=binance&logoColor=f0b90b&labelColor=0d0d1a)
![Telegram](https://img.shields.io/badge/Interface-Telegram_Bot-1a1a2e?style=for-the-badge&logo=telegram&logoColor=29b6f6&labelColor=0d0d1a)
![Docker](https://img.shields.io/badge/Deploy-Docker_Ready-1a1a2e?style=for-the-badge&logo=docker&logoColor=4fc3f7&labelColor=0d0d1a)
![Railway](https://img.shields.io/badge/Host-Railway.app-1a1a2e?style=for-the-badge&logo=railway&logoColor=ffffff&labelColor=0d0d1a)

</div>

<br />

---

<br />

## The Philosophy

Most retail traders lose because they trade **noise**. This bot ignores noise.

It is built on **ICT Smart Money Concepts** — specifically the *Unicorn Setup*, which requires:

1. A confirmed liquidity sweep of a structural point
2. A Market Structure Shift with measurable displacement
3. An **FVG and Breaker Block that overlap** — the highest-conviction entry confluence known in SMC

The bot only sends a signal when all three conditions are met. It never trades. It never forces. It waits.

<br />

---

<br />

## Feature Overview

<br />

<table>
<tr>
<td width="50%" valign="top">

### Signal Engine

The detection algorithm runs every **60 seconds** across all 25 pairs on the 15-minute timeframe.

- Swing Point identification via rolling window analysis
- FVG detection from 3-candle gap patterns
- Displacement filter: body must be >1.5× the 50-candle average
- Signal deduplication: same symbol blocked for 1 hour after an alert

</td>
<td width="50%" valign="top">

### Trade Manager

When you click **Enter Trade**, the bot takes over:

- Deducts 1,000 INR risk from your balance
- Calculates SL (0.5% below Breaker) and TP (1:2 RR)
- Monitors live price every 60 seconds via Binance ticker
- Sends an instant alert when TP or SL is hit
- Restores or deducts balance automatically

</td>
</tr>
<tr>
<td width="50%" valign="top">

### PNL Reporting

The bot tracks your full session performance:

- Starting balance: **10,000 INR**
- Hourly automated PNL report
- Balance delta in INR and percentage
- Active trade count visible at all times
- Manual `/pnl` command available anytime

</td>
<td width="50%" valign="top">

### Risk Controls

Hard rules that cannot be overridden:

- Maximum **5 simultaneous active trades**
- 1,000 INR fixed risk per position
- No new entry if balance insufficient
- No duplicate trades on the same symbol
- All trades logged to session history

</td>
</tr>
</table>

<br />

---

<br />

## Watchlist — 25 Pairs

<br />

<div align="center">

| Tier | Pairs |
|------|-------|
| **Major** | `BTC/USDT` `ETH/USDT` `BNB/USDT` `SOL/USDT` `XRP/USDT` |
| **Layer 1** | `ADA/USDT` `AVAX/USDT` `DOT/USDT` `NEAR/USDT` `ATOM/USDT` |
| **Layer 2** | `MATIC/USDT` `ARB/USDT` `OP/USDT` `LDO/USDT` `APT/USDT` |
| **DeFi** | `UNI/USDT` `LINK/USDT` `INJ/USDT` `FTM/USDT` `FIL/USDT` |
| **Alt** | `LTC/USDT` `BCH/USDT` `TRX/USDT` `ICP/USDT` `RNDR/USDT` |

</div>

<br />

---

<br />

## The Unicorn Setup — Logic Breakdown

```
HTF Trend Confirmed (4H Bullish / Bearish)
          |
          v
15m: Swing High / Low identified
          |
          v
Price sweeps the Swing Low (Liquidity Grab)
          |
          v
Strong Displacement Candle breaks Swing High
 [Body > 1.5x avg body over 50 candles]
          |
          v
FVG formed during displacement candle sequence
          |
          v
Breaker Block sits at the same price zone as FVG
          |
          v
[SIGNAL FIRED] — Entry Zone = FVG / Breaker overlap
                  SL = Breaker Low — 0.5%
                  TP = Entry + (Risk × 2)
```

<br />

---

<br />

## Project Structure

```
smc-bot/
│
├── bot.py                  Command handler, job scheduler, PNL engine
├── engine.py               SMC detection: FVG, Breaker, Displacement
│
├── PLAN.md                 Full development roadmap
├── DESIGN.md               Technical specification and signal logic
├── STRUCTURE.md            Architecture reference
├── STRATEGIES.md           Top 10 SMC setups reference sheet
│
├── Dockerfile              Container build for Railway / Docker
├── Procfile                Heroku / Render process declaration
├── requirements.txt        Python dependencies
└── .env.example            Environment variable template
```

<br />

---

<br />

## Getting Started

<br />

**Step 1 — Clone and set up your environment**

```bash
git clone https://github.com/your-username/smc-bot.git
cd smc-bot
pip install -r requirements.txt
```

<br />

**Step 2 — Configure your token**

```bash
cp .env.example .env
```

Open `.env` and add your token from [@BotFather](https://t.me/botfather):

```env
TELEGRAM_BOT_TOKEN=your_token_here
```

<br />

**Step 3 — Run the bot**

```bash
python bot.py
```

Open Telegram, find your bot, and send `/start`.

<br />

---

<br />

## Deploying to Railway

<br />

Railway is the recommended hosting platform. Your bot will run 24/7 for free on the Hobby tier.

<br />

```
1. Push this repository to GitHub (private repo recommended)

2. Go to railway.app and create a new project

3. Select "Deploy from GitHub Repo"

4. Under Variables, add:
      TELEGRAM_BOT_TOKEN = your_token_here

5. Railway detects the Dockerfile automatically and deploys.
   Your bot is now live.
```

<br />

> **No credit card required for the Railway Starter plan.** The bot is lightweight — it will comfortably run within free-tier limits.

<br />

---

<br />

## Bot Commands

<br />

<div align="center">

| Command | Description |
|---------|-------------|
| `/start` | Initialise the bot, set balance to 10,000 INR, start all background jobs |
| `/signal` | Manually trigger a market scan across all 25 pairs |
| `/trades` | View all currently active and monitored positions |
| `/pnl` | Get an instant snapshot of balance, PNL delta, and open trade count |

</div>

<br />

---

<br />

## Dependencies

<br />

<div align="center">

| Package | Version | Purpose |
|---------|---------|---------|
| `ccxt` | 4.1.84 | Binance Public API — OHLCV data, live tickers |
| `pandas` | 2.1.3 | Candle data manipulation and vectorised analysis |
| `numpy` | 1.26.2 | Numerical operations and rolling statistics |
| `python-telegram-bot` | 13.7 | Telegram API, commands, inline buttons, job queue |
| `python-dotenv` | 1.0.0 | Secure `.env` token loading |

</div>

<br />

All data is fetched from **Binance Public API** — no API keys required. No account. No authentication.

<br />

---

<br />

## Disclaimer

<div align="center">

This software is for **educational and personal research purposes only.**  
It does not execute real trades. It does not connect to any brokerage.  
All PNL figures are **simulated** based on a hypothetical starting balance.  
Trading cryptocurrencies involves substantial risk of loss.  
The authors accept no responsibility for financial decisions made using this tool.

</div>

<br />

---

<br />

<div align="center">

Built with precision. Designed for discipline.

**SMC Bot** — Trade what you see, not what you feel.

</div>
