"""
Flask Backend API for Twitter Background Service
Serves as a proxy to fetch tweets without exposing API keys
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from twitter_service import TwitterService
from polymarket_api import PolymarketAPI
from polymarket_scraper import PolymarketScraper
from pathlib import Path
import subprocess
import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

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


def _read_frontend_json() -> dict:
    """Load the latest generated frontend_data.json if it exists."""
    repo_root = Path(__file__).resolve().parent.parent
    frontend_path = repo_root / "public" / "data" / "frontend_data.json"
    if not frontend_path.exists():
        return {}
    try:
        return json.loads(frontend_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"[server] Failed to read frontend data: {exc}")
        return {}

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

@app.route('/api/data', methods=['GET'])
def get_frontend_data():
    """Serve the latest frontend_data.json"""
    data = _read_frontend_json()
    if not data:
        return jsonify({'error': 'No data available'}), 404
    return jsonify(data)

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


@app.route('/api/analyze', methods=['POST'])
def run_full_analysis_endpoint():
    """Trigger the full analysis pipeline for a given Polymarket market title."""
    try:
        payload = request.get_json(force=True)
    except Exception:  # noqa: BLE001
        payload = {}

    # Accept either 'title' or 'url' in the request
    market_title = (payload or {}).get('title')
    url = (payload or {}).get('url')
    
    if not market_title and not url:
        return jsonify({'error': 'Request body must include "title" or "url"'}), 400

    # If URL is provided but no title, extract title from URL
    if url and not market_title:
        print(f"[server] Extracting title from URL: {url}")
        # Try to get market data from Polymarket API
        try:
            polymarket_market = polymarket_api.get_market(url)
            market_title = polymarket_market.get('question')
            print(f"[server] Got title from API: {market_title}")
        except Exception as exc:  # noqa: BLE001
            print(f"[server] Failed to fetch from Polymarket API: {exc}")
            # Just use a generic title from the URL slug
            slug = url.split('/')[-1].split('?')[0]
            market_title = slug.replace('-', ' ').title()
            print(f"[server] Using slug as title: {market_title}")

    if not market_title:
        return jsonify({'error': 'Unable to determine market title'}), 500

    print(f"[server] Running analysis for: {market_title}")
    
    # Run the analysis pipeline with the market title
    script_path = Path(__file__).resolve().parent / 'run_full_analysis.py'
    command = [sys.executable, str(script_path), market_title]

    try:
        print(f"[server] Executing: {' '.join(command)}")
        print(f"[server] === Analysis Pipeline Starting ===")
        # Don't capture output - let it stream to console in real-time
        completed = subprocess.run(
            command,
            cwd=str(script_path.parent),
            capture_output=False,  # Let output stream to console
            text=True,
            check=True,
            timeout=600,  # 10 minute timeout for complex analysis
        )
        print(f"[server] === Analysis Pipeline Completed ===")
        print(f"[server] Analysis completed successfully")
    except subprocess.TimeoutExpired:
        return jsonify({
            'error': 'Analysis timed out',
            'message': 'The analysis took longer than 10 minutes'
        }), 504
    except subprocess.CalledProcessError as exc:
        print(f"[server] === Analysis Pipeline Failed ===")
        print(f"[server] Exit code: {exc.returncode}")
        return jsonify({
            'error': 'Analysis pipeline failed',
            'returncode': exc.returncode,
            'message': 'Check server logs for details'
        }), 500

    # Load the generated frontend data
    frontend_data = _read_frontend_json()
    
    if not frontend_data:
        return jsonify({'error': 'Analysis completed but no data was generated'}), 500
    
    print(f"[server] Successfully loaded frontend data")
    
    # Return success response
    return jsonify({
        'success': True,
        'marketTitle': market_title,
        'message': 'Analysis completed successfully'
    })

@app.route('/api/chat', methods=['POST'])
def chat_with_claude():
    """
    Chat endpoint that uses Claude API for analytics assistant
    POST body: {
        "message": "user's question",
        "context": {
            "entities": [...],
            "summary": {...},
            "timeline": [...]
        }
    }
    """
    try:
        from anthropic import Anthropic
        
        # Get API key from environment
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            return jsonify({'error': 'ANTHROPIC_API_KEY not configured'}), 500
        
        # Initialize Anthropic client
        client = Anthropic(api_key=api_key)
        
        # Get request data
        data = request.get_json()
        user_message = data.get('message', '')
        context = data.get('context', {})
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Build the system prompt with context
        system_prompt = f"""You are a helpful analytics assistant for a prediction market dashboard. 

You have access to the following market analysis data:

ENTITIES (Key figures and their sentiment):
{json.dumps(context.get('entities', []), indent=2)}

SUMMARY:
{json.dumps(context.get('summary', {}), indent=2)}

RECENT TIMELINE:
{json.dumps(context.get('timeline', []), indent=2)}

Your role is to:
- Answer questions about the market data clearly and concisely
- Explain market terminology and insights in an accessible way
- Reference specific data from the context when relevant
- Be conversational and helpful
- If asked about specific numbers, entities, or trends, cite the exact data provided

Keep responses focused and under 200 words unless more detail is specifically requested."""

        # Call Claude API
        message = client.messages.create(
              model="claude-3-haiku-20240307",
            max_tokens=1024,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )
        
        # Extract the response text
        response_text = message.content[0].text
        
        return jsonify({
            'response': response_text,
            'success': True
        })
        
    except Exception as e:
        print(f"[Chat API] Error: {e}")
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
    print("  POST /api/chat (body: {\"message\": \"...\", \"context\": {...}})")
    print("\nFeatures:")
    print("  • Fetches tweets from last 2 weeks")
    print("  • Automatic caching (15-minute TTL)")
    print("  • No API keys exposed to frontend")
    print("  • Polymarket web scraping (bypasses CORS)")
    print("  • Claude AI-powered chatbot")
    print("=" * 60)
    
    app.run(debug=debug, port=port, host='0.0.0.0')
