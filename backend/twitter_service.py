"""
Twitter Background Service
Fetches tweets from specified users in the background
"""

import json
import time
from datetime import datetime
from typing import List, Dict, Any
from twitter_api import TwitterAPI

class TwitterService:
    """
    Background service for fetching Twitter data
    """
    
    def __init__(self):
        """Initialize Twitter service"""
        self.twitter = TwitterAPI()
        self.cache_file = 'twitter_cache.json'
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict[str, Any]:
        """Load cached tweets from file"""
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def _save_cache(self):
        """Save tweets to cache file"""
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, indent=2, ensure_ascii=False)
    
    def fetch_user_tweets(self, username: str, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """
        Fetch tweets from a user for the last 2 weeks
        
        Args:
            username: Twitter username (without @)
            force_refresh: Force refresh even if cache exists
            
        Returns:
            List of tweets from the last 2 weeks
        """
        cache_key = f"{username}_tweets"
        
        # Check cache if not forcing refresh
        if not force_refresh and cache_key in self.cache:
            cached_data = self.cache[cache_key]
            cache_time = datetime.fromisoformat(cached_data.get('timestamp', '2000-01-01'))
            
            # Use cache if less than 15 minutes old
            if (datetime.now() - cache_time).seconds < 900:  # 15 minutes
                print(f"✓ Using cached data for @{username}")
                return cached_data.get('tweets', [])
        
        # Fetch fresh data
        print(f"Fetching tweets for @{username}...")
        try:
            tweets = self.twitter.get_user_tweets_last_two_weeks(username, max_count=100)
            
            # Update cache
            self.cache[cache_key] = {
                'timestamp': datetime.now().isoformat(),
                'username': username,
                'tweets': tweets,
                'count': len(tweets)
            }
            self._save_cache()
            
            print(f"✓ Fetched {len(tweets)} tweets from @{username}")
            return tweets
            
        except Exception as e:
            print(f"✗ Error fetching tweets for @{username}: {e}")
            return []
    
    def get_cached_tweets(self, username: str) -> Dict[str, Any]:
        """
        Get cached tweets for a user
        
        Args:
            username: Twitter username (without @)
            
        Returns:
            Dictionary with cached tweet data
        """
        cache_key = f"{username}_tweets"
        return self.cache.get(cache_key, {
            'timestamp': None,
            'username': username,
            'tweets': [],
            'count': 0
        })
    
    def search_and_cache_users(self, usernames: List[str]):
        """
        Search and cache tweets for multiple users
        
        Args:
            usernames: List of Twitter usernames
        """
        print("=" * 60)
        print("Twitter Background Service - Fetching Tweets")
        print("=" * 60)
        
        for username in usernames:
            self.fetch_user_tweets(username, force_refresh=True)
            time.sleep(2)  # Rate limiting - 2 seconds between requests
        
        print("\n" + "=" * 60)
        print("✓ All users processed")
        print("=" * 60)


def main():
    """
    Example usage - fetch tweets from specified users
    """
    service = TwitterService()
    
    # Example: Monitor these users
    users_to_monitor = [
        'elonmusk',
        'sama',
        'VitalikButerin'
    ]
    
    # Fetch and cache tweets
    service.search_and_cache_users(users_to_monitor)
    
    # Display cached data
    print("\nCached Data Summary:")
    print("-" * 60)
    for username in users_to_monitor:
        cached = service.get_cached_tweets(username)
        timestamp = cached.get('timestamp', 'Never')
        count = cached.get('count', 0)
        print(f"@{username}: {count} tweets (last updated: {timestamp})")


if __name__ == "__main__":
    main()
