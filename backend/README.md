# Twitter RapidAPI Backend

Python backend server for easy Twitter API integration using RapidAPI.

## Setup

### 1. Install Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Make sure your `.env` file in the parent directory contains:

```env
RAPIDAPI_KEY=b18bc9fcc0mshe822216fccadb8ap1ded64jsn9170834ee03a
RAPIDAPI_HOST=twitter-api45.p.rapidapi.com
```

## Usage

### Option 1: Use the Python Client Directly

```python
from twitter_api import TwitterAPI

# Initialize client
twitter = TwitterAPI()

# Get community members
members = twitter.get_community_members("1506779564160258059")
print(f"Found {len(members['members'])} members")

# Search tweets
results = twitter.search_tweets("polymarket", count=10)

# Get user profile
profile = twitter.get_user_profile("elonmusk")
print(f"Followers: {profile['followers_count']}")

# Get user timeline
tweets = twitter.get_user_timeline("elonmusk", count=20)
```

### Option 2: Run the Flask API Server

Start the server:

```powershell
cd backend
python server.py
```

The server will start on `http://localhost:5000`

### API Endpoints

Once the server is running, you can access:

- `GET /api/health` - Health check
- `GET /api/twitter/community/<id>` - Get community members
- `GET /api/twitter/search?query=<query>&count=<count>` - Search tweets
- `GET /api/twitter/user/<screenname>` - Get user profile
- `GET /api/twitter/timeline/<screenname>?count=<count>` - Get user tweets
- `GET /api/twitter/tweet/<id>` - Get tweet details
- `GET /api/twitter/trending` - Get trending topics

### Example Requests

```bash
# Search for tweets
curl "http://localhost:5000/api/twitter/search?query=polymarket&count=10"

# Get user profile
curl "http://localhost:5000/api/twitter/user/elonmusk"

# Get community members
curl "http://localhost:5000/api/twitter/community/1506779564160258059"
```

## Testing the Client

Run the example script:

```powershell
cd backend
python twitter_api.py
```

This will demonstrate all available API methods.

## Integration with React Frontend

Update your React app to call the backend API:

```typescript
// Instead of calling RapidAPI directly
const response = await fetch('http://localhost:5000/api/twitter/search?query=polymarket');
const data = await response.json();
```

## Environment Variables

- `RAPIDAPI_KEY` - Your RapidAPI key (required)
- `RAPIDAPI_HOST` - RapidAPI host (default: twitter-api45.p.rapidapi.com)
- `PORT` - Server port (default: 5000)
- `DEBUG` - Debug mode (default: False)

## Error Handling

All API methods will raise exceptions on errors. The Flask server returns JSON error responses:

```json
{
  "error": "Error message here"
}
```

## Available Methods

### TwitterAPI Class

- `get_community_members(community_id)` - Get community members
- `search_tweets(query, count=20)` - Search for tweets
- `get_user_profile(screenname)` - Get user profile
- `get_user_timeline(screenname, count=20)` - Get user tweets
- `get_tweet_details(tweet_id)` - Get tweet details
- `get_trending()` - Get trending topics

## Development

To add more endpoints:

1. Add method to `twitter_api.py` TwitterAPI class
2. Add route to `server.py` Flask app
3. Test with curl or your frontend

## Notes

- CORS is enabled for all origins (suitable for development)
- For production, configure CORS properly
- Rate limits apply based on your RapidAPI subscription
