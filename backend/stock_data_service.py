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
        Get current stock quote for a ticker with extended metrics
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
            
        Returns:
            Dict with current price, change, volume, and technical indicators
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
                volume = hist['Volume'].iloc[-1]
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
                volume = info.get('volume', 0)
            
            # Get 52-week range
            fifty_two_week_low = info.get('fiftyTwoWeekLow', 0)
            fifty_two_week_high = info.get('fiftyTwoWeekHigh', 0)
            
            return {
                'ticker': ticker.upper(),
                'current_price': float(current_price),
                'change': float(change),
                'percent_change': float(percent_change),
                'high': float(high_price),
                'low': float(low_price),
                'open': float(open_price),
                'previous_close': float(prev_close),
                'volume': int(volume),
                'avg_volume': int(info.get('averageVolume', 0)),
                'fifty_two_week_low': float(fifty_two_week_low),
                'fifty_two_week_high': float(fifty_two_week_high),
                'fifty_two_week_change_percent': float(info.get('52WeekChange', 0) * 100),
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            print(f"  ✗ Error fetching {ticker}: {str(e)[:50]}")
            return None
    
    def get_company_profile(self, ticker: str) -> Optional[Dict]:
        """
        Get comprehensive company profile and financial metrics
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dict with company details, valuation metrics, and financial health indicators
        """
        try:
            stock = yf.Ticker(ticker.upper())
            info = stock.info
            
            if not info:
                return None
            
            # Helper to safely format large numbers
            def format_large_num(num):
                if num is None or num == 0:
                    return "N/A"
                if num >= 1e12:
                    return f"${num/1e12:.2f}T"
                elif num >= 1e9:
                    return f"${num/1e9:.2f}B"
                elif num >= 1e6:
                    return f"${num/1e6:.2f}M"
                else:
                    return f"${num:,.0f}"
            
            market_cap = info.get('marketCap', 0)
            enterprise_value = info.get('enterpriseValue', 0)
            
            return {
                'ticker': ticker.upper(),
                'name': info.get('longName', info.get('shortName', 'Unknown')),
                'industry': info.get('industry', 'Unknown'),
                'sector': info.get('sector', 'Unknown'),
                'exchange': info.get('exchange', 'Unknown'),
                'country': info.get('country', 'Unknown'),
                'employees': info.get('fullTimeEmployees', 0),
                
                # Valuation metrics
                'market_cap': market_cap,
                'market_cap_formatted': format_large_num(market_cap),
                'enterprise_value': enterprise_value,
                'enterprise_value_formatted': format_large_num(enterprise_value),
                'pe_ratio': round(info.get('trailingPE', 0), 2) if info.get('trailingPE') else None,
                'forward_pe': round(info.get('forwardPE', 0), 2) if info.get('forwardPE') else None,
                'price_to_book': round(info.get('priceToBook', 0), 2) if info.get('priceToBook') else None,
                'price_to_sales': round(info.get('priceToSalesTrailing12Months', 0), 2) if info.get('priceToSalesTrailing12Months') else None,
                
                # Financial health
                'revenue': info.get('totalRevenue', 0),
                'revenue_formatted': format_large_num(info.get('totalRevenue', 0)),
                'profit_margin': round(info.get('profitMargins', 0) * 100, 2) if info.get('profitMargins') else None,
                'operating_margin': round(info.get('operatingMargins', 0) * 100, 2) if info.get('operatingMargins') else None,
                'roe': round(info.get('returnOnEquity', 0) * 100, 2) if info.get('returnOnEquity') else None,
                'roa': round(info.get('returnOnAssets', 0) * 100, 2) if info.get('returnOnAssets') else None,
                'debt_to_equity': round(info.get('debtToEquity', 0), 2) if info.get('debtToEquity') else None,
                'current_ratio': round(info.get('currentRatio', 0), 2) if info.get('currentRatio') else None,
                
                # Growth & Performance
                'revenue_growth': round(info.get('revenueGrowth', 0) * 100, 2) if info.get('revenueGrowth') else None,
                'earnings_growth': round(info.get('earningsGrowth', 0) * 100, 2) if info.get('earningsGrowth') else None,
                'beta': round(info.get('beta', 0), 2) if info.get('beta') else None,
                
                # Analyst metrics
                'analyst_rating': info.get('averageAnalystRating', 'N/A'),
                'target_price': round(info.get('targetMeanPrice', 0), 2) if info.get('targetMeanPrice') else None,
                'recommendation': info.get('recommendationKey', 'none').upper(),
            }
        
        except Exception:
            return None
    
    def get_stock_data_full(self, ticker: str) -> Dict:
        """
        Get comprehensive stock data: quote + profile (no news articles)
        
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
            'profile': None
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
