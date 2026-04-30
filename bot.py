import os
import time
import logging
from telegram import Update, ParseMode, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Updater, CommandHandler, CallbackContext, CallbackQueryHandler
)
from dotenv import load_dotenv
from engine import SMCEngine

load_dotenv()
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

engine = SMCEngine()

MAX_ACTIVE_TRADES = 5
RISK_PER_TRADE_INR = 1000.0
INITIAL_BALANCE = 10000.0

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL STATE
# ─────────────────────────────────────────────────────────────────────────────

state = {
    "balance_inr":      INITIAL_BALANCE,
    "initial_balance":  INITIAL_BALANCE,
    "active_trades":    [],   # {symbol, strategy, type, entry, sl, tp, qty_inr, time}
    "history":          [],   # closed trades with result
    "sent_signals":     {},   # {symbol_strategy: last_epoch}
    "paused":           False,
    "custom_pairs":     [],
}

STRATEGY_EMOJIS = {
    "UNICORN":       "U",
    "SILVER_BULLET": "S",
    "TURTLE_SOUP":   "T",
    "OTE":           "F",
    "ORDER_BLOCK":   "O",
    "BREAKER_BLOCK": "B",
}

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def escape(text: str) -> str:
    """Escape special chars for MarkdownV2."""
    for ch in r"\_*[]()~`>#+-=|{}.!":
        text = text.replace(ch, f"\\{ch}")
    return text

def format_signal_msg(setup: dict) -> str:
    emoji = STRATEGY_EMOJIS.get(setup['strategy'], "·")
    side_icon = "LONG" if setup['type'] == 'BULLISH' else "SHORT"
    return (
        f"[{emoji}] *{setup['strategy']}  —  {escape(setup['symbol'])}*\n"
        f"Direction : `{side_icon}`\n"
        f"Price     : `{setup['price']}`\n"
        f"Entry Zone: `{setup['entry_zone'][0]}  —  {setup['entry_zone'][1]}`\n"
        f"Stop Loss : `{setup['sl']}`\n"
        f"Take Profit: `{setup['tp']}`\n"
        f"Note      : _{escape(setup['note'])}_\n"
        f"Time      : `{setup['time']}`\n"
        f"[View Chart](https://www.tradingview.com/chart/?symbol=BINANCE:{setup['symbol'].replace('/', '')})"
    )

def strategy_pnl_breakdown() -> str:
    """Per-strategy closed PNL summary."""
    strategies = [
        "UNICORN", "SILVER_BULLET", "TURTLE_SOUP",
        "OTE", "ORDER_BLOCK", "BREAKER_BLOCK"
    ]
    lines = []
    for s in strategies:
        trades = [t for t in state['history'] if t.get('strategy') == s]
        wins   = [t for t in trades if t.get('result') == 'TP']
        losses = [t for t in trades if t.get('result') == 'SL']
        pnl    = sum(t.get('pnl', 0) for t in trades)
        emoji  = STRATEGY_EMOJIS.get(s, "·")
        if not trades:
            lines.append(f"`[{emoji}] {s:<14}` — no closed trades")
        else:
            wr = int(len(wins) / len(trades) * 100)
            sign = "+" if pnl >= 0 else ""
            lines.append(
                f"`[{emoji}] {s:<14}` W:{len(wins)} L:{len(losses)} "
                f"WR:{wr}% PNL:{sign}{pnl:.0f}INR"
            )
    return "\n".join(lines)

def open_trade(symbol, strategy, side, entry, sl, tp):
    """Register a new trade into state."""
    state['balance_inr'] -= RISK_PER_TRADE_INR
    state['active_trades'].append({
        "symbol":   symbol,
        "strategy": strategy,
        "type":     side,
        "entry":    entry,
        "sl":       sl,
        "tp":       tp,
        "qty_inr":  RISK_PER_TRADE_INR,
        "time":     time.time()
    })

