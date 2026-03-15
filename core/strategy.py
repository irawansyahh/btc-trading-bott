import pandas as pd
import numpy as np
from typing import Optional, Dict

class ScalpingStrategy:
    def __init__(self, config):
        self.ema_fast = config.EMA_FAST
        self.ema_slow = config.EMA_SLOW
        self.macd_fast = config.MACD_FAST
        self.macd_slow = config.MACD_SLOW
        self.macd_signal = config.MACD_SIGNAL
        self.rsi_period = config.RSI_PERIOD
        self.rsi_overbought = config.RSI_OVERBOUGHT
        self.rsi_oversold = config.RSI_OVERSOLD
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        df['ema_fast'] = df['close'].ewm(span=self.ema_fast, adjust=False).mean()
        df['ema_slow'] = df['close'].ewm(span=self.ema_slow, adjust=False).mean()
        exp1 = df['close'].ewm(span=self.macd_fast, adjust=False).mean()
        exp2 = df['close'].ewm(span=self.macd_slow, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=self.macd_signal, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        df['rsi'] = 100 - (100 / (1 + gain/loss))
        return df
    
    def analyze_trend(self, df: pd.DataFrame) -> str:
        if len(df) < self.ema_slow:
            return 'NEUTRAL'
        last = df.iloc[-1]
        if last['ema_fast'] > last['ema_slow']:
            return 'BULLISH'
        elif last['ema_fast'] < last['ema_slow']:
            return 'BEARISH'
        return 'NEUTRAL'

        def generate_signal(self, df: pd.DataFrame) -> Optional[Dict]:
        if len(df) < self.macd_slow:
            return None
        
        df = self.calculate_indicators(df)
        last, prev = df.iloc[-1], df.iloc[-2]
        trend = self.analyze_trend(df)
        
        # LONG scoring
        long_score = 0
        if trend == 'BULLISH': long_score += 30
        if last['macd_hist'] > 0 and prev['macd_hist'] <= 0: long_score += 25
        if last['rsi'] < self.rsi_oversold: long_score += 25
        elif last['rsi'] < 50: long_score += 10
        
        # SHORT scoring
        short_score = 0
        if trend == 'BEARISH': short_score += 30
        if last['macd_hist'] < 0 and prev['macd_hist'] >= 0: short_score += 25
        if last['rsi'] > self.rsi_overbought: short_score += 25
        elif last['rsi'] > 50: short_score += 10
        
        if long_score >= 60:
            return {'side': 'LONG', 'confidence': long_score}
        elif short_score >= 60:
            return {'side': 'SHORT', 'confidence': short_score}
        return None
