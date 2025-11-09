# Reddit Data Collection Backend

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the `backend/` directory with your Reddit credentials:
```
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USERNAME=your_reddit_username
REDDIT_PASSWORD=your_reddit_password
REDDIT_USER_AGENT=python:reddit-evidence-analyzer:v1.0 (by /u/your_username)
```

3. Run the server:
```bash
uvicorn main:app --reload --port 8000
```

## API Endpoint

**GET** `/reddit/search?query=your_keywords`

Returns top 10 relevant Reddit posts with their top 5 comments.

### Example Response:
```json
{
  "posts": [
    {
      "title": "Post title",
      "subreddit": "AskReddit",
      "score": 1234,
      "url": "https://reddit.com/...",
      "created_utc": 1234567890,
      "comments": ["comment 1", "comment 2"]
    }
  ]
}
```

## Getting Reddit API Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app..."
3. Select "script" type
4. Use the generated client_id and secret