def close_trade(trade, result, current_price, bot, chat_id):
    """Move trade to history and update balance."""
    if result == 'TP':
        profit = trade['qty_inr'] * 2
        state['balance_inr'] += trade['qty_inr'] + profit
        trade['pnl'] = profit
        trade['result'] = 'TP'
        bot.send_message(
            chat_id,
            f"*TARGET HIT* — {escape(trade['symbol'])} \\[{trade['strategy']}\\]\n"
            f"Closed at `{current_price}` · Profit: `+{profit:.0f} INR`",
            parse_mode=ParseMode.MARKDOWN_V2
        )
    else:
        trade['pnl'] = -trade['qty_inr']
        trade['result'] = 'SL'
        bot.send_message(
            chat_id,
            f"*STOP LOSS HIT* — {escape(trade['symbol'])} \\[{trade['strategy']}\\]\n"
            f"Closed at `{current_price}` · Loss: `-{trade['qty_inr']:.0f} INR`",
            parse_mode=ParseMode.MARKDOWN_V2
        )
    trade['close_price'] = current_price
    state['history'].append(trade)

# ─────────────────────────────────────────────────────────────────────────────
# BACKGROUND JOBS
# ─────────────────────────────────────────────────────────────────────────────

def auto_scan_signals(context: CallbackContext):
    """Runs every 60 seconds — scans all pairs for all strategies."""
    if state['paused']:
        return

    chat_id = context.job.context
    watchlist = engine.get_watchlist() + state['custom_pairs']

    for symbol in watchlist:
        signals = engine.scan_all(symbol)
        for setup in signals:
            key = f"{symbol}_{setup['strategy']}"
            if time.time() - state['sent_signals'].get(key, 0) < 3600:
                continue
            state['sent_signals'][key] = time.time()

            sl, tp = setup['sl'], setup['tp']
            callback_data = f"entry|{symbol}|{setup['strategy']}|{setup['type']}|{setup['price']}|{sl}|{tp}"
            keyboard = [[InlineKeyboardButton(
                f"ENTER TRADE  [{setup['strategy']}]  1000 INR",
                callback_data=callback_data
            )]]
            context.bot.send_message(
                chat_id,
                format_signal_msg(setup),
                parse_mode=ParseMode.MARKDOWN_V2,
                reply_markup=InlineKeyboardMarkup(keyboard),
                disable_web_page_preview=True
            )

def monitor_trades(context: CallbackContext):
    """Runs every 60 seconds — checks TP/SL for all active trades."""
    chat_id = context.job.context
    to_close = []

    for trade in state['active_trades']:
        try:
            ticker = engine.exchange.fetch_ticker(trade['symbol'])
            price  = ticker['last']
            bull   = trade['type'] == 'BULLISH'

            if (bull and price >= trade['tp']) or (not bull and price <= trade['tp']):
                to_close.append((trade, 'TP', price))
            elif (bull and price <= trade['sl']) or (not bull and price >= trade['sl']):
                to_close.append((trade, 'SL', price))
        except Exception as e:
            logging.error(f"monitor_trades({trade['symbol']}): {e}")

    for trade, result, price in to_close:
        state['active_trades'].remove(trade)
        close_trade(trade, result, price, context.bot, chat_id)

def send_pnl_report(context: CallbackContext):
    """Hourly PNL broadcast."""
    chat_id = context.job.context
    _send_pnl(context.bot, chat_id)

def _send_pnl(bot, chat_id):
    total_pnl = state['balance_inr'] - state['initial_balance']
    pct       = (total_pnl / state['initial_balance']) * 100
    sign      = "+" if total_pnl >= 0 else ""
    closed    = len(state['history'])
    wins      = len([t for t in state['history'] if t.get('result') == 'TP'])
    wr        = int(wins / closed * 100) if closed else 0

    header = (
        f"*HOURLY PNL REPORT*\n\n"
        f"Balance  : `{state['balance_inr']:,.2f} INR`\n"
        f"Total PNL: `{sign}{total_pnl:.2f} INR` \\({sign}{pct:.1f}%\\)\n"
        f"Open     : `{len(state['active_trades'])} trades`\n"
        f"Closed   : `{closed} trades`  Win Rate: `{wr}%`\n\n"
        f"*Per\\-Strategy Breakdown:*\n"
        + strategy_pnl_breakdown()
    )
    bot.send_message(chat_id, header, parse_mode=ParseMode.MARKDOWN_V2)

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND HANDLERS
# ─────────────────────────────────────────────────────────────────────────────

