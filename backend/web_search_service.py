"""
Web Search Service
Uses Google Custom Search API to find real, current articles
"""

import os
import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()


class WebSearchService:
    """
    Search for news articles using Google Custom Search API
    """
    
    def __init__(self):
        self.api_key = os.getenv('GOOGLE_SEARCH_API_KEY', '')
        self.search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID', '')
        self.base_url = "https://www.googleapis.com/customsearch/v1"
    
    def search_news_articles(
        self, 
        query: str, 
        max_results: int = 10,
        days_back: int = 30,
        news_sites: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Search for news articles on a topic
        
        Args:
            query: Search query
            max_results: Maximum number of results (max 10 per request)
            days_back: Only articles from last N days
            news_sites: Optional list of news sites to restrict search to
            
        Returns:
            List of article dicts with title, url, source, published_date
        """
        if not self.api_key or not self.search_engine_id:
            print("WARNING: Google Search API not configured")
            print("Set GOOGLE_SEARCH_API_KEY and GOOGLE_SEARCH_ENGINE_ID in .env")
            return []
        
        # Build search query with news sites filter
        search_query = query
        if news_sites:
            site_filter = " OR ".join([f"site:{site}" for site in news_sites])
            search_query = f"{query} ({site_filter})"
        
        # Calculate date range
        date_from = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        params = {
            'key': self.api_key,
            'cx': self.search_engine_id,
            'q': search_query,
            'num': min(max_results, 10),
            'dateRestrict': f'd{days_back}',  # Last N days
            'sort': 'date',  # Most recent first
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            articles = []
            
            for item in data.get('items', []):
                # Extract source from URL
                url = item.get('link', '')
                source = self._extract_source(url)
                
                articles.append({
                    'title': item.get('title', 'Untitled'),
                    'url': url,
                    'source': source,
                    'published_date': item.get('snippet', '')[:100]  # Snippet as date proxy
                })
            
            return articles
        
        except requests.exceptions.RequestException as e:
            print(f"Error searching: {str(e)}")
            return []
    
    def _extract_source(self, url: str) -> str:
        """Extract source name from URL"""
        if 'nytimes.com' in url:
            return 'New York Times'
        elif 'wsj.com' in url:
            return 'Wall Street Journal'
        elif 'reuters.com' in url:
            return 'Reuters'
        elif 'apnews.com' in url:
            return 'Associated Press'
        elif 'cnn.com' in url:
            return 'CNN'
        elif 'bbc.com' in url or 'bbc.co.uk' in url:
            return 'BBC'
        elif 'foxnews.com' in url:
            return 'Fox News'
        elif 'bloomberg.com' in url:
            return 'Bloomberg'
        elif 'theguardian.com' in url:
            return 'The Guardian'
        elif 'washingtonpost.com' in url:
            return 'Washington Post'
        else:
            # Extract domain
            try:
                from urllib.parse import urlparse
                domain = urlparse(url).netloc
                return domain.replace('www.', '').replace('.com', '').title()
            except:
                return 'Unknown'


def search_articles(query: str, max_results: int = 10) -> List[Dict]:
    """
    Convenience function to search for articles
    
    Args:
        query: Search query
        max_results: Maximum number of results
        
    Returns:
        List of articles
    """
    # Major news outlets
    news_sites = [
        'nytimes.com', 'wsj.com', 'reuters.com', 'apnews.com',
        'cnn.com', 'bbc.com', 'foxnews.com', 'bloomberg.com',
        'washingtonpost.com', 'theguardian.com'
    ]
    
    service = WebSearchService()
    return service.search_news_articles(
        query=query,
        max_results=max_results,
        days_back=30,
        news_sites=news_sites
    )
