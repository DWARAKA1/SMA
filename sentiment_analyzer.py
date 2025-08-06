import requests
import pandas as pd
from textblob import TextBlob
import yfinance as yf
from datetime import datetime, timedelta

class SentimentAnalyzer:
    def __init__(self, api_key=None):
        self.api_key = api_key
        
    def get_news_sentiment(self, symbol, days_back=7):
        """Get news sentiment for a stock symbol"""
        try:
            # Get news from yfinance
            ticker = yf.Ticker(symbol)
            news = ticker.news
            
            if not news:
                return {'sentiment': 0, 'confidence': 0}
            
            sentiments = []
            for article in news[:10]:  # Analyze last 10 articles
                title = article.get('title', '')
                summary = article.get('summary', '')
                text = f"{title} {summary}"
                
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity
                sentiments.append(sentiment)
            
            avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0
            confidence = 1 - (sum(abs(s - avg_sentiment) for s in sentiments) / len(sentiments)) if sentiments else 0
            
            return {
                'sentiment': avg_sentiment,
                'confidence': min(confidence, 1.0),
                'articles_analyzed': len(sentiments)
            }
            
        except Exception as e:
            print(f"Error getting sentiment for {symbol}: {e}")
            return {'sentiment': 0, 'confidence': 0}
    
    def get_social_sentiment(self, symbol):
        """Get social media sentiment (placeholder for Reddit/Twitter APIs)"""
        # This would integrate with Reddit/Twitter APIs
        # For now, return neutral sentiment
        return {'sentiment': 0, 'confidence': 0.5}
    
    def combine_sentiments(self, news_sentiment, social_sentiment):
        """Combine different sentiment sources"""
        news_weight = 0.7
        social_weight = 0.3
        
        combined_sentiment = (
            news_sentiment['sentiment'] * news_weight +
            social_sentiment['sentiment'] * social_weight
        )
        
        combined_confidence = (
            news_sentiment['confidence'] * news_weight +
            social_sentiment['confidence'] * social_weight
        )
        
        return {
            'sentiment': combined_sentiment,
            'confidence': combined_confidence
        }
    
    def get_market_sentiment(self, symbols):
        """Get overall market sentiment"""
        sentiments = []
        
        for symbol in symbols:
            news_sent = self.get_news_sentiment(symbol)
            social_sent = self.get_social_sentiment(symbol)
            combined = self.combine_sentiments(news_sent, social_sent)
            sentiments.append(combined['sentiment'])
        
        market_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0
        return market_sentiment