def start(update: Update, context: CallbackContext):
    """/start — Initialize bot and all background jobs."""
    chat_id = update.message.chat_id
    if 'jobs_started' not in context.chat_data:
        jq = context.job_queue
        jq.run_repeating(auto_scan_signals, interval=60, first=3,  context=chat_id)
        jq.run_repeating(monitor_trades,    interval=60, first=5,  context=chat_id)
        jq.run_repeating(send_pnl_report,   interval=3600, first=10, context=chat_id)
        context.chat_data['jobs_started'] = True

    update.message.reply_markdown_v2(
        "*SMC Signal Bot — Active*\n\n"
        "Scanning 25 pairs · 6 strategies · every 60 seconds\n\n"
        "`/signal`     — Manual full scan\n"
        "`/pnl`        — PNL with per\\-strategy breakdown\n"
        "`/trades`     — Open positions\n"
        "`/history`    — Last 10 closed trades\n"
        "`/stats`      — Win rate \\& strategy rankings\n"
        "`/balance`    — Quick balance check\n"
        "`/watchlist`  — All monitored pairs\n"
        "`/strategies` — Strategy list \\& descriptions\n"
        "`/addpair`    — Add a custom pair \\(e\\.g\\. /addpair DOGE/USDT\\)\n"
        "`/pause`      — Pause auto scanner\n"
        "`/resume`     — Resume auto scanner\n"
        "`/top`        — Best strategy by PNL\n"
        "`/reset`      — Reset balance \\& history\n"
        f"\nBalance: `{state['balance_inr']:,.2f} INR`"
    )

def signal_command(update: Update, context: CallbackContext):
    """/signal — Manual full scan across all pairs."""
    update.message.reply_text("Scanning 25 pairs across 6 strategies...")
    watchlist = engine.get_watchlist() + state['custom_pairs']
    count = 0
    for symbol in watchlist:
        signals = engine.scan_all(symbol)
        for setup in signals:
            count += 1
            sl, tp = setup['sl'], setup['tp']
            callback_data = f"entry|{symbol}|{setup['strategy']}|{setup['type']}|{setup['price']}|{sl}|{tp}"
            keyboard = [[InlineKeyboardButton(
                f"ENTER  [{setup['strategy']}]  1000 INR",
                callback_data=callback_data
            )]]
            update.message.reply_text(
                format_signal_msg(setup),
                parse_mode=ParseMode.MARKDOWN_V2,
                reply_markup=InlineKeyboardMarkup(keyboard),
                disable_web_page_preview=True
            )
    if count == 0:
        update.message.reply_text("No setups found across all 25 pairs. Markets are consolidating.")

def pnl_command(update: Update, context: CallbackContext):
    """/pnl — Instant PNL with per-strategy breakdown."""
    _send_pnl(context.bot, update.message.chat_id)

def trades_command(update: Update, context: CallbackContext):
    """/trades — List all open positions."""
    if not state['active_trades']:
        update.message.reply_text("No active trades.")
        return
    lines = ["*Active Positions:*\n"]
    for i, t in enumerate(state['active_trades'], 1):
        side = "LONG" if t['type'] == 'BULLISH' else "SHORT"
        lines.append(
            f"`{i}. {t['symbol']}` — {t['strategy']} — {side}\n"
            f"   Entry: `{t['entry']}` · SL: `{t['sl']}` · TP: `{t['tp']}`"
        )
    update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN_V2)

def history_command(update: Update, context: CallbackContext):
    """/history — Last 10 closed trades."""
    if not state['history']:
        update.message.reply_text("No closed trades yet.")
        return
    last10 = state['history'][-10:]
    lines  = ["*Last 10 Closed Trades:*\n"]
    for t in reversed(last10):
        icon = "TP" if t.get('result') == 'TP' else "SL"
        pnl  = t.get('pnl', 0)
        sign = "+" if pnl >= 0 else ""
        lines.append(
            f"`{icon}` {escape(t['symbol'])} \\[{t['strategy']}\\] "
            f"`{sign}{pnl:.0f} INR`"
        )
    update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN_V2)

