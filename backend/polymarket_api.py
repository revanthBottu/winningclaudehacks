"""
Polymarket API Service (Python Backend)
Fetches real market data from Polymarket using their public APIs
"""

import requests
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PolymarketAPI:
    """Client for interacting with Polymarket's public API"""
    
    API_BASE = "https://gamma-api.polymarket.com"
    CLOB_API = "https://clob.polymarket.com"
    STRAPI_API = "https://strapi-matic.poly.market"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
        })
    
    def get_market_by_id(self, condition_id: str) -> Dict[str, Any]:
        """
        Get market data by condition ID
        
        Args:
            condition_id: The market's condition ID (usually starts with 0x)
            
        Returns:
            Dictionary containing market data
        """
        try:
            url = f"{self.API_BASE}/markets/{condition_id}"
            response = self.session.get(url)
            response.raise_for_status()
            
            data = response.json()
            return self._normalize_market(data)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching market by ID: {e}")
            raise
    
    def search_markets(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """
        Search for markets by title/question
        
        Args:
            query: Search query string
            limit: Maximum number of results to return
            
        Returns:
            Dictionary with 'markets' list and 'total' count
        """
        try:
            params = {
                'query': query,
                'limit': limit,
                'offset': 0,
            }
            
            url = f"{self.STRAPI_API}/markets"
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'markets': [self._normalize_market(market) for market in data],
                'total': len(data),
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching markets: {e}")
            raise
    
    def get_market_by_slug(self, slug: str) -> Dict[str, Any]:
        """
        Get market by its URL slug
        
        Args:
            slug: The market's URL slug
            
        Returns:
            Dictionary containing market data
        """
        try:
            # Search for the market by slug
            results = self.search_markets(slug, limit=1)
            
            if not results['markets']:
                raise ValueError(f"No market found with slug: {slug}")
            
            return results['markets'][0]
            
        except Exception as e:
            logger.error(f"Error fetching market by slug: {e}")
            raise
    
    def parse_polymarket_url(self, url: str) -> Optional[Dict[str, str]]:
        """
        Extract market identifier from Polymarket URL
        
        Args:
            url: Polymarket URL
            
        Returns:
            Dictionary with 'type' and 'value', or None if invalid
        """
        try:
            parsed = urlparse(url)
            
            if 'polymarket.com' not in parsed.netloc:
                return None
            
            path_parts = [p for p in parsed.path.split('/') if p]
            
            # Format: https://polymarket.com/event/some-market-slug
            if len(path_parts) >= 2 and path_parts[0] == 'event':
                return {'type': 'slug', 'value': path_parts[1]}
            
            # Format: https://polymarket.com/market/0x123...
            if len(path_parts) >= 2 and path_parts[0] == 'market':
                return {'type': 'id', 'value': path_parts[1]}
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing URL: {e}")
            return None
    
    def get_market(self, identifier: str) -> Dict[str, Any]:
        """
        Universal market getter - accepts ID, slug, or URL
        
        Args:
            identifier: Market ID, slug, or URL
            
        Returns:
            Dictionary containing market data
        """
        # Check if it's a URL
        if identifier.startswith(('http://', 'https://')):
            parsed = self.parse_polymarket_url(identifier)
            
            if not parsed:
                raise ValueError('Invalid Polymarket URL')
            
            if parsed['type'] == 'id':
                return self.get_market_by_id(parsed['value'])
            else:
                return self.get_market_by_slug(parsed['value'])
        
        # Check if it looks like a condition ID (hex string)
        if identifier.startswith('0x'):
            return self.get_market_by_id(identifier)
        
        # Try as slug first, then search
        try:
            return self.get_market_by_slug(identifier)
        except Exception:
            # If slug fails, try searching
            results = self.search_markets(identifier, limit=1)
            
            if not results['markets']:
                raise ValueError(f"No market found for: {identifier}")
            
            return results['markets'][0]
    
    def get_active_markets(self, limit: int = 20, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get active/trending markets
        
        Args:
            limit: Maximum number of markets to return
            category: Optional category filter
            
        Returns:
            List of market dictionaries
        """
        try:
            params = {
                'limit': limit,
                'offset': 0,
                'active': 'true',
                'closed': 'false',
            }
            
            if category:
                params['tag'] = category
            
            url = f"{self.STRAPI_API}/markets"
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return [self._normalize_market(market) for market in data]
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching active markets: {e}")
            raise
    
    def get_markets_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get markets by category
        
        Args:
            category: Category name
            limit: Maximum number of markets to return
            
        Returns:
            List of market dictionaries
        """
        return self.get_active_markets(limit=limit, category=category)
    
    def get_market_price_history(self, condition_id: str, interval: str = '1d') -> List[Dict[str, Any]]:
        """
        Get market price history
        
        Args:
            condition_id: Market condition ID
            interval: Time interval (1h, 1d, 1w, etc.)
            
        Returns:
            List of price history data points
        """
        try:
            params = {
                'market': condition_id,
                'interval': interval,
            }
            
            url = f"{self.API_BASE}/prices-history"
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('history', [])
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching price history: {e}")
            return []
    
    def _normalize_market(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize market data to consistent format
        
        Args:
            data: Raw market data from API
            
        Returns:
            Normalized market dictionary
        """
        market = data.get('market', data)
        outcomes = data.get('outcomes', market.get('outcomes', []))
        
        # Normalize outcomes
        normalized_outcomes = []
        for i, outcome in enumerate(outcomes):
            normalized_outcomes.append({
                'id': outcome.get('id', str(i)),
                'title': outcome.get('title') or outcome.get('name') or ('Yes' if i == 0 else 'No'),
                'index': outcome.get('index', i),
                'price': outcome.get('price') or outcome.get('lastPrice', 50),
                'liquidity': outcome.get('liquidity'),
            })
        
        return {
            'id': market.get('conditionId') or market.get('condition_id') or market.get('id'),
            'question': market.get('question') or market.get('title', ''),
            'description': market.get('description') or market.get('questionDescription', ''),
            'outcomes': normalized_outcomes,
            'endDate': market.get('endDate') or market.get('end_date_iso') or market.get('endDateIso'),
            'startDate': market.get('startDate') or market.get('start_date_iso') or market.get('createdAt'),
            'category': market.get('category') or market.get('groupItemTitle', 'Uncategorized'),
            'tags': market.get('tags', []),
            'volume': float(market.get('volume') or market.get('volumeNum', 0)),
            'liquidity': float(market.get('liquidity') or market.get('liquidityNum', 0)),
            'active': market.get('active', not market.get('closed', False)),
            'closed': market.get('closed', False),
            'archived': market.get('archived', False),
            'resolvedOutcome': market.get('resolvedOutcome'),
            'url': market.get('url') or f"https://polymarket.com/event/{market.get('slug') or market.get('id')}",
            'image': market.get('image') or market.get('imageUrl'),
            'slug': market.get('slug') or market.get('id'),
            'createdAt': market.get('createdAt'),
            'updatedAt': market.get('updatedAt'),
        }
    
    def convert_to_analytics_data(self, market: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert Polymarket data to analytics dashboard format
        
        Args:
            market: Normalized market dictionary
            
        Returns:
            Dictionary in AnalyticsData format
        """
        # Get probability from first outcome (usually "Yes")
        yes_outcome = next((o for o in market['outcomes'] if o['title'].lower() == 'yes'), 
                          market['outcomes'][0] if market['outcomes'] else None)
        probability = yes_outcome['price'] if yes_outcome else 50
        
        return {
            'event': {
                'id': market['id'],
                'question': market['question'],
                'category': market['category'],
                'resolutionDate': market['endDate'],
                'currentProbability': probability,
                'probabilityChange24h': 0,  # Would need historical data
                'volume': market['volume'],
                'trend': [probability],
                'lastUpdated': market['updatedAt'],
            },
            'entities': [],
            'timeline': [
                {
                    'id': f"tl-{market['id']}",
                    'timestamp': market['createdAt'],
                    'type': 'market',
                    'source': 'Polymarket',
                    'title': 'Market Created',
                    'content': market['description'],
                    'entityIds': [],
                    'url': market['url'],
                }
            ],
            'summary': {
                'eventId': market['id'],
                'headline': market['question'],
                'marketSnapshot': f"Current probability: {probability:.1f}%. Volume: ${market['volume']:,.0f}.",
                'keyFiguresNarrative': 'Market data from Polymarket API.',
                'newsNarrative': market['description'],
                'inference': f"This market is trading at {probability:.1f}% probability.",
                'confidence': 'high',
                'caveats': ['Real-time data from Polymarket'],
                'generatedAt': market['updatedAt'],
            },
        }


# Example usage
if __name__ == "__main__":
    api = PolymarketAPI()
    
    # Example 1: Search for markets
    print("\n=== Searching for Trump markets ===")
    results = api.search_markets("Trump", limit=3)
    for market in results['markets']:
        print(f"\nQuestion: {market['question']}")
        print(f"ID: {market['id']}")
        print(f"Volume: ${market['volume']:,.0f}")
        print(f"URL: {market['url']}")
    
    # Example 2: Get market by URL
    # print("\n=== Getting market by URL ===")
    # url = "https://polymarket.com/event/..."
    # market = api.get_market(url)
    # print(f"Question: {market['question']}")
    # print(f"Outcomes: {[o['title'] for o in market['outcomes']]}")
    
    # Example 3: Get active markets
    print("\n=== Getting active markets ===")
    active = api.get_active_markets(limit=5)
    for market in active:
        print(f"\n{market['question']}")
        print(f"  Category: {market['category']}")
        print(f"  Volume: ${market['volume']:,.0f}")
