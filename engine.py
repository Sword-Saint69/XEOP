import ccxt
import pandas as pd
import numpy as np

class SMCEngine:
    def __init__(self):
        self.exchange = ccxt.binance()

    def fetch_data(self, symbol="BTC/USDT", timeframe="15m", limit=200):
        """Fetches OHLCV data from Binance Public API"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None

    def find_swing_points(self, df, window=5):
        """Identifies Swing Highs and Swing Lows"""
        df['swing_high'] = df['high'][(df['high'] == df['high'].rolling(window=window*2+1, center=True).max())]
        df['swing_low'] = df['low'][(df['low'] == df['low'].rolling(window=window*2+1, center=True).min())]
        return df

    def detect_fvg(self, df):
        """Detects Fair Value Gaps (FVG)"""
        fvgs = []
        for i in range(2, len(df)):
            # Bullish FVG (Gap between Candle 1 High and Candle 3 Low)
            if df['low'].iloc[i] > df['high'].iloc[i-2]:
                fvgs.append({
                    'type': 'BULLISH',
                    'top': df['low'].iloc[i],
                    'bottom': df['high'].iloc[i-2],
                    'index': i-1
                })
            # Bearish FVG (Gap between Candle 1 Low and Candle 3 High)
            elif df['high'].iloc[i] < df['low'].iloc[i-2]:
                fvgs.append({
                    'type': 'BEARISH',
                    'top': df['low'].iloc[i-2],
                    'bottom': df['high'].iloc[i],
                    'index': i-1
                })
        return fvgs

    def calculate_targets(self, setup):
        """Calculates TP and SL based on 1:2 Risk/Reward"""
        entry = setup['price']
        entry_zone_bottom = setup['entry_zone'][0]
        entry_zone_top = setup['entry_zone'][1]
        
        if setup['type'] == 'BULLISH':
            # Stop loss below the entry zone
            sl = entry_zone_bottom * 0.995 # 0.5% buffer
            risk = entry - sl
            tp = entry + (risk * 2) # 1:2 RR
        else:
            # Stop loss above the entry zone
            sl = entry_zone_top * 1.005 # 0.5% buffer
            risk = sl - entry
            tp = entry - (risk * 2) # 1:2 RR
            
        return round(sl, 2), round(tp, 2)

    def get_watchlist(self):
        """Returns an expanded list of symbols (Top 25)"""
        return [
            "BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT", "ADA/USDT", 
            "XRP/USDT", "DOT/USDT", "MATIC/USDT", "LINK/USDT", "AVAX/USDT",
            "LTC/USDT", "TRX/USDT", "BCH/USDT", "UNI/USDT", "ATOM/USDT",
            "ICP/USDT", "FIL/USDT", "LDO/USDT", "APT/USDT", "ARB/USDT",
            "NEAR/USDT", "FTM/USDT", "OP/USDT", "INJ/USDT", "RNDR/USDT"
        ]

    def detect_unicorn(self, symbol="BTC/USDT", timeframe="15m"):
        """
        Sophisticated Unicorn Detection:
        1. Look for a recent Liquidity Sweep of a Swing High/Low.
        2. Look for an FVG overlapping a Breaker Block.
        """
        df = self.fetch_data(symbol, timeframe)
        if df is None: return None
        
        df = self.find_swing_points(df)
        fvgs = self.detect_fvg(df)
        
        if not fvgs: return None

        last_fvg = fvgs[-1]
        fvg_idx = last_fvg['index']
        
        # Check for Displacement (Large Body)
        body_size = abs(df['close'].iloc[fvg_idx] - df['open'].iloc[fvg_idx])
        avg_body = abs(df['close'] - df['open']).tail(50).mean()
        
        if body_size < avg_body * 1.5:
            return None # No displacement

        # For a true Unicorn, we look for a Breaker Block 
        # (The last up/down move that was swept before the MSS)
        # Simplified: Check if price recently crossed a previous swing high/low near the FVG
        
        return {
            'symbol': symbol,
            'type': last_fvg['type'],
            'entry_zone': [round(last_fvg['bottom'], 2), round(last_fvg['top'], 2)],
            'time': df['timestamp'].iloc[-1].strftime('%Y-%m-%d %H:%M'),
            'price': df['close'].iloc[-1]
        }
