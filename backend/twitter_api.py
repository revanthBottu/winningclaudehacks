"""
Twitter RapidAPI Backend
Easy-to-use Python interface for Twitter API45 on RapidAPI
"""

import os
import requests
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TwitterAPI:
    """
    Simple Twitter API client using RapidAPI
    """
    
    def __init__(self, api_key: Optional[str] = None, host: Optional[str] = None):
        """
        Initialize Twitter API client
        
        Args:
            api_key: RapidAPI key (defaults to env RAPIDAPI_KEY)
            host: RapidAPI host (defaults to env RAPIDAPI_HOST)
        """
        self.api_key = api_key or os.getenv('RAPIDAPI_KEY')
        self.host = host or os.getenv('RAPIDAPI_HOST', 'twitter-api45.p.rapidapi.com')
        self.base_url = f"https://{self.host}"
        
        if not self.api_key:
            raise ValueError("RapidAPI key is required. Set RAPIDAPI_KEY in .env or pass api_key parameter")
        
        self.headers = {
            'x-rapidapi-host': self.host,
            'x-rapidapi-key': self.api_key
        }
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Make a GET request to the Twitter API
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            JSON response as dictionary
        """
        url = f"{self.base_url}/{endpoint}"
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to {url}: {e}")
            raise
    
    def get_community_members(self, community_id: str) -> Dict[str, Any]:
        """
        Get members of a Twitter community
        
        Args:
            community_id: Twitter community ID
            
        Returns:
            Dictionary with members list and cursor
        """
        return self._make_request('community_members.php', {'community_id': community_id})
    
    def search_tweets(self, query: str, count: int = 20) -> Dict[str, Any]:
        """
        Search for tweets
        
        Args:
            query: Search query string
            count: Number of results to return (default 20)
            
        Returns:
            Dictionary with search results
        """
        return self._make_request('search.php', {'query': query, 'count': count})
    
    def get_user_profile(self, screenname: str) -> Dict[str, Any]:
        """
        Get user profile by screen name
        
        Args:
            screenname: Twitter username (without @)
            
        Returns:
            Dictionary with user profile data
        """
        return self._make_request('screenname.php', {'screenname': screenname})
    
    def get_user_timeline(self, screenname: str, count: int = 20) -> Dict[str, Any]:
        """
        Get user's timeline/tweets
        
        Args:
            screenname: Twitter username (without @)
            count: Number of tweets to return (default 20)
            
        Returns:
            Dictionary with user's tweets
        """
        return self._make_request('timeline.php', {'screenname': screenname, 'count': count})
    
    def get_user_tweets_last_two_weeks(self, screenname: str, max_count: int = 100) -> List[Dict[str, Any]]:
        """
        Get user's tweets from the last 2 weeks
        
        Args:
            screenname: Twitter username (without @)
            max_count: Maximum number of tweets to fetch (default 100)
            
        Returns:
            List of tweets from the last 2 weeks
        """
        two_weeks_ago = datetime.now() - timedelta(days=14)
        
        # Fetch tweets
        response = self.get_user_timeline(screenname, count=max_count)
        
        if not response or 'timeline' not in response:
            return []
        
        tweets = response.get('timeline', [])
        filtered_tweets = []
        
        for tweet in tweets:
            # Parse tweet creation date
            # Twitter API usually returns created_at in various formats
            # Adjust parsing based on actual API response
            created_at = tweet.get('created_at', '')
            
            try:
                # Try parsing ISO format first
                if 'T' in created_at:
                    tweet_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                else:
                    # Try other common formats
                    from datetime import datetime as dt
                    # Twitter format: "Mon Oct 10 20:30:00 +0000 2022"
                    tweet_date = dt.strptime(created_at, '%a %b %d %H:%M:%S %z %Y')
                
                # Check if tweet is within last 2 weeks
                if tweet_date.replace(tzinfo=None) >= two_weeks_ago:
                    filtered_tweets.append(tweet)
            except (ValueError, AttributeError):
                # If we can't parse the date, include the tweet anyway
                filtered_tweets.append(tweet)
        
        return filtered_tweets
    
    def get_tweet_details(self, tweet_id: str) -> Dict[str, Any]:
        """
        Get details of a specific tweet
        
        Args:
            tweet_id: Tweet ID
            
        Returns:
            Dictionary with tweet details
        """
        return self._make_request('tweet.php', {'id': tweet_id})
    
    def get_trending(self) -> Dict[str, Any]:
        """
        Get trending topics
        
        Returns:
            Dictionary with trending topics
        """
        return self._make_request('trending.php')


def main():
    """
    Example usage of TwitterAPI
    """
    print("=" * 60)
    print("Twitter RapidAPI Client - Example Usage")
    print("=" * 60)
    
    try:
        # Initialize client
        twitter = TwitterAPI()
        print("✓ Twitter API client initialized\n")
        
        # Example 1: Get community members
        print("1. Getting community members...")
        community_id = "1506779564160258059"
        members = twitter.get_community_members(community_id)
        
        if members.get('status') == 'ok':
            member_count = len(members.get('members', []))
            print(f"✓ Found {member_count} members")
            
            # Display first 3 members
            for i, member in enumerate(members.get('members', [])[:3], 1):
                print(f"   {i}. @{member['screen_name']} - {member['name']}")
        
        print("\n" + "-" * 60 + "\n")
        
        # Example 2: Search tweets
        print("2. Searching for tweets about 'polymarket'...")
        search_results = twitter.search_tweets('polymarket', count=5)
        print(f"✓ Search completed")
        print(f"   Results: {len(search_results.get('timeline', []))} tweets found")
        
        print("\n" + "-" * 60 + "\n")
        
        # Example 3: Get user profile
        print("3. Getting user profile for 'elonmusk'...")
        profile = twitter.get_user_profile('elonmusk')
        
        if profile.get('screen_name'):
            print(f"✓ Profile found:")
            print(f"   Name: {profile.get('name')}")
            print(f"   Followers: {profile.get('followers_count', 0):,}")
            print(f"   Following: {profile.get('friends_count', 0):,}")
        
        print("\n" + "=" * 60)
        print("✓ All examples completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure your .env file contains:")
        print("  RAPIDAPI_KEY=your_api_key_here")
        print("  RAPIDAPI_HOST=twitter-api45.p.rapidapi.com")


if __name__ == "__main__":
    main()
