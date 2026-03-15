import time
import logging
from datetime import datetime
from core.strategy import ScalpingStrategy
from core.risk_manager import RiskManager
from core.executor import BybitExecutor
from core.state import StateManager
from analysis.technical import TechnicalAnalyzer
from analysis.orderbook import OrderBookAnalyzer
from analysis.fundamental import NewsAnalyzer
from monitoring.alerts import TelegramAlerter
from config.config import Config

logger = logging.getLogger(__name__)

class TradingDaemon:
    def __init__(self, config: Config):
        self.config = config
        self.strategy = ScalpingStrategy(config)
        self.risk = RiskManager(config)
        self.executor = BybitExecutor(config)
        self.state = StateManager(config.STATE_FILE)
        self.tech = TechnicalAnalyzer(config)
        self.ob = OrderBookAnalyzer(config)
        self.news = NewsAnalyzer()
        self.alerter = TelegramAlerter(config)
        self.symbols = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT']
        self.last_heartbeat = time.time()
        self.last_news_check = time.time()
        self.running = True
    
    def heartbeat(self):
        if time.time() - self.last_heartbeat >= self.config.HEARTBEAT_INTERVAL:
            status = self.risk.get_status()
            logger.info(f"💓 HEARTBEAT | Capital: ${status['capital']} | PnL: ${status['total_pnl']} | Positions: {status['open_positions']}")
            self.state.set_heartbeat()
            self.last_heartbeat = time.time()
    
    def check_news(self):
        if time.time() - self.last_news_check >= self.config.NEWS_CHECK_INTERVAL:
            sentiment = self.news.get_sentiment()
            logger.info(f"📰 News Sentiment: {sentiment}")
            self.last_news_check = time.time()
            return sentiment
        return 'NEUTRAL'

    def check_and_close_positions(self):
        for pos in list(self.risk.positions):
            try:
                price = self.executor.get_price(pos.symbol)
                self.risk.update_pnl(pos.symbol, price)
                exit_reason = self.risk.check_exit(pos.symbol, price)
                if exit_reason:
                    exit_price = self.executor.close_position(pos.symbol, pos.side, pos.size_usdt / pos.entry_price)
                    if exit_price:
                        pnl = self.risk.close_position(pos.id, exit_price, exit_reason)
                        self.state.remove_position(pos.id)
                        self.state.add_trade({'symbol': pos.symbol, 'side': pos.side, 'pnl': pnl, 'reason': exit_reason, 'time': datetime.now().isoformat()})
                        self.alerter.alert_trade_closed(pos.symbol, pnl, exit_reason)
                        logger.info(f"💰 Closed {pos.symbol} | PnL: ${pnl:+.2f} | Reason: {exit_reason}")
            except Exception as e:
                logger.error(f"Error checking position: {e}")
    
    def check_new_entries(self):
        if self.config.is_weekend() and not self.config.ALLOW_WEEKEND_ENTRIES:
            return
        if not self.risk.can_open_position():
            return
        news_sentiment = self.check_news()
        for symbol in self.symbols:
            try:
                df = self.tech.fetch_ohlcv(symbol)
                ob_data = self.ob.analyze(symbol)
                signal = self.strategy.generate_signal(df)
                if signal and signal['confidence'] >= 60:
                    if news_sentiment != 'BEARISH' or signal['side'] == 'SHORT':
                        price = self.executor.get_price(symbol)
                        pos = self.risk.open_position(signal['side'], symbol, price)
                        if pos:
                            order = self.executor.open_market_order(symbol, signal['side'].lower(), pos.size_usdt)
                            if order:
                                self.state.update_position({'id': pos.id, 'symbol': symbol, 'side': signal['side']})
                                self.alerter.alert_trade_opened(signal['side'], symbol, price, pos.size_usdt)
                                logger.info(f"📦 Opened {signal['side']} {symbol} @ ${price:.2f}")
                                time.sleep(2)  # Rate limit
            except Exception as e:
                logger.error(f"Error checking {symbol}: {e}")

    def run(self):
        logger.info("🚀 Trading Daemon Starting...")
        logger.info(f"💰 Capital: ${self.risk.initial_capital}")
        logger.info(f"📊 Symbols: {', '.join(self.symbols)}")
        self.alerter.send("🚀 <b>Trading Bot Started</b>

Capital: $" + str(self.risk.initial_capital))
        
        try:
            while self.running:
                self.check_and_close_positions()
                self.check_new_entries()
                self.heartbeat()
                time.sleep(self.config.MONITOR_INTERVAL)
        except KeyboardInterrupt:
            logger.info("👋 Stopped by user")
        except Exception as e:
            logger.error(f"❌ Critical error: {e}")
            self.alerter.send(f"🚨 <b>BOT CRASHED</b>

Error: {e}")
            raise
        finally:
            self.state.save()
            logger.info("💾 State saved")
    
    def stop(self):
        self.running = False
