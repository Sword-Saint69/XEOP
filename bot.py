import os
import logging
import time
from telegram import Update, ParseMode, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackContext, CallbackQueryHandler
from dotenv import load_dotenv
from engine import SMCEngine

# Load environment variables
load_dotenv()

# Logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

engine = SMCEngine()

# Global State (In-memory for prototype)
state = {
    "balance_inr": 10000.0,
    "initial_balance": 10000.0,
    "active_trades": [], # List of dicts: {symbol, type, entry, sl, tp, qty_inr}
    "history": [],
    "sent_signals": {} # {symbol: last_signal_time}
}

def start(update: Update, context: CallbackContext) -> None:
    """Welcome message and start jobs."""
    chat_id = update.message.chat_id
    # Start jobs if not already running
    if 'pnl_job' not in context.chat_data:
        context.job_queue.run_repeating(send_pnl_report, interval=3600, first=10, context=chat_id)
        context.job_queue.run_repeating(monitor_trades, interval=60, first=5, context=chat_id)
        context.job_queue.run_repeating(auto_scan_signals, interval=60, first=2, context=chat_id)
        context.chat_data['pnl_job'] = True

    update.message.reply_markdown_v2(
        fr'🚀 *SMC Pro Bot Active\!*'
        f'\n\n💰 *Current Balance:* `{state["balance_inr"]:,.2f} INR`'
        '\n⏱ PNL reports will be sent every 1 hour\.'
        '\n\nCommands:'
        '\n/signal \- Scan for setups'
        '\n/pnl \- Current performance'
        '\n/trades \- View active trades'
    )

def signal_command(update: Update, context: CallbackContext) -> None:
    """Fetch and send a trading signal with Enter button."""
    update.message.reply_text("🔍 Scanning top 10 symbols...")
    symbols = engine.get_watchlist()
    found = False

    for symbol in symbols:
        setup = engine.detect_unicorn(symbol)
        if setup:
            found = True
            sl, tp = engine.calculate_targets(setup)
            
            # Save targets in metadata for the button callback
            callback_data = f"entry|{symbol}|{setup['type']}|{setup['price']}|{sl}|{tp}"
            keyboard = [[InlineKeyboardButton("✅ ENTER TRADE (1000 INR Risk)", callback_data=callback_data)]]
            reply_markup = InlineKeyboardMarkup(keyboard)

            msg = (
                f"🦄 *UNICORN ALERT: {setup['symbol']}*\n\n"
                f"🔹 *Type:* {setup['type']}\n"
                f"💵 *Price:* `{setup['price']}`\n"
                f"🛑 *SL:* `{sl}`\n"
                f"🎯 *TP:* `{tp}`\n\n"
                f"🚀 [TradingView](https://www.tradingview.com/chart/?symbol=BINANCE:{setup['symbol'].replace('/', '')})"
            )
            update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=reply_markup, disable_web_page_preview=True)
    
    if not found:
        update.message.reply_text("❌ No valid setups found currently.")

def auto_scan_signals(context: CallbackContext) -> None:
    """Automated background scanner."""
    chat_id = context.job.context
    symbols = engine.get_watchlist()

    for symbol in symbols:
        setup = engine.detect_unicorn(symbol)
        if setup:
            # Prevent duplicate signals for the same setup within 1 hour
            last_time = state['sent_signals'].get(symbol, 0)
            if time.time() - last_time < 3600:
                continue

            state['sent_signals'][symbol] = time.time()
            sl, tp = engine.calculate_targets(setup)
            
            callback_data = f"entry|{symbol}|{setup['type']}|{setup['price']}|{sl}|{tp}"
            keyboard = [[InlineKeyboardButton("✅ ENTER TRADE (1000 INR Risk)", callback_data=callback_data)]]
            reply_markup = InlineKeyboardMarkup(keyboard)

            msg = (
                f"🤖 *AUTO-SIGNAL: {setup['symbol']}*\n\n"
                f"🔹 *Type:* {setup['type']}\n"
                f"💵 *Price:* `{setup['price']}`\n"
                f"🛑 *SL:* `{sl}`\n"
                f"🎯 *TP:* `{tp}`\n\n"
                f"🚀 [TradingView](https://www.tradingview.com/chart/?symbol=BINANCE:{setup['symbol'].replace('/', '')})"
            )
            context.bot.send_message(chat_id, msg, parse_mode=ParseMode.MARKDOWN_V2, reply_markup=reply_markup, disable_web_page_preview=True)

