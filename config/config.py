import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv('config/secrets.env')

class Config:
    # ===== TRADING PARAMETERS =====
    INITIAL_CAPITAL = 10.0  # USDT
    MAX_POSITIONS = 3
    STOP_LOSS_PCT = 0.15  # -15%
    TAKE_PROFIT_PCT = 0.30  # +30%
    PORTFOLIO_STOP_PCT = 0.30  # -30% total
    AUTO_CLOSE_PROFIT = 5.0  # USDT
    
    # ===== STRATEGY =====
    EMA_FAST = 9
    EMA_SLOW = 21
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    
    # ===== TIMING =====
    MONITOR_INTERVAL = 15  # seconds (10-30 range)
    POSITION_CHECK_INTERVAL = 10  # seconds
    HEARTBEAT_INTERVAL = 300  # 5 minutes
    NEWS_CHECK_INTERVAL = 900  # 15 minutes
    TIMEZONE = 'Asia/Jakarta'  # WIB UTC+7
    
    # ===== WEEKEND PROTECTION =====
    ALLOW_WEEKEND_ENTRIES = False
    
    # ===== BYBIT =====
    BYBIT_TESTNET = True  # Start on testnet!
    BYBIT_API_KEY = os.getenv('BYBIT_API_KEY', '')
    BYBIT_API_SECRET = os.getenv('BYBIT_API_SECRET', '')
    
    # ===== TELEGRAM =====
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '1073536097')
    
    # ===== PATHS =====
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    STATE_FILE = os.path.join(BASE_DIR, 'state.json')
    JOURNAL_FILE = os.path.join(BASE_DIR, 'journal', 'trading.md')
    LOG_DIR = os.path.join(BASE_DIR, 'logs')
    
    # ===== LOGGING =====
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s | %(levelname)-8s | %(message)s'
    LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S WIB'
    
    @classmethod
    def is_weekend(cls) -> bool:
        return datetime.now().weekday() >= 5  # Sat=5, Sun=6
    
    @classmethod
    def validate(cls):
        """Validate critical config"""
        if not cls.BYBIT_API_KEY or not cls.BYBIT_API_SECRET:
            raise ValueError("Missing Bybit API credentials")
        if cls.INITIAL_CAPITAL < 10:
            raise ValueError("Minimum capital is $10 USDT")
        print("✅ Configuration validated")