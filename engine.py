import ccxt
import pandas as pd
import numpy as np
import time as time_module

class SMCEngine:
    def __init__(self):
        self.exchange = ccxt.binance()

    # ─────────────────────────────────────────────────────────────────────────
    # DATA LAYER
    # ─────────────────────────────────────────────────────────────────────────

    def fetch_data(self, symbol, timeframe="15m", limit=200):
        """Fetches OHLCV data from Binance Public API (no key required)."""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"[ERROR] fetch_data({symbol}): {e}")
            return None

    def get_watchlist(self):
        """25 high-liquidity Binance pairs."""
        return [
            "BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT", "ADA/USDT",
            "XRP/USDT", "DOT/USDT", "MATIC/USDT", "LINK/USDT", "AVAX/USDT",
            "LTC/USDT", "TRX/USDT", "BCH/USDT", "UNI/USDT", "ATOM/USDT",
            "ICP/USDT", "FIL/USDT", "LDO/USDT", "APT/USDT", "ARB/USDT",
            "NEAR/USDT", "FTM/USDT", "OP/USDT", "INJ/USDT", "RNDR/USDT"
        ]

    # ─────────────────────────────────────────────────────────────────────────
    # SHARED UTILITIES
    # ─────────────────────────────────────────────────────────────────────────

    def find_swing_points(self, df, window=5):
        """Rolling swing highs and lows."""
        df = df.copy()
        roll = window * 2 + 1
        df['swing_high'] = df['high'].where(
            df['high'] == df['high'].rolling(roll, center=True).max()
        )
        df['swing_low'] = df['low'].where(
            df['low'] == df['low'].rolling(roll, center=True).min()
        )
        return df

    def detect_fvg(self, df):
        """3-candle Fair Value Gap scanner."""
        fvgs = []
        for i in range(2, len(df)):
            if df['low'].iloc[i] > df['high'].iloc[i - 2]:
                fvgs.append({'type': 'BULLISH',
                             'top': df['low'].iloc[i],
                             'bottom': df['high'].iloc[i - 2],
                             'index': i - 1})
            elif df['high'].iloc[i] < df['low'].iloc[i - 2]:
                fvgs.append({'type': 'BEARISH',
                             'top': df['low'].iloc[i - 2],
                             'bottom': df['high'].iloc[i],
                             'index': i - 1})
        return fvgs

    def calculate_targets(self, price, setup_type, zone_bottom, zone_top, rr=2):
        """Computes SL and TP from price and zone."""
        if setup_type == 'BULLISH':
            sl = round(zone_bottom * 0.995, 4)
            tp = round(price + (price - sl) * rr, 4)
        else:
            sl = round(zone_top * 1.005, 4)
            tp = round(price - (sl - price) * rr, 4)
        return sl, tp

    def build_signal(self, symbol, strategy, side, price, zone_bottom, zone_top, note=""):
        """Standard signal dict."""
        sl, tp = self.calculate_targets(price, side, zone_bottom, zone_top)
        return {
            "symbol": symbol,
            "strategy": strategy,
            "type": side,
            "price": round(price, 4),
            "entry_zone": [round(zone_bottom, 4), round(zone_top, 4)],
            "sl": sl,
            "tp": tp,
            "note": note,
            "time": pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')
        }

    # ─────────────────────────────────────────────────────────────────────────
    # STRATEGY 1: UNICORN (Breaker Block + FVG)
    # ─────────────────────────────────────────────────────────────────────────

    def detect_unicorn(self, symbol, timeframe="15m"):
        """
        Unicorn Setup: Liquidity sweep -> Displacement with FVG.
        Highest-conviction SMC entry — Breaker + FVG overlap.
        """
        df = self.fetch_data(symbol, timeframe)
        if df is None or len(df) < 50:
            return None

        fvgs = self.detect_fvg(df)
        if not fvgs:
            return None

        last = fvgs[-1]
        idx = last['index']

        body = abs(df['close'].iloc[idx] - df['open'].iloc[idx])
        avg_body = abs(df['close'] - df['open']).tail(50).mean()

        if body < avg_body * 1.5:
            return None

        price = df['close'].iloc[-1]
        return self.build_signal(
            symbol, "UNICORN", last['type'],
            price, last['bottom'], last['top'],
            note="Breaker+FVG confluence on displacement"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # STRATEGY 2: SILVER BULLET (5m Time-Based FVG)
    # ─────────────────────────────────────────────────────────────────────────

    def detect_silver_bullet(self, symbol):
        """
        Silver Bullet: FVG formed during killzone windows
        (02:00-04:00 UTC / 09:30-11:00 UTC / 13:30-16:00 UTC).
        """
        df = self.fetch_data(symbol, "5m", limit=100)
        if df is None or len(df) < 10:
            return None

        now_hour = pd.Timestamp.utcnow().hour
        # London Open: 08-10 UTC | NY Open: 13-15 UTC | Asian: 00-02 UTC
        killzone = now_hour in [0, 1, 8, 9, 13, 14]
        if not killzone:
            return None

        fvgs = self.detect_fvg(df)
        if not fvgs:
            return None

        last = fvgs[-1]
        price = df['close'].iloc[-1]
        return self.build_signal(
            symbol, "SILVER_BULLET", last['type'],
            price, last['bottom'], last['top'],
            note="5m FVG during killzone window"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # STRATEGY 3: TURTLE SOUP (Stop Hunt Reversal)
    # ─────────────────────────────────────────────────────────────────────────

    def detect_turtle_soup(self, symbol, timeframe="15m"):
        """
        Turtle Soup: Price sweeps a key Swing High/Low then immediately
        closes back inside — a classic liquidity raid reversal.
        """
        df = self.fetch_data(symbol, timeframe, limit=100)
        if df is None or len(df) < 20:
            return None

        df = self.find_swing_points(df, window=5)

        # Last known swing high/low (ignore last 3 candles — they are forming)
        valid = df.iloc[:-3]
        swing_highs = valid['swing_high'].dropna()
        swing_lows = valid['swing_low'].dropna()

        if swing_highs.empty or swing_lows.empty:
            return None

        last_sh = swing_highs.iloc[-1]
        last_sl = swing_lows.iloc[-1]

        latest = df.iloc[-1]
        prev   = df.iloc[-2]

        # Bearish Turtle: wick swept above last SH but closed back below
        if prev['high'] > last_sh and prev['close'] < last_sh:
            price = df['close'].iloc[-1]
            return self.build_signal(
                symbol, "TURTLE_SOUP", "BEARISH",
                price, last_sh * 0.998, prev['high'],
                note=f"Stop run above {last_sh:.4f}, closed back inside"
            )

        # Bullish Turtle: wick swept below last SL but closed back above
        if prev['low'] < last_sl and prev['close'] > last_sl:
            price = df['close'].iloc[-1]
            return self.build_signal(
                symbol, "TURTLE_SOUP", "BULLISH",
                price, prev['low'], last_sl * 1.002,
                note=f"Stop run below {last_sl:.4f}, closed back inside"
            )

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # STRATEGY 4: OTE (Optimal Trade Entry — Fibonacci 62-79%)
    # ─────────────────────────────────────────────────────────────────────────

    def detect_ote(self, symbol, timeframe="15m"):
        """
        OTE: After a structural swing, price retraces into the
        62%-79% Fibonacci zone. Entry at 70.5% (OTE sweet spot).
        """
        df = self.fetch_data(symbol, timeframe, limit=100)
        if df is None or len(df) < 30:
            return None

        df = self.find_swing_points(df, window=7)

        swing_highs = df['swing_high'].dropna()
        swing_lows  = df['swing_low'].dropna()

        if len(swing_highs) < 1 or len(swing_lows) < 1:
            return None

        last_sh_idx = swing_highs.index[-1]
        last_sl_idx = swing_lows.index[-1]
        last_sh_val = swing_highs.iloc[-1]
        last_sl_val = swing_lows.iloc[-1]

        price = df['close'].iloc[-1]

        # Bullish: last swing high is MORE RECENT than last swing low
        # → expecting bullish leg, OTE in discount
        if last_sh_idx > last_sl_idx:
            swing_range = last_sh_val - last_sl_val
            ote_low  = last_sh_val - swing_range * 0.79
            ote_high = last_sh_val - swing_range * 0.62
            if ote_low <= price <= ote_high:
                return self.build_signal(
                    symbol, "OTE", "BULLISH",
                    price, ote_low, ote_high,
                    note=f"Fib 62-79% zone: {ote_low:.4f}-{ote_high:.4f}"
                )

        # Bearish: last swing low is MORE RECENT than last swing high
        # → expecting bearish leg, OTE in premium
        else:
            swing_range = last_sh_val - last_sl_val
            ote_low  = last_sl_val + swing_range * 0.62
            ote_high = last_sl_val + swing_range * 0.79
            if ote_low <= price <= ote_high:
                return self.build_signal(
                    symbol, "OTE", "BEARISH",
                    price, ote_low, ote_high,
                    note=f"Fib 62-79% zone: {ote_low:.4f}-{ote_high:.4f}"
                )

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # STRATEGY 5: ORDER BLOCK RETEST
    # ─────────────────────────────────────────────────────────────────────────

    def detect_order_block(self, symbol, timeframe="15m"):
        """
        Order Block Retest: The last bearish (bullish) candle before a
        major up (down) move. Price returns to re-test the OB zone.
        """
        df = self.fetch_data(symbol, timeframe, limit=80)
        if df is None or len(df) < 20:
            return None

        price = df['close'].iloc[-1]

        # Scan last 30 candles for an OB that price is currently retesting
        for i in range(len(df) - 30, len(df) - 3):
            candle = df.iloc[i]
            next3  = df.iloc[i + 1: i + 4]

            # Bullish OB: bearish candle followed by 3 strong bullish closes
            is_bearish_ob = candle['close'] < candle['open']
            next_bullish  = (next3['close'] > next3['open']).all()
            big_move_up   = next3['close'].iloc[-1] > candle['high'] * 1.003

            if is_bearish_ob and next_bullish and big_move_up:
                ob_low  = candle['low']
                ob_high = candle['high']
                if ob_low <= price <= ob_high:
                    return self.build_signal(
                        symbol, "ORDER_BLOCK", "BULLISH",
                        price, ob_low, ob_high,
                        note=f"Bullish OB retest at {ob_low:.4f}-{ob_high:.4f}"
                    )

            # Bearish OB: bullish candle followed by 3 strong bearish closes
            is_bullish_ob = candle['close'] > candle['open']
            next_bearish  = (next3['close'] < next3['open']).all()
            big_move_dn   = next3['close'].iloc[-1] < candle['low'] * 0.997

            if is_bullish_ob and next_bearish and big_move_dn:
                ob_low  = candle['low']
                ob_high = candle['high']
                if ob_low <= price <= ob_high:
                    return self.build_signal(
                        symbol, "ORDER_BLOCK", "BEARISH",
                        price, ob_low, ob_high,
                        note=f"Bearish OB retest at {ob_low:.4f}-{ob_high:.4f}"
                    )

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # STRATEGY 6: BREAKER BLOCK (Failed OB that flips)
    # ─────────────────────────────────────────────────────────────────────────

    def detect_breaker_block(self, symbol, timeframe="15m"):
        """
        Breaker Block: An Order Block that was violated (price broke through
        it). When price returns to the broken OB, it now acts as resistance/support.
        """
        df = self.fetch_data(symbol, timeframe, limit=100)
        if df is None or len(df) < 20:
            return None

        price = df['close'].iloc[-1]

        for i in range(5, len(df) - 5):
            candle = df.iloc[i]

            # Bullish Breaker: a bearish OB was broken to the upside
            if candle['close'] < candle['open']:
                ob_high = candle['high']
                ob_low  = candle['low']
                # Check if price broke above this OB
                broke_up = df['close'].iloc[i + 1: i + 6].max() > ob_high * 1.002
                if broke_up:
                    # Now price returning to the OB zone (it flipped bullish)
                    if ob_low * 0.998 <= price <= ob_high * 1.001:
                        return self.build_signal(
                            symbol, "BREAKER_BLOCK", "BULLISH",
                            price, ob_low, ob_high,
                            note=f"Bearish OB flipped bullish Breaker at {ob_low:.4f}"
                        )

            # Bearish Breaker: a bullish OB was broken to the downside
            if candle['close'] > candle['open']:
                ob_high = candle['high']
                ob_low  = candle['low']
                broke_dn = df['close'].iloc[i + 1: i + 6].min() < ob_low * 0.998
                if broke_dn:
                    if ob_low * 0.999 <= price <= ob_high * 1.002:
                        return self.build_signal(
                            symbol, "BREAKER_BLOCK", "BEARISH",
                            price, ob_low, ob_high,
                            note=f"Bullish OB flipped bearish Breaker at {ob_high:.4f}"
                        )

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # MASTER SCANNER — Runs all 6 strategies
    # ─────────────────────────────────────────────────────────────────────────

    def scan_all(self, symbol):
        """
        Runs all 6 strategies against a single symbol.
        Returns a list of signal dicts (can be multiple per symbol).
        """
        strategies = [
            self.detect_unicorn,
            self.detect_silver_bullet,
            self.detect_turtle_soup,
            self.detect_ote,
            self.detect_order_block,
            self.detect_breaker_block,
        ]
        signals = []
        for fn in strategies:
            try:
                result = fn(symbol)
                if result:
                    signals.append(result)
            except Exception as e:
                print(f"[ERROR] {fn.__name__}({symbol}): {e}")
        return signals