def button_callback(update: Update, context: CallbackContext) -> None:
    """Handles 'Enter Trade' button clicks."""
    query = update.callback_query
    query.answer()
    
    data = query.data.split('|')
    if data[0] == "entry":
        symbol, side, entry, sl, tp = data[1], data[2], float(data[3]), float(data[4]), float(data[5])
        
        # Check if already in this trade
        if any(t['symbol'] == symbol for t in state['active_trades']):
            query.edit_message_text(f"⚠️ Already in a trade for {symbol}")
            return

        # 5 Active Trade Limit
        if len(state['active_trades']) >= 5:
            query.edit_message_text("❌ LIMIT REACHED: You can only have 5 active trades at once.")
            return

        risk_amount = 1000.0 # Standard risk per trade
        if state['balance_inr'] < risk_amount:
            query.edit_message_text("❌ Insufficient balance to enter trade.")
            return

        state['balance_inr'] -= risk_amount
        new_trade = {
            "symbol": symbol,
            "type": side,
            "entry": entry,
            "sl": sl,
            "tp": tp,
            "qty_inr": risk_amount,
            "time": time.time()
        }
        state['active_trades'].append(new_trade)
        
        query.edit_message_text(f"✅ *TRADE OPENED*\nSymbol: {symbol}\nEntry: {entry}\nSL: {sl}\nTP: {tp}")

def monitor_trades(context: CallbackContext) -> None:
    """Background task to check TP/SL."""
    chat_id = context.job.context
    to_remove = []

    for trade in state['active_trades']:
        # Fetch current price
        try:
            ticker = engine.exchange.fetch_ticker(trade['symbol'])
            current_price = ticker['last']
            
            hit_tp = (trade['type'] == 'BULLISH' and current_price >= trade['tp']) or \
                     (trade['type'] == 'BEARISH' and current_price <= trade['tp'])
            
            hit_sl = (trade['type'] == 'BULLISH' and current_price <= trade['sl']) or \
                     (trade['type'] == 'BEARISH' and current_price >= trade['sl'])

            if hit_tp:
                profit = trade['qty_inr'] * 2 # 1:2 RR means we make 200% of risk (simplified)
                state['balance_inr'] += (trade['qty_inr'] + profit)
                context.bot.send_message(chat_id, f"🎯 *TARGET HIT\!* \n{trade['symbol']} closed at `{current_price}`\. \nProfit: `+{profit:.2f} INR`")
                to_remove.append(trade)
            elif hit_sl:
                # We lose the risk amount (already deducted at entry)
                context.bot.send_message(chat_id, f"🛑 *STOP LOSS HIT\!* \n{trade['symbol']} closed at `{current_price}`\. \nLoss: `-{trade['qty_inr']:.2f} INR`")
                to_remove.append(trade)
                
        except Exception as e:
            logging.error(f"Error monitoring {trade['symbol']}: {e}")

    for t in to_remove:
        state['active_trades'].remove(t)
        state['history'].append(t)

def send_pnl_report(context: CallbackContext) -> None:
    """Hourly PNL summary."""
    chat_id = context.job.context
    total_pnl = state['balance_inr'] - state['initial_balance']
    pnl_percent = (total_pnl / state['initial_balance']) * 100
    
    text = (
        f"📊 *HOURLY PNL REPORT*\n\n"
        f"💰 *Current Balance:* `{state['balance_inr']:,.2f} INR`\n"
        f"📈 *Total PNL:* `{total_pnl:+.2f} INR` ({pnl_percent:+.2f}%)\n"
        f"💼 *Active Trades:* {len(state['active_trades'])}\n"
    )
    context.bot.send_message(chat_id, text, parse_mode=ParseMode.MARKDOWN_V2)

def pnl_command(update: Update, context: CallbackContext) -> None:
    """Manual PNL request."""
    send_pnl_report(context)

def trades_command(update: Update, context: CallbackContext) -> None:
    """List active trades."""
    if not state['active_trades']:
        update.message.reply_text("No active trades.")
        return
    
    msg = "*Active Trades:*\n"
    for t in state['active_trades']:
        msg += f"\n• {t['symbol']} ({t['type']}) | Entry: {t['entry']} | TP: {t['tp']}"
    update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN_V2)

def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    updater = Updater(token)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("signal", signal_command))
    dispatcher.add_handler(CommandHandler("pnl", pnl_command))
    dispatcher.add_handler(CommandHandler("trades", trades_command))
    dispatcher.add_handler(CallbackQueryHandler(button_callback))

    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
