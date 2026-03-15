import ccxt

class OrderBookAnalyzer:
    def __init__(self, config):
        self.exchange = ccxt.bybit({'enableRateLimit': True})
        if config.BYBIT_TESTNET:
            self.exchange.set_sandbox_mode(True)
    
    def analyze(self, symbol: str, depth=20) -> Dict:
        ob = self.exchange.fetch_order_book(symbol, limit=depth)
        bids = sum([b[1] for b in ob['bids']])
        asks = sum([a[1] for a in ob['asks']])
        ratio = bids / asks if asks > 0 else 1
        return {
            'bid_volume': bids,
            'ask_volume': asks,
            'bid_ask_ratio': ratio,
            'spread': ob['asks'][0][0] - ob['bids'][0][0] if ob['asks'] and ob['bids'] else 0,
            'signal': 'BULLISH' if ratio > 1.2 else 'BEARISH' if ratio < 0.8 else 'NEUTRAL'
        }
