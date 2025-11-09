# Web Search Setup

## Current Implementation: DuckDuckGo with Selenium ✅

The article search uses **Selenium to scrape DuckDuckGo search results**.

### Why DuckDuckGo?

- ✅ **No API key required** - completely free
- ✅ **No rate limits** - unlimited searches
- ✅ **No CAPTCHA** - bot-friendly (unlike Google which blocks bots)
- ✅ **Simple HTML structure** - easy to parse
- ✅ **Privacy-focused** - doesn't track or block automated requests

### How It Works

1. Selenium opens a headless Chrome browser
2. Searches DuckDuckGo with your query + news site filters
3. Scrapes the search results (titles, URLs, snippets)
4. Extracts real article URLs from DuckDuckGo redirect links
5. Returns current articles from major news outlets
6. Article URLs are passed to Selenium article extractor

### No Setup Required!

Just run `python test_articles.py` and it works immediately.

### Supported News Sites

- New York Times, Wall Street Journal, Reuters, Associated Press
- CNN, BBC, Fox News, Bloomberg, Washington Post, The Guardian
- NBC News, ABC News, CBS News, USA Today

---

## Why Not Google?

Google blocks automated browsers with CAPTCHA challenges, making it unusable for scraping. DuckDuckGo is designed to be more open and doesn't employ aggressive bot detection.
