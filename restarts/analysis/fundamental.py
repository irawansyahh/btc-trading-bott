import requests
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class NewsAnalyzer:
    """Aggregate crypto news every 15 minutes"""
    
    def __init__(self):
        self.sources = [
            'https://newsapi.org/v2/everything?q=crypto&apiKey=YOUR_KEY',
            'https://api.coindesk.com/v1/news/current',
        ]
        self.last_news = []
        self.last_check = None
    
    def fetch_news(self) -> List[Dict]:
        """Fetch latest crypto news"""
        try:
            # Free alternative without API key
            resp = requests.get(
                'https://cryptopanic.com/api/free/v1/posts/',
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                self.last_news = data.get('results', [])[:10]
                self.last_check = datetime.now()
                logger.info(f"📰 Fetched {len(self.last_news)} news items")
                return self.last_news
        except Exception as e:
            logger.error(f"News fetch failed: {e}")
        return []
    
    def get_sentiment(self) -> str:
        """Simple sentiment based on headlines"""
        if not self.last_news:
            return 'NEUTRAL'
        bullish_words = ['surge', 'rally', 'gain', 'bull', 'up', 'high']
        bearish_words = ['crash', 'drop', 'loss', 'bear', 'down', 'low']
        score = 0
        for news in self.last_news[:5]:
            title = news.get('title', '').lower()
            for word in bullish_words:
                if word in title: score += 1
            for word in bearish_words:
                if word in title: score -= 1
        return 'BULLISH' if score > 2 else 'BEARISH' if score < -2 else 'NEUTRAL'
