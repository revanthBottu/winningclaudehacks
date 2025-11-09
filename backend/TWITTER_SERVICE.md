# Twitter Background Service

This service fetches Twitter data in the background without exposing API keys to the frontend.

## Features

- ✅ Fetch tweets from any user for the last 2 weeks
- ✅ Background caching (15-minute cache TTL)
- ✅ No API keys exposed to frontend
- ✅ Rate limiting protection
- ✅ Simple REST API interface

## Setup

1. Ensure your `.env` file has the Twitter API credentials:

```env
RAPIDAPI_KEY=your_rapidapi_key_here
RAPIDAPI_HOST=twitter-api45.p.rapidapi.com
```

2. Install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

## Usage

### Running the Backend Server

```bash
cd backend
python server.py
```

Server runs on `http://localhost:5000`

### API Endpoints

#### Get User's Recent Tweets (Last 2 Weeks)

```bash
GET /api/twitter/user/{username}/tweets/recent
```

Optional query parameter:

- `refresh=true` - Force refresh (ignore cache)

Example:

```bash
curl http://localhost:5000/api/twitter/user/elonmusk/tweets/recent
```

Response:

```json
{
  "username": "elonmusk",
  "tweets": [...],
  "count": 42,
  "cached_at": "2025-11-08T14:44:24.332320",
  "from_cache": false
}
```

#### Get Cached Tweets (No API Call)

```bash
GET /api/twitter/cache/{username}
```

Example:

```bash
curl http://localhost:5000/api/twitter/cache/elonmusk
```

### Using the Background Service

Run the background service to pre-fetch tweets for multiple users:

```bash
cd backend
python twitter_service.py
```

Edit `twitter_service.py` to add users you want to monitor:

```python
users_to_monitor = [
    'elonmusk',
    'sama',
    'VitalikButerin'
]
```

### Using in Frontend (TypeScript/React)

```typescript
import { searchUserAndFetchTweets } from "@/lib/twitterService";

// Fetch tweets for a user
const data = await searchUserAndFetchTweets("elonmusk");
console.log(`Found ${data.count} tweets from @${data.username}`);
data.tweets.forEach((tweet) => {
  console.log(tweet.text);
});
```

## How It Works

1. **Frontend makes request** → Backend API endpoint
2. **Backend checks cache** → If fresh (< 15 min), return cached data
3. **If cache expired** → Fetch from Twitter RapidAPI
4. **Filter tweets** → Only tweets from last 2 weeks
5. **Cache results** → Save to `twitter_cache.json`
6. **Return data** → Send to frontend

## Security

- ✅ API keys stored in `.env` (not committed to git)
- ✅ Backend acts as proxy (keys never exposed to browser)
- ✅ Rate limiting via caching
- ✅ CORS enabled for local development

## Cache File

Tweet data is cached in `backend/twitter_cache.json`:

```json
{
  "elonmusk_tweets": {
    "timestamp": "2025-11-08T14:44:24.332320",
    "username": "elonmusk",
    "tweets": [...],
    "count": 42
  }
}
```

Cache expires after 15 minutes. Force refresh with `?refresh=true` parameter.

## Rate Limiting

- 2-second delay between user fetches in background service
- 15-minute cache TTL to reduce API calls
- Automatic caching on all requests

## Example: Monitoring Multiple Users

Create a monitoring script:

```python
from twitter_service import TwitterService

service = TwitterService()

# Monitor these users every hour
users = ['elonmusk', 'sama', 'VitalikButerin', 'naval']

# Fetch all tweets
service.search_and_cache_users(users)

# Check cached data
for user in users:
    data = service.get_cached_tweets(user)
    print(f"@{user}: {data['count']} tweets")
```

Run with cron or Task Scheduler for automated monitoring.
