# Google Custom Search API Setup

To enable article search functionality, you need to set up Google Custom Search API:

## Step 1: Get API Key
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable "Custom Search API"
4. Go to "Credentials" → "Create Credentials" → "API Key"
5. Copy your API key

## Step 2: Create Custom Search Engine
1. Go to [Custom Search Engine](https://programmablesearchengine.google.com/)
2. Click "Add" to create new search engine
3. Set "Sites to search" to: `*.nytimes.com, *.wsj.com, *.reuters.com, *.apnews.com, *.cnn.com, *.bbc.com, *.foxnews.com, *.bloomberg.com`
4. Name it "News Search"
5. Create and get your Search Engine ID

## Step 3: Add to .env
```bash
GOOGLE_SEARCH_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
```

## Free Tier Limits
- 100 searches per day (free)
- For more, upgrade to paid tier ($5 per 1000 queries)

## Alternative: Use DuckDuckGo (No API key needed)
If you don't want to set up Google API, you can modify `web_search_service.py` to use DuckDuckGo's free search (no rate limits, no API key).
