"""
Stock Data Service
Uses yfinance (Yahoo Finance) to fetch real-time stock data
Completely free, no API key required!
"""

import os
import yfinance as yf
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()


class StockDataService:
    """
    Fetch real-time stock data using yfinance (Yahoo Finance)
    """
    
    def __init__(self):
        pass  # No API key needed!
    
    def get_stock_quote(self, ticker: str) -> Optional[Dict]:
        """
        Get current stock quote for a ticker
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
            
        Returns:
            Dict with current price, change, percent change, etc.
        """
        try:
            stock = yf.Ticker(ticker.upper())
            info = stock.info
            
            # Check if we got valid data
            if not info or 'currentPrice' not in info:
                # Try getting from history
                hist = stock.history(period="1d")
                if hist.empty:
                    return None
                
                current_price = hist['Close'].iloc[-1]
                open_price = hist['Open'].iloc[-1]
                high_price = hist['High'].iloc[-1]
                low_price = hist['Low'].iloc[-1]
                prev_close = info.get('previousClose', open_price)
                
                change = current_price - prev_close
                percent_change = (change / prev_close * 100) if prev_close else 0
            else:
                current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
                prev_close = info.get('previousClose', 0)
                change = current_price - prev_close
                percent_change = (change / prev_close * 100) if prev_close else 0
                high_price = info.get('dayHigh', 0)
                low_price = info.get('dayLow', 0)
                open_price = info.get('open', 0)
            
            return {
                'ticker': ticker.upper(),
                'current_price': float(current_price),
                'change': float(change),
                'percent_change': float(percent_change),
                'high': float(high_price),
                'low': float(low_price),
                'open': float(open_price),
                'previous_close': float(prev_close),
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            print(f"  ✗ Error fetching {ticker}: {str(e)[:50]}")
            return None
    
    def get_company_profile(self, ticker: str) -> Optional[Dict]:
        """
        Get company profile information
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dict with company name, industry, market cap, etc.
        """
        try:
            stock = yf.Ticker(ticker.upper())
            info = stock.info
            
            if not info:
                return None
            
            return {
                'ticker': ticker.upper(),
                'name': info.get('longName', info.get('shortName', 'Unknown')),
                'industry': info.get('industry', 'Unknown'),
                'sector': info.get('sector', 'Unknown'),
                'market_cap': info.get('marketCap', 0),
                'exchange': info.get('exchange', 'Unknown'),
                'country': info.get('country', 'Unknown'),
                'currency': info.get('currency', 'USD'),
                'website': info.get('website', ''),
                'description': info.get('longBusinessSummary', '')[:200]  # First 200 chars
            }
        
        except Exception:
            return None
    
    def get_stock_news(self, ticker: str, limit: int = 5) -> List[Dict]:
        """
        Get recent news for a stock
        
        Args:
            ticker: Stock ticker symbol
            limit: Number of news items to return
            
        Returns:
            List of news articles
        """
        try:
            stock = yf.Ticker(ticker.upper())
            news = stock.news
            
            if not news:
                return []
            
            # Return limited number of articles
            articles = []
            for item in news[:limit]:
                articles.append({
                    'headline': item.get('title', ''),
                    'summary': item.get('summary', '')[:200],  # First 200 chars
                    'source': item.get('publisher', ''),
                    'url': item.get('link', ''),
                    'datetime': datetime.fromtimestamp(item.get('providerPublishTime', 0)).isoformat()
                })
            
            return articles
        
        except Exception:
            return []
    
    def get_stock_data_full(self, ticker: str) -> Dict:
        """
        Get comprehensive stock data: quote + profile + news
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dict with all stock information
        """
        print(f"  Fetching data for {ticker}...")
        
        result = {
            'ticker': ticker.upper(),
            'success': False,
            'quote': None,
            'profile': None,
            'news': []
        }
        
        # Get quote
        quote = self.get_stock_quote(ticker)
        if quote:
            result['quote'] = quote
            result['success'] = True
            print(f"    ✓ Quote: ${quote['current_price']:.2f} ({quote['percent_change']:+.2f}%)")
        else:
            print(f"    ✗ Could not fetch quote")
            return result
        
        # Get profile
        profile = self.get_company_profile(ticker)
        if profile:
            result['profile'] = profile
            print(f"    ✓ Profile: {profile['name']}")
        
        # Get news
        news = self.get_stock_news(ticker, limit=3)
        if news:
            result['news'] = news
            print(f"    ✓ News: {len(news)} articles")
        
        return result
    
    def get_multiple_stocks(self, tickers: List[str]) -> List[Dict]:
        """
        Get data for multiple stocks
        
        Args:
            tickers: List of ticker symbols
            
        Returns:
            List of stock data dicts
        """
        results = []
        
        for ticker in tickers:
            data = self.get_stock_data_full(ticker)
            results.append(data)
        
        return results


def get_stock_data(ticker: str) -> Dict:
    """
    Convenience function to get stock data
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Stock data dict
    """
    service = StockDataService()
    return service.get_stock_data_full(ticker)


def get_multiple_stock_data(tickers: List[str]) -> List[Dict]:
    """
    Convenience function to get multiple stock data
    
    Args:
        tickers: List of ticker symbols
        
    Returns:
        List of stock data dicts
    """
    service = StockDataService()
    return service.get_multiple_stocks(tickers)
