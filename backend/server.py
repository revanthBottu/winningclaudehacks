"""
Flask Backend API for Twitter Integration
Serves as a proxy between your React frontend and Twitter RapidAPI
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from twitter_api import TwitterAPI
from twitter_service import TwitterService
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize Twitter API client and service
twitter = TwitterAPI()
twitter_service = TwitterService()

@app.route('/', methods=['GET'])
def index():
    """API documentation and welcome page"""
    return jsonify({
        'message': 'Twitter API Backend Server',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'health': '/api/health',
            'community_members': '/api/twitter/community/<id>',
            'search': '/api/twitter/search?query=<query>&count=<count>',
            'user_profile': '/api/twitter/user/<screenname>',
            'user_timeline': '/api/twitter/timeline/<screenname>?count=<count>',
            'tweet_details': '/api/twitter/tweet/<tweet_id>',
            'trending': '/api/twitter/trending'
        },
        'example_requests': {
            'search': 'http://localhost:5000/api/twitter/search?query=polymarket',
            'user': 'http://localhost:5000/api/twitter/user/elonmusk',
            'community': 'http://localhost:5000/api/twitter/community/1506779564160258059'
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Twitter API backend is running'})

@app.route('/api/twitter/community/<community_id>', methods=['GET'])
def get_community_members(community_id):
    """Get members of a Twitter community"""
    try:
        data = twitter.get_community_members(community_id)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/twitter/search', methods=['GET'])
def search_tweets():
    """Search for tweets"""
    query = request.args.get('query', '')
    count = request.args.get('count', 20, type=int)
    
    if not query:
        return jsonify({'error': 'Query parameter is required'}), 400
    
    try:
        data = twitter.search_tweets(query, count)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/twitter/user/<screenname>', methods=['GET'])
def get_user_profile(screenname):
    """Get user profile by screen name"""
    try:
        data = twitter.get_user_profile(screenname)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/twitter/timeline/<screenname>', methods=['GET'])
def get_user_timeline(screenname):
    """Get user's timeline/tweets"""
    count = request.args.get('count', 20, type=int)
    
    try:
        data = twitter.get_user_timeline(screenname, count)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/twitter/tweet/<tweet_id>', methods=['GET'])
def get_tweet_details(tweet_id):
    """Get details of a specific tweet"""
    try:
        data = twitter.get_tweet_details(tweet_id)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/twitter/trending', methods=['GET'])
def get_trending():
    """Get trending topics"""
    try:
        data = twitter.get_trending()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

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
    print("Twitter API Backend Server")
    print("=" * 60)
    print(f"Server running on: http://localhost:{port}")
    print(f"API endpoints available at: http://localhost:{port}/api/")
    print("\nAvailable endpoints:")
    print("  GET  /api/health")
    print("  GET  /api/twitter/community/<id>")
    print("  GET  /api/twitter/search?query=<query>&count=<count>")
    print("  GET  /api/twitter/user/<screenname>")
    print("  GET  /api/twitter/timeline/<screenname>?count=<count>")
    print("  GET  /api/twitter/tweet/<tweet_id>")
    print("  GET  /api/twitter/trending")
    print("  GET  /api/twitter/user/<username>/tweets/recent?refresh=<true|false>")
    print("  GET  /api/twitter/cache/<username>")
    print("=" * 60)
    
    app.run(debug=debug, port=port, host='0.0.0.0')
