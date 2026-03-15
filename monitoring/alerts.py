import requests
import logging
from config.config import Config

logger = logging.getLogger(__name__)

class TelegramAlerter:
    def __init__(self, config: Config):
        self.token = config.TELEGRAM_BOT_TOKEN
        self.chat_id = config.TELEGRAM_CHAT_ID
        self.enabled = bool(self.token)
    
    def send(self, message: str, parse_mode='HTML'):
        if not self.enabled:
            logger.info(f"📱 [TELEGRAM] {message}")
            return
        try:
            url = f"https://api.telegram.org/bot{self.token}/sendMessage"
            data = {'chat_id': self.chat_id, 'text': message, 'parse_mode': parse_mode}
            requests.post(url, json=data, timeout=10)
            logger.info("✅ Alert sent to Telegram")
        except Exception as e:
            logger.error(f"❌ Telegram alert failed: {e}")
    
    def alert_trade_opened(self, side: str, symbol: str, price: float, size: float):
        msg = f"📦 <b>NEW POSITION</b>

"
        msg += f"Side: {side}
Symbol: {symbol}
"
        msg += f"Entry: ${price:.2f}
Size: ${size:.2f} USDT"
        self.send(msg)
    
    def alert_trade_closed(self, symbol: str, pnl: float, reason: str):
        emoji = "✅" if pnl > 0 else "❌"
        msg = f"{emoji} <b>POSITION CLOSED</b>

"
        msg += f"Symbol: {symbol}
PnL: ${pnl:+.2f}
Reason: {reason}"
        self.send(msg)
    
    def alert_portfolio_stop(self, drawdown: float):
        msg = f"🚨 <b>PORTFOLIO STOP TRIGGERED</b>

"
        msg += f"Drawdown: {drawdown:.2f}%
Trading halted!"
        self.send(msg)
    
    def send_daily_report(self, report: str):
        msg = f"📊 <b>DAILY TRADING REPORT</b>

{report}"
        self.send(msg)
