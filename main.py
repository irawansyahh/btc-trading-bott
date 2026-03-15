#!/usr/bin/env python3
"""
Crypto Scalping Bot - Main Entry Point
EMA + MACD + RSI Strategy | Bybit | Telegram Alerts
"""
import sys
import os
import logging

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.config import Config
from monitoring.daemon import TradingDaemon

# Setup logging
os.makedirs(Config.LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format=Config.LOG_FORMAT,
    datefmt=Config.LOG_DATE_FORMAT,
    handlers=[
        logging.FileHandler(os.path.join(Config.LOG_DIR, 'bot.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"❌ Config validation failed: {e}")
        sys.exit(1)
    
    config = Config()
    daemon = TradingDaemon(config)
    
    logger.info("=" * 50)
    logger.info("🤖 CRYPTO SCALPING BOT")
    logger.info("=" * 50)
    logger.info(f"Testnet: {config.BYBIT_TESTNET}")
    logger.info(f"Capital: ${config.INITIAL_CAPITAL}")
    logger.info(f"Symbols: {', '.join(['BTC/USDT', 'ETH/USDT', 'SOL/USDT'])}")
    logger.info("=" * 50)
    
    daemon.run()

if __name__ == '__main__':
    main()