def stats_command(update: Update, context: CallbackContext):
    """/stats — Overall win rate and strategy rankings."""
    if not state['history']:
        update.message.reply_text("No trade history yet. Stats will appear after your first closed trade.")
        return

    strategies = [
        "UNICORN", "SILVER_BULLET", "TURTLE_SOUP",
        "OTE", "ORDER_BLOCK", "BREAKER_BLOCK"
    ]
    rankings = []
    for s in strategies:
        trades = [t for t in state['history'] if t.get('strategy') == s]
        if not trades:
            continue
        wins = [t for t in trades if t.get('result') == 'TP']
        pnl  = sum(t.get('pnl', 0) for t in trades)
        wr   = int(len(wins) / len(trades) * 100)
        rankings.append((s, len(trades), wr, pnl))

    rankings.sort(key=lambda x: x[3], reverse=True)

    total   = len(state['history'])
    wins    = len([t for t in state['history'] if t.get('result') == 'TP'])
    wr_all  = int(wins / total * 100) if total else 0

    lines = [
        f"*Overall Stats:* {total} trades · {wr_all}% win rate\n",
        "*Strategy Rankings \\(by PNL\\):*"
    ]
    for rank, (s, n, wr, pnl) in enumerate(rankings, 1):
        sign = "+" if pnl >= 0 else ""
        lines.append(f"`{rank}. {s:<14}` {n}T · {wr}%WR · `{sign}{pnl:.0f}INR`")

    update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN_V2)

def balance_command(update: Update, context: CallbackContext):
    """/balance — Quick balance snapshot."""
    pnl  = state['balance_inr'] - state['initial_balance']
    sign = "+" if pnl >= 0 else ""
    update.message.reply_markdown_v2(
        f"*Balance:* `{state['balance_inr']:,.2f} INR`\n"
        f"*PNL:* `{sign}{pnl:.2f} INR`\n"
        f"*Open Trades:* `{len(state['active_trades'])} / {MAX_ACTIVE_TRADES}`"
    )

def watchlist_command(update: Update, context: CallbackContext):
    """/watchlist — Show all monitored pairs."""
    pairs = engine.get_watchlist() + state['custom_pairs']
    chunks = [pairs[i:i+5] for i in range(0, len(pairs), 5)]
    lines  = ["*Monitored Pairs:*\n"]
    for chunk in chunks:
        lines.append("  ".join(f"`{p}`" for p in chunk))
    if state['custom_pairs']:
        lines.append(f"\n_\\+ {len(state['custom_pairs'])} custom pair\\(s\\)_")
    update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN_V2)

def strategies_command(update: Update, context: CallbackContext):
    """/strategies — Describe all 6 active strategies."""
    msg = (
        "*Active Strategies:*\n\n"
        "`U UNICORN`       — Breaker Block \\+ FVG on displacement\n"
        "`S SILVER BULLET` — 5m FVG during London/NY killzone\n"
        "`T TURTLE SOUP`   — Stop hunt reversal after swing sweep\n"
        "`F OTE`           — Fibonacci 62\\-79% retracement entry\n"
        "`O ORDER BLOCK`   — Retest of last institutional candle zone\n"
        "`B BREAKER BLOCK` — Failed OB that flipped into support/resistance\n\n"
        "_All strategies use 1:2 RR · 1,000 INR fixed risk per trade_"
    )
    update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN_V2)

def addpair_command(update: Update, context: CallbackContext):
    """/addpair SYMBOL — Add a custom pair to the watchlist."""
    if not context.args:
        update.message.reply_text("Usage: /addpair DOGE/USDT")
        return
    pair = context.args[0].upper()
    if pair in engine.get_watchlist() or pair in state['custom_pairs']:
        update.message.reply_text(f"{pair} is already on the watchlist.")
        return
    state['custom_pairs'].append(pair)
    update.message.reply_markdown_v2(f"`{escape(pair)}` added to watchlist\\. Now scanning {25 + len(state['custom_pairs'])} pairs\\.")

