import pandas as pd
import ccxt

class TechnicalAnalyzer:
    def __init__(self, config):
        self.exchange = ccxt.bybit({'enableRateLimit': True})
        if config.BYBIT_TESTNET:
            self.exchange.set_sandbox_mode(True)
    
    def fetch_ohlcv(self, symbol: str, timeframe='5m', limit=100) -> pd.DataFrame:
        candles = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(candles, columns=['ts','open','high','low','close','vol'])
        df['ts'] = pd.to_datetime(df['ts'], unit='ms')
        df.set_index('ts', inplace=True)
        return df
    
    def get_support_resistance(self, df: pd.DataFrame, lookback=20) -> Dict:
        high = df['high'].rolling(lookback).max().iloc[-1]
        low = df['low'].rolling(lookback).min().iloc[-1]
        return {'resistance': high, 'support': low}
    
    def get_volume_profile(self, df: pd.DataFrame) -> Dict:
        avg_vol = df['vol'].mean()
        curr_vol = df['vol'].iloc[-1]
        return {'avg_volume': avg_vol, 'current_volume': curr_vol, 
                'volume_ratio': curr_vol / avg_vol if avg_vol > 0 else 1}
