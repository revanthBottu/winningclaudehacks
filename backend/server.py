"""
Flask Backend API for Twitter Background Service
Serves as a proxy to fetch tweets without exposing API keys
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from twitter_service import TwitterService
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize Twitter service
twitter_service = TwitterService()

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
            'cached_tweets': '/api/twitter/cache/<username>'
        },
        'example_requests': {
            'recent_tweets': 'http://localhost:5000/api/twitter/user/elonmusk/tweets/recent',
            'cached': 'http://localhost:5000/api/twitter/cache/elonmusk'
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
    try:
        cached_data = twitter_service.get_cached_tweets(username)
        return jsonify(cached_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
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
    print("\nFeatures:")
    print("  • Fetches tweets from last 2 weeks")
    print("  • Automatic caching (15-minute TTL)")
    print("  • No API keys exposed to frontend")
    print("=" * 60)
    
    app.run(debug=debug, port=port, host='0.0.0.0')