def top_command(update: Update, context: CallbackContext):
    """/top — Best performing strategy by net PNL."""
    if not state['history']:
        update.message.reply_text("No history yet.")
        return
    strategies = ["UNICORN", "SILVER_BULLET", "TURTLE_SOUP", "OTE", "ORDER_BLOCK", "BREAKER_BLOCK"]
    best = max(strategies, key=lambda s: sum(
        t.get('pnl', 0) for t in state['history'] if t.get('strategy') == s
    ))
    trades = [t for t in state['history'] if t.get('strategy') == best]
    pnl    = sum(t.get('pnl', 0) for t in trades)
    wins   = len([t for t in trades if t.get('result') == 'TP'])
    wr     = int(wins / len(trades) * 100) if trades else 0
    sign   = "+" if pnl >= 0 else ""
    update.message.reply_markdown_v2(
        f"*Best Strategy:* `{best}`\n"
        f"Trades: `{len(trades)}` · WR: `{wr}%` · PNL: `{sign}{pnl:.0f} INR`"
    )

def pause_command(update: Update, context: CallbackContext):
    """/pause — Pause automated scanning."""
    state['paused'] = True
    update.message.reply_text("Auto scanner paused. Use /resume to restart.")

def resume_command(update: Update, context: CallbackContext):
    """/resume — Resume automated scanning."""
    state['paused'] = False
    update.message.reply_text("Auto scanner resumed. Scanning every 60 seconds.")

def reset_command(update: Update, context: CallbackContext):
    """/reset — Reset balance and clear all history."""
    state['balance_inr']   = INITIAL_BALANCE
    state['active_trades'] = []
    state['history']       = []
    state['sent_signals']  = {}
    update.message.reply_markdown_v2(
        f"Session reset\\. Balance restored to `{INITIAL_BALANCE:,.0f} INR`\\."
    )

# ─────────────────────────────────────────────────────────────────────────────
# INLINE BUTTON HANDLER
# ─────────────────────────────────────────────────────────────────────────────

def button_callback(update: Update, context: CallbackContext):
    """Handles 'Enter Trade' button from signal cards."""
    query = update.callback_query
    query.answer()
    data = query.data.split('|')

    if data[0] != 'entry':
        return

    _, symbol, strategy, side, entry, sl, tp = data
    entry, sl, tp = float(entry), float(sl), float(tp)

    if any(t['symbol'] == symbol and t['strategy'] == strategy for t in state['active_trades']):
        query.edit_message_reply_markup(reply_markup=None)
        query.message.reply_text(f"Already tracking {symbol} [{strategy}].")
        return

    if len(state['active_trades']) >= MAX_ACTIVE_TRADES:
        query.edit_message_reply_markup(reply_markup=None)
        query.message.reply_text(f"Limit reached: {MAX_ACTIVE_TRADES} active trades maximum.")
        return

    if state['balance_inr'] < RISK_PER_TRADE_INR:
        query.edit_message_reply_markup(reply_markup=None)
        query.message.reply_text("Insufficient balance.")
        return

    open_trade(symbol, strategy, side, entry, sl, tp)
    query.edit_message_reply_markup(reply_markup=None)
    query.message.reply_markdown_v2(
        f"*Trade Opened*\n"
        f"`{escape(symbol)}` \\[{strategy}\\] — {'LONG' if side == 'BULLISH' else 'SHORT'}\n"
        f"Entry: `{entry}` · SL: `{sl}` · TP: `{tp}`\n"
        f"Risk: `{RISK_PER_TRADE_INR:.0f} INR` · Balance: `{state['balance_inr']:,.2f} INR`"
    )

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN not set in .env")

    updater    = Updater(token)
    dispatcher = updater.dispatcher

    COMMANDS = [
        ("start",      start),
        ("signal",     signal_command),
        ("pnl",        pnl_command),
        ("trades",     trades_command),
        ("history",    history_command),
        ("stats",      stats_command),
        ("balance",    balance_command),
        ("watchlist",  watchlist_command),
        ("strategies", strategies_command),
        ("addpair",    addpair_command),
        ("top",        top_command),
        ("pause",      pause_command),
        ("resume",     resume_command),
        ("reset",      reset_command),
    ]

    for cmd, fn in COMMANDS:
        dispatcher.add_handler(CommandHandler(cmd, fn))
    dispatcher.add_handler(CallbackQueryHandler(button_callback))

    updater.start_polling()
    print("Bot is running. Send /start in Telegram.")
    updater.idle()

if __name__ == '__main__':
    main()
