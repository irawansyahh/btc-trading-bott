import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from core.state import StateManager
from config.config import Config
from monitoring.alerts import TelegramAlerter

logger = logging.getLogger(__name__)

class DailyReporter:
    def __init__(self, config: Config):
        self.config = config
        self.state = StateManager(config.STATE_FILE)
        self.alerter = TelegramAlerter(config)
        self.wib = ZoneInfo('Asia/Jakarta')
    
    def generate_report(self) -> str:
        state = self.state.get_status()
        trades = state.get('trades', [])
        
        # Calculate today's trades (WIB)
        today = datetime.now(self.wib).date()
        today_trades = [t for t in trades if 
            datetime.fromisoformat(t['time']).astimezone(self.wib).date() == today]
        
        total_pnl = sum(t['pnl'] for t in trades)
        today_pnl = sum(t['pnl'] for t in today_trades)
        wins = len([t for t in trades if t['pnl'] > 0])
        win_rate = (wins / len(trades) * 100) if trades else 0
        
        report = f"📊 <b>Daily Report</b> - {today.strftime('%d %b %Y')}

"
        report += f"💰 Capital: ${state.get('capital', 10):.2f}
"
        report += f"📈 Total PnL: ${total_pnl:+.2f}
"
        report += f"📉 Today PnL: ${today_pnl:+.2f}
"
        report += f"📊 Trades: {len(trades)} total, {len(today_trades)} today
"
        report += f"✅ Win Rate: {win_rate:.1f}%
"
        report += f"📦 Open Positions: {len(state.get('positions', []))}
"
        
        if today_trades:
            report += "
<b>Today's Trades:</b>
"
            for t in today_trades[-5:]:
                emoji = "✅" if t['pnl'] > 0 else "❌"
                report += f"{emoji} {t['symbol']} {t['side']}: ${t['pnl']:+.2f} ({t['reason']})
"
        
        return report
    
    def send_morning_report(self):
        """Send at 8 AM WIB daily"""
        now = datetime.now(self.wib)
        if now.hour == 8 and now.minute < 5:  # Send between 8:00-8:05
            report = self.generate_report()
            self.alerter.send_daily_report(report)
            logger.info("📊 Morning report sent")
