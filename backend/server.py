"""
Flask Backend API for Twitter Background Service
Serves as a proxy to fetch tweets without exposing API keys
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from twitter_service import TwitterService
from polymarket_api import PolymarketAPI
from polymarket_scraper import PolymarketScraper
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize Twitter service (optional - only if API key is available)
try:
    twitter_service = TwitterService()
    twitter_enabled = True
except Exception as e:
    print(f"[WARNING] Twitter service disabled: {e}")
    twitter_service = None
    twitter_enabled = False

# Initialize Polymarket API
polymarket_api = PolymarketAPI()

# Initialize Polymarket Scraper
polymarket_scraper = PolymarketScraper()

@app.route('/', methods=['GET'])
def index():
    """API documentation and welcome page"""
    return jsonify({
        'message': 'Twitter Background Service API',
        'version': '2.0.0',
        'status': 'running',
        'endpoints': {
            'health': '/api/health',
            'user_recent_tweets': '/api/twitter/user/<username>/tweets/recent?refresh=<true|false>',
            'cached_tweets': '/api/twitter/cache/<username>',
            'polymarket_search': '/api/polymarket/search?q=<query>&limit=<limit>',
            'polymarket_market': '/api/polymarket/market/<identifier>',
            'polymarket_active': '/api/polymarket/active?limit=<limit>',
            'polymarket_scrape': 'POST /api/polymarket/scrape (body: {"url": "..."})'
        },
        'example_requests': {
            'recent_tweets': 'http://localhost:5000/api/twitter/user/elonmusk/tweets/recent',
            'cached': 'http://localhost:5000/api/twitter/cache/elonmusk',
            'polymarket_search': 'http://localhost:5000/api/polymarket/search?q=Trump&limit=5',
            'polymarket_market': 'http://localhost:5000/api/polymarket/market/will-trump-win-2024',
            'polymarket_scrape': 'POST http://localhost:5000/api/polymarket/scrape with {"url": "https://polymarket.com/event/..."}'
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Twitter background service is running'})

@app.route('/api/twitter/user/<username>/tweets/recent', methods=['GET'])
def get_user_recent_tweets(username):
    """
    Get user's tweets from the last 2 weeks (with caching)
    This endpoint runs in the background and caches results
    """
    if not twitter_enabled:
        return jsonify({'error': 'Twitter service is not configured'}), 503
    
    force_refresh = request.args.get('refresh', 'false').lower() == 'true'
    
    try:
        # Fetch tweets (uses cache if available)
        tweets = twitter_service.fetch_user_tweets(username, force_refresh=force_refresh)
        cached_data = twitter_service.get_cached_tweets(username)
        
        return jsonify({
            'username': username,
            'tweets': tweets,
            'count': len(tweets),
            'cached_at': cached_data.get('timestamp'),
            'from_cache': not force_refresh
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/twitter/cache/<username>', methods=['GET'])
def get_cached_user_tweets(username):
    """
    Get cached tweets for a user without making API calls
    """
    if not twitter_enabled:
        return jsonify({'error': 'Twitter service is not configured'}), 503
    
    try:
        cached_data = twitter_service.get_cached_tweets(username)
        return jsonify(cached_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Polymarket API endpoints
@app.route('/api/polymarket/search', methods=['GET'])
def search_polymarket_markets():
    """
    Search Polymarket markets by query
    Query params: q (query string), limit (number of results, default 10)
    """
    try:
        query = request.args.get('q', '')
        limit = int(request.args.get('limit', 10))
        
        if not query:
            return jsonify({'error': 'Query parameter "q" is required'}), 400
        
        results = polymarket_api.search_markets(query, limit=limit)
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/polymarket/market/<identifier>', methods=['GET'])
def get_polymarket_market(identifier):
    """
    Get a specific Polymarket market by ID, slug, or URL
    """
    try:
        market = polymarket_api.get_market(identifier)
        return jsonify(market)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/polymarket/active', methods=['GET'])
def get_active_markets():
    """
    Get active Polymarket markets
    Query params: limit (number of results, default 20)
    """
    try:
        limit = int(request.args.get('limit', 20))
        markets = polymarket_api.get_active_markets(limit=limit)
        return jsonify({'markets': markets, 'total': len(markets)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Polymarket Web Scraper endpoints
@app.route('/api/polymarket/scrape', methods=['POST'])
def scrape_polymarket_url():
    """
    Scrape a Polymarket market URL
    POST body: { 
        "url": "https://polymarket.com/event/...",
        "minimal": true  // Optional: return only essential fields for web extension
    }
    """
    try:
        data = request.get_json()
        url = data.get('url')
        minimal = data.get('minimal', False)  # Default to full data
        
        if not url:
            return jsonify({'error': 'URL is required in request body'}), 400
        
        if not url.startswith('https://polymarket.com'):
            return jsonify({'error': 'Invalid Polymarket URL'}), 400
        
        market_data = polymarket_scraper.scrape_market(url, minimal=minimal)
        return jsonify(market_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))  # Changed from 5000 to 5001
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    print("=" * 60)
    print("Twitter Background Service API")
    print("=" * 60)
    print(f"Server running on: http://localhost:{port}")
    print(f"API endpoints available at: http://localhost:{port}/api/")
    print("\nAvailable endpoints:")
    print("  GET  /api/health")
    print("  GET  /api/twitter/user/<username>/tweets/recent?refresh=<true|false>")
    print("  GET  /api/twitter/cache/<username>")
    print("  POST /api/polymarket/scrape (body: {\"url\": \"...\"})")
    print("\nFeatures:")
    print("  • Fetches tweets from last 2 weeks")
    print("  • Automatic caching (15-minute TTL)")
    print("  • No API keys exposed to frontend")
    print("  • Polymarket web scraping (bypasses CORS)")
    print("=" * 60)
    
    app.run(debug=debug, port=port, host='0.0.0.0')
