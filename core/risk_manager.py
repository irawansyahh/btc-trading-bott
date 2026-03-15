from typing import Optional, List, Dict
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Position:
    id: str
    side: str
    symbol: str
    entry_price: float
    size_usdt: float
    stop_loss: float
    take_profit: float
    opened_at: datetime
    unrealized_pnl: float = 0.0

class RiskManager:
    def __init__(self, config):
        self.initial_capital = config.INITIAL_CAPITAL
        self.max_positions = config.MAX_POSITIONS
        self.sl_pct = config.STOP_LOSS_PCT
        self.tp_pct = config.TAKE_PROFIT_PCT
        self.portfolio_stop_pct = config.PORTFOLIO_STOP_PCT
        self.auto_close_profit = config.AUTO_CLOSE_PROFIT
        self.positions: List[Position] = []
        self.total_pnl = 0.0
        self.trades_count = 0
        self.winning_trades = 0
    
    @property
    def current_capital(self) -> float:
        return self.initial_capital + self.total_pnl
    
    @property
    def portfolio_drawdown(self) -> float:
        if self.initial_capital <= 0:
            return 0
        return abs(min(0, self.total_pnl)) / self.initial_capital
    
    def can_open_position(self) -> bool:
        if len(self.positions) >= self.max_positions:
            return False
        if self.portfolio_drawdown >= self.portfolio_stop_pct:
            return False
        return True

        def open_position(self, side: str, symbol: str, price: float):
        if not self.can_open_position():
            return None
        size = min(self.current_capital / self.max_positions, 
                   self.current_capital * 0.5)
        if side == 'LONG':
            sl = price * (1 - self.sl_pct)
            tp = price * (1 + self.tp_pct)
        else:
            sl = price * (1 + self.sl_pct)
            tp = price * (1 - self.tp_pct)
        pos = Position(id=f"{symbol}_{datetime.now().strftime('%H%M%S')}",
            side=side, symbol=symbol, entry_price=price,
            size_usdt=size, stop_loss=sl, take_profit=tp,
            opened_at=datetime.now())
        self.positions.append(pos)
        return pos
    
    def update_pnl(self, symbol: str, price: float):
        for pos in self.positions:
            if pos.symbol == symbol:
                if pos.side == 'LONG':
                    pos.unrealized_pnl = (price - pos.entry_price) * (pos.size_usdt / pos.entry_price)
                else:
                    pos.unrealized_pnl = (pos.entry_price - price) * (pos.size_usdt / pos.entry_price)
    
    def check_exit(self, symbol: str, price: float) -> Optional[str]:
        for pos in self.positions:
            if pos.symbol != symbol: continue
            if pos.unrealized_pnl >= self.auto_close_profit:
                return 'AUTO_PROFIT'
            if pos.side == 'LONG':
                if price <= pos.stop_loss: return 'STOP_LOSS'
                if price >= pos.take_profit: return 'TAKE_PROFIT'
            else:
                if price >= pos.stop_loss: return 'STOP_LOSS'
                if price <= pos.take_profit: return 'TAKE_PROFIT'
        return None

    def close_position(self, pos_id: str, exit_price: float, reason: str) -> float:
        for i, pos in enumerate(self.positions):
            if pos.id == pos_id:
                if pos.side == 'LONG':
                    pnl = (exit_price - pos.entry_price) * (pos.size_usdt / pos.entry_price)
                else:
                    pnl = (pos.entry_price - exit_price) * (pos.size_usdt / pos.entry_price)
                self.total_pnl += pnl
                self.trades_count += 1
                if pnl > 0: self.winning_trades += 1
                self.positions.pop(i)
                return pnl
        return 0.0
    
    def get_status(self) -> Dict:
        return {
            'capital': round(self.current_capital, 2),
            'total_pnl': round(self.total_pnl, 2),
            'drawdown_pct': round(self.portfolio_drawdown * 100, 2),
            'open_positions': len(self.positions),
            'total_trades': self.trades_count,
            'win_rate': round(self.winning_trades / max(1, self.trades_count) * 100, 2)
        }
