import ccxt
import logging
from typing import Optional, Dict
from config.config import Config

logger = logging.getLogger(__name__)

class BybitExecutor:
    def __init__(self, config: Config):
        self.config = config
        self.exchange = ccxt.bybit({
            'apiKey': config.BYBIT_API_KEY,
            'secret': config.BYBIT_API_SECRET,
            'enableRateLimit': True,
            'options': {'defaultType': 'linear'}  # Perpetual futures
        })
        if config.BYBIT_TESTNET:
            self.exchange.set_sandbox_mode(True)
            logger.info("🧪 Using Bybit TESTNET")
        else:
            logger.info("💰 Using Bybit MAINNET")
    
    def get_balance(self) -> Dict:
        balance = self.exchange.fetch_balance()
        usdt = balance['total'].get('USDT', 0)
        return {'usdt': usdt, 'available': balance['free'].get('USDT', 0)}
    
    def get_price(self, symbol: str) -> float:
        ticker = self.exchange.fetch_ticker(symbol)
        return ticker['last']
    
    def open_market_order(self, symbol: str, side: str, size_usdt: float) -> Optional[Dict]:
        """Open market position with size in USDT"""
        try:
            price = self.get_price(symbol)
            qty = size_usdt / price  # Convert USDT to coin qty
            
            order = self.exchange.create_order(
                symbol=symbol,
                type='market',
                side=side.lower(),
                amount=qty
            )
            logger.info(f"📦 Opened {side} {symbol} @ ${price:.2f}")
            return {'order_id': order['id'], 'price': price, 'qty': qty}
        except Exception as e:
            logger.error(f"❌ Order failed: {e}")
            return None
    
    def close_position(self, symbol: str, side: str, qty: float) -> Optional[float]:
        """Close position, return exit price"""
        try:
            close_side = 'sell' if side == 'LONG' else 'buy'
            order = self.exchange.create_order(
                symbol=symbol,
                type='market',
                side=close_side,
                amount=qty
            )
            price = order['average'] or order['price']
            logger.info(f"💰 Closed {symbol} @ ${price:.2f}")
            return price
        except Exception as e:
            logger.error(f"❌ Close failed: {e}")
            return None
    
    def get_open_positions(self) -> List[Dict]:
        return self.exchange.fetch_positions()
