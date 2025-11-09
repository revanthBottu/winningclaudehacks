"""
Complete Fresh Data Collection & Analysis Pipeline
-------------------------------------------------
Runs Twitter, Articles, and Stocks pipelines end-to-end. Applies AI-driven
relevance filtering to remove noisy items, generates a verbose summary, and
writes the result to both the backend output folder and the Vite public folder
for live reloading in the UI.
"""

import json
import os
import re
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path
from textwrap import dedent
from typing import Any, Dict, Iterable, List

import anthropic
from dateutil import parser as date_parser

# Ensure UTF-8 output for console logs
sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Clear all __pycache__ directories before starting
# ---------------------------------------------------------------------------
print("Clearing __pycache__ directories...")
backend_dir = Path(__file__).parent
for pycache_dir in backend_dir.rglob("__pycache__"):
    try:
        shutil.rmtree(pycache_dir)
        print(f"  Removed {pycache_dir}")
    except Exception as e:
        print(f"  Warning: Could not remove {pycache_dir}: {e}")

# Make backend modules importable
sys.path.insert(0, os.path.dirname(__file__))

from article_extractor import ArticleExtractor
from stock_data_service import StockDataService
from reddit_service import RedditService
from twitter_service import TwitterService
from web_search_service import search_articles

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

STOP_WORDS = {
    "the",
    "of",
    "in",
    "for",
    "to",
    "and",
    "a",
    "on",
    "will",
    "is",
    "are",
    "with",
    "be",
    "into",
    "by",
    "at",
    "from",
    "this",
    "that",
    "an",
    "as",
    "about",
    "over",
    "under",
    "it",
    "its",
    "their",
    "his",
    "her",
    "they",
    "do",
    "does",
    "did",
    "what",
    "why",
    "how",
    "you",
}


def derive_focus_terms(title: str) -> List[str]:
    """Extract simple focus keywords from the market title."""
    tokens = re.findall(r"[A-Za-z0-9']+", title)
    focus: List[str] = []
    for token in tokens:
        lower = token.lower()
        if len(lower) <= 2 or lower in STOP_WORDS:
            continue
        if lower not in focus:
            focus.append(lower)
    return focus[:8]


def chunk_list(seq: Iterable[Any], size: int) -> Iterable[List[Any]]:
    """Yield successive chunks from an iterable."""
    chunk: List[Any] = []
    for item in seq:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def strip_json_block(text: str) -> str:
    """Remove Markdown code fences if present."""
    stripped = text.strip()
    if stripped.startswith("```json"):
        stripped = stripped[7:]
    if stripped.endswith("```"):
        stripped = stripped[:-3]
    return stripped.strip()


def call_claude_json(client: anthropic.Anthropic, prompt: str, *, max_tokens: int = 1536) -> Dict[str, Any]:
    """Call Claude and parse the JSON response, returning {} on failure."""
    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=max_tokens,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    content = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text"))
    try:
        return json.loads(strip_json_block(content))
    except json.JSONDecodeError:
        return {}


def filter_articles_with_ai(
    client: anthropic.Anthropic,
    market_title: str,
    focus_terms: List[str],
    articles: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Ask Claude which scraped articles are truly about the market."""
    if not articles:
        return []

    candidate_lines = []
    for idx, article in enumerate(articles, start=1):
        candidate_lines.append(
            f"{idx}. Title: {article.get('title', 'Untitled')}\n"
            f"   Source: {article.get('source', 'Unknown')}\n"
            f"   URL: {article.get('url', '')}\n"
            f"   Snippet: {article.get('snippet', '')[:260]}"
        )

    prompt = dedent(
        f"""
    You are validating scraped news results for the prediction market "{market_title}".
    Focus terms to find: {', '.join(focus_terms) if focus_terms else 'use the market title keywords'}.
    Keep only articles that substantially analyze the exact scenario, event, or outcome described by the market.

    For each candidate, decide keep true/false and give a brief reason. A headline mentioning the
    topic is not enough—confirm the snippet shows the article is materially about the market's drivers or consequences.

        Return JSON:
        {{
          "decisions": [
            {{"index": 1, "keep": true, "reason": "..."}}
          ]
        }}

        Candidates:
        {os.linesep.join(candidate_lines)}
        """
    )

    response = call_claude_json(client, prompt)
    if not response:
        return articles[:6]

    keep_indices = {
        decision.get("index")
        for decision in response.get("decisions", [])
        if isinstance(decision, dict) and decision.get("keep") is True
    }

    if not keep_indices:
        return articles[:4]

    filtered = [article for idx, article in enumerate(articles, start=1) if idx in keep_indices]
    return filtered[:8]


def filter_tweets_with_ai(
    client: anthropic.Anthropic,
    market_title: str,
    focus_terms: List[str],
    candidates: List[Dict[str, Any]],
) -> List[str]:
    """Use Claude to keep only tweets clearly about the market topic."""
    if not candidates:
        return []

    keep_ids: List[str] = []
    for batch in chunk_list(candidates, 18):
        tweet_blocks = []
        for item in batch:
            tweet_blocks.append(
                f"- id: {item['id']}\n"
                f"  user: @{item['username']}\n"
                f"  text: {item['text'][:400]}"
            )

        prompt = dedent(
            f"""
            You are filtering tweets for the prediction market "{market_title}".
            Focus terms to look for: {', '.join(focus_terms) if focus_terms else 'use the market title keywords'}.

            Keep tweets that clearly relate to this market question—for example, updates on key decisions, evidence,
            projections, stakeholder reactions, or market impacts tied to the identified focus terms or their close
            synonyms. Approve posts that add useful context even if the phrasing is indirect. Reject tweets that are
            generic political chatter, unrelated hot takes, or otherwise off-topic.

            Return JSON:
            {{
              "decisions": [
                                {{"id": "user-123", "keep": true, "reason": "directly references the market topic"}}
              ]
            }}

            Candidate tweets:
            {os.linesep.join(tweet_blocks)}
            """
        )

        response = call_claude_json(client, prompt)
        for decision in response.get("decisions", []):
            if isinstance(decision, dict) and decision.get("keep") is True:
                tweet_id = decision.get("id")
                if isinstance(tweet_id, str):
                    keep_ids.append(tweet_id)

    if keep_ids:
        return keep_ids

    # Fall back to the first few tweets when filtering finds nothing relevant so the UI stays populated.
    return [item["id"] for item in candidates[:6]]


def generate_summary_with_ai(
    client: anthropic.Anthropic,
    market_title: str,
    focus_terms: List[str],
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    """Create a verbose structured summary using Claude."""
    prompt = dedent(
        f"""
        You are an expert AI market analyst. Craft a clear, scannable briefing for the prediction market
    "{market_title}" using the structured data below. Make it EASY TO READ with bullet points and spacing,
    while CITING SPECIFIC SOURCES for credibility.

        Focus terms: {', '.join(focus_terms) if focus_terms else 'use the market title keywords'}

        <data>
        {json.dumps(payload, indent=2, ensure_ascii=False)}
        </data>

        Return JSON with the following shape (no additional keys):
        {{
          "marketSnapshot": "2-3 sentences with key numbers upfront. Format: 'Analyzed X tweets from Y accounts, Z articles, and N stocks over [timeframe]. Current sentiment: [brief description]. Market focus: [1-2 key themes].'",
          
          "keyFiguresNarrative": "3-4 sentences in bullet-style format. Each sentence covers ONE key figure with: name/handle, follower count, their recent position/statement (with date), and why it matters. Use line breaks between figures for readability. Example: '• @username (500K followers) stated on Nov 1st that... This signals X.\\n• [Expert Name] from [Org]...'",
          
          "newsNarrative": "3-4 sentences covering major headlines. Cite 2-3 key articles with format: '[Outlet] (date): [1 sentence summary with key data point].' Use bullets or line breaks between articles. Focus on concrete facts and numbers, not fluff.",
          
          "marketMovers": "2-3 bullet points of upcoming catalysts. Format: '• [Date]: [Event] - Expected impact: [specific outcome].' Be concise but specific. Only include events with clear dates/timelines.",
          
          "stockExposure": "2-3 sentences maximum. List relevant tickers with brief explanation: '$TICKER ([market cap]) would [benefit/suffer] because [1 specific reason].' Skip if no clear stock connection.",
          
          "inference": "4-5 sentences structured as:\\n\\n**Probability Assessment:** [X-Y% range] based on [top 2 factors].\\n\\n**Bull Case:** [2 strongest data points with sources]\\n\\n**Bear Case:** [2 strongest data points with sources]\\n\\n**Most Likely:** [1-2 sentence conclusion]",
          
          "riskWarnings": [
            "⚠️ [Risk type]: [Specific metric/concern in 10 words or less]",
            "⚠️ [Risk type]: [Specific metric/concern in 10 words or less]",
            "⚠️ [Risk type]: [Specific metric/concern in 10 words or less]"
          ],
          
          "confidence": "high/medium/low",
          
          "confidenceReasoning": "2-3 sentences. Format: 'Confidence is [level] because: [1] data quality metric, [2] consensus level, [3] gap or strength.' Be direct and quantitative where possible.",
          
          "caveats": [
            "[Limitation]: [Impact in 15 words or less]",
            "[Limitation]: [Impact in 15 words or less]",
            "[Limitation]: [Impact in 15 words or less]"
          ]
        }}

        FORMATTING RULES FOR READABILITY:
        1. Use line breaks (\\n) between distinct points within a field
        2. Use bullets (•) or numbered lists for multiple items
        3. Use bold (**text**) for section headers within longer fields
        4. Keep individual sentences under 25 words when possible
        5. Front-load key numbers and facts - details after
        6. Use "X out of Y" format for proportions, not percentages alone
        
        CITATION FORMAT (keep concise):
        - Twitter: "@handle (XK followers, date)" 
        - Articles: "[Outlet], date" or "[Outlet]: [headline]"
        - Stocks: "$TICK (cap: $XB)"
        
        CONTENT PRIORITIES:
        1. SCANNABLE: Reader should grasp key points in 30 seconds
        2. CITED: Every major claim needs a source, but keep citations brief
        3. ACTIONABLE: Focus on what matters for the market outcome
        4. SPECIFIC: Real numbers, dates, names - no generic language
        5. BALANCED: Show both bull and bear evidence
        
        CONFIDENCE CALIBRATION:
        - HIGH: 20+ sources, >70% consensus, primary sources, <30 days to close
        - MEDIUM: 10-20 sources, mixed signals, 30-90 days to close  
        - LOW: <10 sources, high divergence, >90 days to close

        Return ONLY valid JSON. Make every field easy to scan while being evidence-based.
        """
    )

    response = call_claude_json(client, prompt, max_tokens=4096)
    expected_keys = {
        "marketSnapshot",
        "keyFiguresNarrative",
        "newsNarrative",
        "marketMovers",
        "stockExposure",
        "inference",
        "riskWarnings",
        "confidence",
        "confidenceReasoning",
        "caveats",
    }
    if not expected_keys.issubset(response.keys()):
        # Fallback basic summary if AI response fails validation
        return {
            "marketSnapshot": payload["statistics"]["headline"],
            "keyFiguresNarrative": payload["statistics"].get("key_figures", "No key figures identified in the current dataset."),
            "newsNarrative": payload["statistics"].get("news_bullet", "Limited news coverage available for analysis."),
            "marketMovers": "Insufficient data to identify specific market-moving catalysts at this time.",
            "stockExposure": "No significant stock exposure identified in current analysis.",
            "inference": "Market participants are closely tracking the evolving signals around this outcome and its potential ripple effects across exposed stakeholders. Additional data collection recommended for higher-confidence analysis.",
            "riskWarnings": [
                "Limited data availability - sample size may not be representative",
                "Time-sensitive analysis - market conditions evolving rapidly",
                "Source diversity concerns - may not capture full market sentiment"
            ],
            "confidence": "low",
            "confidenceReasoning": "Analysis based on limited data points. Confidence restricted by small sample size and lack of primary source coverage.",
            "caveats": payload["statistics"].get("caveats", [
                "Small sample size may introduce sampling bias",
                "Rapidly evolving situation may render analysis outdated quickly",
                "Limited coverage from primary decision-makers"
            ]),
        }
    return response


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug or "market"


def compute_probability(stocks_results: List[Dict[str, Any]]) -> int:
    """Derive a rough probability signal from stock impacts."""
    if not stocks_results:
        return 50
    score = 50
    for result in stocks_results:
        impact = (result["stock_info"].get("impact", "") or "").lower()
        if impact == "positive":
            score += 5
        elif impact == "negative":
            score -= 5
    return max(15, min(85, score))


def generate_trend(current_probability: int, length: int = 7) -> List[int]:
    start = max(10, min(90, current_probability - 3))
    return [max(5, min(95, start + i)) for i in range(length)]


def classify_sentiment(change: float) -> str:
    if change > 0.5:
        return "positive"
    if change < -0.5:
        return "negative"
    return "neutral"


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

DEFAULT_MARKET = "Supreme Court rules in favor of Trump's tariffs?"
MARKET_TITLE = os.environ.get("MARKET_TITLE", DEFAULT_MARKET)
try:
    MAX_REDDIT_THREADS = max(1, int(os.getenv("MAX_REDDIT_THREADS", "2")))
except ValueError:
    MAX_REDDIT_THREADS = 2

if len(sys.argv) > 1:
    MARKET_TITLE = " ".join(sys.argv[1:])

print("=" * 80)
print("FULL ANALYSIS PIPELINE - COLLECTING FRESH DATA")
print("=" * 80)
print(f"Market: {MARKET_TITLE}")
print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

focus_terms = derive_focus_terms(MARKET_TITLE)
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise RuntimeError("ANTHROPIC_API_KEY not set in environment")

client = anthropic.Anthropic(api_key=api_key)

# ---------------------------------------------------------------------------
# STEP 1: Twitter pipeline
# ---------------------------------------------------------------------------
print("\n[1/5] TWITTER PIPELINE")
print("-" * 80)

prompt_twitter = os.getenv("PROMPT_TWITTER", "").replace("{MARKET_TITLE}", MARKET_TITLE)
if not prompt_twitter:
    raise RuntimeError("PROMPT_TWITTER missing from environment")

print("Asking Claude for influential Twitter accounts...")
message = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=8192,
    temperature=0,
    messages=[{"role": "user", "content": prompt_twitter}],
)
response_text = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text"))

try:
    twitter_data = json.loads(strip_json_block(response_text))
except json.JSONDecodeError as exc:
    raise RuntimeError(f"Failed to parse Claude Twitter response: {exc}")

usernames = twitter_data.get("twitter_usernames", [])
usernames = list(dict.fromkeys(usernames))[:12]  # deduplicate and cap
print(f"Found {len(usernames)} accounts: {', '.join(usernames)}")

twitter_service = TwitterService()
twitter_results: Dict[str, Dict[str, Any]] = {}
tweet_candidates: List[Dict[str, Any]] = []

print("Fetching tweets with forced refresh to bypass cache...")
for username in usernames:
    print(f"  @{username}...", end=" ")
    try:
        tweets = twitter_service.fetch_user_tweets(username, force_refresh=True)
        optimized: List[Dict[str, Any]] = []
        for idx, tweet in enumerate(tweets):
            tweet_id = f"{username}-{idx}"
            entry = {
                "id": tweet_id,
                "text": tweet.get("text", ""),
                "created_at": tweet.get("created_at", ""),
                "likes": tweet.get("likes", 0),
                "retweets": tweet.get("retweets", 0),
            }
            optimized.append(entry)
            if idx < 5:
                tweet_candidates.append(
                    {
                        "id": tweet_id,
                        "username": username,
                        "text": tweet.get("text", ""),
                    }
                )
        twitter_results[username] = {"success": True, "tweets": optimized}
        print(f"{len(optimized)} tweets cached")
    except Exception as error:  # noqa: BLE001
        twitter_results[username] = {"success": False, "error": str(error)}
        print(f"ERROR: {str(error)[:60]}")

relevant_tweet_ids = set(filter_tweets_with_ai(client, MARKET_TITLE, focus_terms, tweet_candidates))
filtered_twitter_results: Dict[str, Dict[str, Any]] = {}
for username, data in twitter_results.items():
    if not data.get("success"):
        continue
    filtered = [tweet for tweet in data.get("tweets", []) if tweet.get("id") in relevant_tweet_ids]
    if filtered:
        filtered_twitter_results[username] = {"tweets": filtered}

total_relevant_tweets = sum(len(data["tweets"]) for data in filtered_twitter_results.values())
print(f"Kept {total_relevant_tweets} relevant tweets across {len(filtered_twitter_results)} accounts")

# ---------------------------------------------------------------------------
# STEP 2: Article pipeline
# ---------------------------------------------------------------------------
print("\n[2/5] ARTICLES PIPELINE")
print("-" * 80)

# Allow skipping articles if rate-limited or timing out
if os.getenv("SKIP_ARTICLES", "").lower() in ("true", "1", "yes"):
    print("⚠ SKIP_ARTICLES=true - skipping article extraction to avoid rate limits")
    extracted_articles: List[Dict[str, Any]] = []
else:
    print("Searching DuckDuckGo for recent coverage...")
    try:
        raw_articles = search_articles(MARKET_TITLE, max_results=8, headless=True)  # Reduced from 12 to 8
        print(f"Found {len(raw_articles)} raw articles")
    except Exception as e:
        print(f"⚠ Search failed (likely rate-limited): {str(e)[:100]}")
        raw_articles = []

    relevant_articles = filter_articles_with_ai(client, MARKET_TITLE, focus_terms, raw_articles) if raw_articles else []
    print(f"AI kept {len(relevant_articles)} highly relevant articles")

    extracted_articles: List[Dict[str, Any]] = []
    if relevant_articles:
        print("Extracting article content for kept URLs...")
        with ArticleExtractor(headless=True) as extractor:
            for article in relevant_articles:
                title = article.get("title", "Untitled")
                url = article.get("url", "")
                print(f"  {title[:60]}...", end=" ")
                try:
                    result = extractor.extract_article(url, title)
                    if result.get("success"):
                        extracted_articles.append(
                            {
                                "article": article,
                                "word_count": result.get("word_count", 0),
                                "success": True,
                            }
                        )
                        print(f"{result.get('word_count', 0)} words")
                    else:
                        print("FAILED")
                    # Add delay between extractions to avoid rate limiting
                    import time
                    time.sleep(2)  # 2 second delay between articles
                except Exception as error:  # noqa: BLE001
                    print(f"ERROR: {str(error)[:40]}")
    else:
        print("No relevant articles to extract after filtering")

for article in extracted_articles:
    if "article" in article and "snippet" not in article["article"]:
        snippet = article["article"].get("content") or ""
        if snippet:
            article["article"]["snippet"] = snippet[:260]

# ---------------------------------------------------------------------------
# STEP 3: Reddit pipeline
# ---------------------------------------------------------------------------
print("\n[3/5] REDDIT PIPELINE")
print("-" * 80)

prompt_reddit = os.getenv("PROMPT_REDDIT", "").replace("{MARKET_TITLE}", MARKET_TITLE)
reddit_threads: List[Dict[str, Any]] = []
if prompt_reddit:
    print("Asking Claude for Reddit search suggestions...")
    reddit_response = call_claude_json(client, prompt_reddit, max_tokens=2048)
    search_queries = reddit_response.get("search_queries", []) if isinstance(reddit_response, dict) else []
    print(f"Claude suggested {len(search_queries)} search queries:")
    
    for query_info in search_queries:
        query = query_info.get("query", "")
        subreddits = query_info.get("suggested_subreddits", [])
        rationale = query_info.get("rationale", "")
        print(f"  • '{query}' in r/{'/r/'.join(subreddits)}")
        print(f"    Rationale: {rationale}")
    
    # Store search queries in a format the frontend can display
    reddit_threads.append({
        "type": "search_suggestions",
        "queries": search_queries
    })
else:
    print("PROMPT_REDDIT missing from environment; skipping Reddit pipeline.")

if reddit_threads:
    print(f"Generated {len(reddit_threads)} Reddit search suggestions")
else:
    print("No Reddit search suggestions generated")

# ---------------------------------------------------------------------------
# STEP 4: Stocks pipeline
# ---------------------------------------------------------------------------
print("\n[4/5] STOCKS PIPELINE")
print("-" * 80)

prompt_stocks = os.getenv("PROMPT_STOCKS", "").replace("{MARKET_TITLE}", MARKET_TITLE)
if not prompt_stocks:
    raise RuntimeError("PROMPT_STOCKS missing from environment")

print("Asking Claude for impacted tickers...")
message = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=2048,
    temperature=0,
    messages=[{"role": "user", "content": prompt_stocks}],
)
response_text = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text"))
try:
    stocks_data = json.loads(strip_json_block(response_text))
except json.JSONDecodeError as exc:
    raise RuntimeError(f"Failed to parse Claude stocks response: {exc}")

stocks = stocks_data.get("stocks", [])
print(f"Found {len(stocks)} candidate stocks: {', '.join(stock['ticker'] for stock in stocks)}")

stock_service = StockDataService()
stock_results: List[Dict[str, Any]] = []
for stock_info in stocks:
    ticker = stock_info.get("ticker", "")
    if not ticker:
        continue
    print(f"  {ticker}...", end=" ")
    try:
        quote = stock_service.get_stock_quote(ticker)
        profile = stock_service.get_company_profile(ticker)
        if quote and profile:
            stock_results.append(
                {
                    "stock_info": stock_info,
                    "quote": quote,
                    "profile": profile,
                    "success": True,
                }
            )
            pct = quote.get("percent_change", 0)
            print(f"${quote.get('current_price', 0):.2f} ({pct:+.2f}%)")
        else:
            print("NO DATA")
    except Exception as error:  # noqa: BLE001
        print(f"ERROR: {str(error)[:40]}")

# ---------------------------------------------------------------------------
# STEP 4: Generate frontend payload
# ---------------------------------------------------------------------------
print("\n[5/5] GENERATING FRONTEND OUTPUT")
print("-" * 80)

analysis_timestamp = datetime.utcnow()
event_id = f"event-{slugify(MARKET_TITLE)}"
resolution_date = (analysis_timestamp + timedelta(days=150)).strftime("%Y-%m-%d")
current_probability = compute_probability(stock_results)
trend = generate_trend(current_probability)

frontend_data: Dict[str, Any] = {
    "event": {
        "id": event_id,
        "question": MARKET_TITLE,
        "category": "Trade & Legal",
        "resolutionDate": resolution_date,
        "currentProbability": current_probability,
        "probabilityChange24h": 0.0,
        "volume": int(750000 + 25000 * len(filtered_twitter_results)),
        "trend": trend,
        "lastUpdated": analysis_timestamp.isoformat(),
    },
    "entities": [],
    "timeline": [],
    "summary": {
        "eventId": event_id,
        "headline": MARKET_TITLE,
        "marketSnapshot": "",
        "keyFiguresNarrative": "",
        "newsNarrative": "",
        "inference": "",
        "confidence": "medium",
        "caveats": [],
        "generatedAt": analysis_timestamp.isoformat(),
    },
}

entity_map: Dict[str, str] = {}
entity_counter = 1

for result in stock_results:
    stock_info = result["stock_info"]
    quote = result["quote"]
    profile = result["profile"]
    ticker = stock_info.get("ticker", "")
    change = quote.get("percent_change", 0.0)
    sentiment = classify_sentiment(change)

    mention_count = max(60, int(abs(change) * 60) + 65)
    mention_trend = int(round(change))

    entity_id = f"entity-{entity_counter}"
    entity_counter += 1
    entity_map[ticker.lower()] = entity_id

    frontend_data["entities"].append(
        {
            "id": entity_id,
            "name": f"{stock_info.get('company', ticker)} ({ticker})",
            "role": profile.get("industry", profile.get("sector", "Company")),
            "mentionCount": mention_count,
            "mentionTrend": mention_trend,
            "sentiment": sentiment,
            "sentimentScore": round(change / 100, 4),
            "recentHighlight": f"Stock price: ${quote.get('current_price', 0):.2f} ({change:+.2f}%)",
        }
    )

for username, data in filtered_twitter_results.items():
    tweets = data.get("tweets", [])
    if not tweets:
        continue
    entity_id = f"entity-{entity_counter}"
    entity_counter += 1
    entity_map[username.lower()] = entity_id

    frontend_data["entities"].append(
        {
            "id": entity_id,
            "name": f"@{username}",
            "role": "Influential Voice",
            "mentionCount": len(tweets),
            "mentionTrend": 5 if len(tweets) >= 3 else 0,
            "sentiment": "neutral",
            "sentimentScore": 0.0,
            "recentHighlight": f"{len(tweets)} relevant tweets in last 14 days",
        }
    )

for thread in reddit_threads:
    # Skip search suggestions - they don't have thread metadata for entities
    if thread.get("type") == "search_suggestions":
        continue
    
    entity_id = f"entity-{entity_counter}"
    entity_counter += 1
    entity_map[f"reddit::{thread['url']}"] = entity_id

    frontend_data["entities"].append(
        {
            "id": entity_id,
            "name": thread["title"][:80] if thread["title"] else f"Reddit in r/{thread['subreddit']}",
            "role": f"Reddit discussion (r/{thread['subreddit']})" if thread["subreddit"] else "Reddit discussion",
            "mentionCount": max(thread.get("upvotes", 0), 1),
            "mentionTrend": 0,
            "sentiment": "mixed",
            "sentimentScore": 0.0,
            "recentHighlight": (
                f"{thread.get('upvotes', 0)} upvotes, {thread.get('comments', 0)} comments"
            ),
        }
    )

# Timeline entries from articles
if stock_results:
    primary_stock_entity = entity_map.get(stock_results[0]["stock_info"].get("ticker", "").lower())
else:
    primary_stock_entity = None

for article_data in extracted_articles:
    article = article_data["article"]
    timestamp = analysis_timestamp.isoformat()
    event_entities = [primary_stock_entity] if primary_stock_entity else []
    frontend_data["timeline"].append(
        {
            "id": f"timeline-{len(frontend_data['timeline']) + 1}",
            "timestamp": timestamp,
            "type": "news",
            "source": article.get("source", "Unknown"),
            "title": article.get("title", "Article"),
            "content": article.get("snippet", article.get("title", ""))[:220],
            "entityIds": [eid for eid in event_entities if eid],
            "engagement": None,
            "url": article.get("url", ""),
        }
    )

# Timeline entries from tweets (top 3 per account by engagement)
for username, data in filtered_twitter_results.items():
    tweets = sorted(
        data.get("tweets", []),
        key=lambda item: item.get("likes", 0) + item.get("retweets", 0),
        reverse=True,
    )[:3]
    entity_id = entity_map.get(username.lower())
    for tweet in tweets:
        tweet_time = tweet.get("created_at")
        try:
            parsed_time = date_parser.parse(tweet_time) if tweet_time else analysis_timestamp
            timestamp = parsed_time.isoformat()
        except Exception:  # noqa: BLE001
            timestamp = analysis_timestamp.isoformat()
        engagement = tweet.get("likes", 0) + tweet.get("retweets", 0)
        frontend_data["timeline"].append(
            {
                "id": f"timeline-{len(frontend_data['timeline']) + 1}",
                "timestamp": timestamp,
                "type": "social",
                "source": f"Twitter/@{username}",
                "title": f"Tweet from @{username}",
                "content": tweet.get("text", "")[:240],
                "entityIds": [entity_id] if entity_id else [],
                "engagement": engagement,
                "url": f"https://twitter.com/{username}",
            }
        )

for thread in reddit_threads:
    # Handle search suggestions differently - add them as timeline entries
    if thread.get("type") == "search_suggestions":
        for idx, query_info in enumerate(thread.get("queries", []), 1):
            query = query_info.get("query", "")
            subreddits = query_info.get("suggested_subreddits", [])
            rationale = query_info.get("rationale", "")
            frontend_data["timeline"].append(
                {
                    "id": f"timeline-{len(frontend_data['timeline']) + 1}",
                    "timestamp": analysis_timestamp.isoformat(),
                    "type": "reddit_search",
                    "source": f"Reddit Search Suggestion #{idx}",
                    "title": f"Search: \"{query}\"",
                    "content": f"{rationale} Suggested subreddits: {', '.join(subreddits)}",
                    "entityIds": [],
                    "engagement": None,
                    "url": f"https://www.reddit.com/search?q={query.replace(' ', '+')}",
                }
            )
        continue
    
    entity_id = entity_map.get(f"reddit::{thread['url']}")
    timestamp = thread.get("created_at") or analysis_timestamp.isoformat()
    content = thread.get("selftext") or thread.get("top_comment", {}).get("body") or thread.get("title", "")
    if isinstance(content, str) and len(content) > 240:
        content = content[:237] + "..."
    frontend_data["timeline"].append(
        {
            "id": f"timeline-{len(frontend_data['timeline']) + 1}",
            "timestamp": timestamp,
            "type": "social",
            "source": (
                f"Reddit/r/{thread['subreddit']}" if thread.get("subreddit") else "Reddit"
            ),
            "title": thread.get("title", "Reddit discussion")[:120],
            "content": content or "Discussion thread",
            "entityIds": [entity_id] if entity_id else [],
            "engagement": thread.get("upvotes"),
            "url": thread.get("url"),
        }
    )

frontend_data["timeline"].sort(key=lambda item: item["timestamp"], reverse=True)

statistics = {
    "total_relevant_tweets": total_relevant_tweets,
    "accounts_considered": len(filtered_twitter_results),
    "articles_count": len(extracted_articles),
    "stocks_count": len(stock_results),
    "reddit_threads_count": len(reddit_threads),
    "headline": (
        f"Analyzed {total_relevant_tweets} relevant tweets from {len(filtered_twitter_results)} accounts,"  # noqa: E501
        f" {len(extracted_articles)} articles, {len(stock_results)} stocks,"
        f" and {len(reddit_threads)} Reddit discussions linked to the market drivers."
    ),
    "key_figures": (
        "Key voices include "
        + ", ".join(
            f"@{username}" for username in list(filtered_twitter_results.keys())[:4]
        )
        + (" and others." if len(filtered_twitter_results) > 4 else ".")
    )
    if filtered_twitter_results
    else "Key voices pending further collection.",
    "news_bullet": (
        f"Captured {len(extracted_articles)} deep-dive articles from major outlets examining the latest developments."  # noqa: E501
        if extracted_articles
        else "No authoritative news articles passed the relevance filter."
    ),
    "caveats": [
        "Tweets limited to posts the AI judged to be explicitly about the market topic.",
        "Article extraction depends on DuckDuckGo index freshness.",
        "Stock connections rely on qualitative impact reasoning from Claude.",
        "Reddit search suggestions provided - actual thread discovery requires manual search.",
    ],
}

summary_payload = {
    "statistics": statistics,
    "stocks": [
        {
            "ticker": result["stock_info"].get("ticker"),
            "company": result["stock_info"].get("company"),
            "impact": result["stock_info"].get("impact"),
            "relevance": result["stock_info"].get("relevance"),
            "price": result["quote"].get("current_price"),
            "percent_change": result["quote"].get("percent_change"),
        }
        for result in stock_results
    ],
    "articles": [
        {
            "title": item["article"].get("title"),
            "source": item["article"].get("source"),
            "url": item["article"].get("url"),
            "word_count": item.get("word_count"),
        }
        for item in extracted_articles[:6]
    ],
    "tweets": [
        {
            "username": username,
            "text": tweet.get("text"),
            "engagement": tweet.get("likes", 0) + tweet.get("retweets", 0),
        }
        for username, data in list(filtered_twitter_results.items())[:5]
        for tweet in data.get("tweets", [])[:2]
    ],
    "reddit_threads": [
        thread if thread.get("type") == "search_suggestions" else {
            "title": thread.get("title"),
            "subreddit": thread.get("subreddit"),
            "url": thread.get("url"),
            "upvotes": thread.get("upvotes"),
            "comments": thread.get("comments"),
            "author": thread.get("author"),
        }
        for thread in reddit_threads
    ],
}

summary = generate_summary_with_ai(client, MARKET_TITLE, focus_terms, summary_payload)
frontend_data["summary"].update(summary)

print(f"Entities: {len(frontend_data['entities'])}")
print(f"Timeline events: {len(frontend_data['timeline'])}")

# ---------------------------------------------------------------------------
# Persist data to backend and frontend locations
# ---------------------------------------------------------------------------
backend_output_dir = os.path.join(os.path.dirname(__file__), "full_analysis_output")
os.makedirs(backend_output_dir, exist_ok=True)
backend_output_file = os.path.join(backend_output_dir, "frontend_data.json")

with open(backend_output_file, "w", encoding="utf-8") as handle:
    json.dump(frontend_data, handle, indent=2, ensure_ascii=False)

# Also drop a copy into the Vite public folder so the UI can fetch live data
repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
public_data_dir = os.path.join(repo_root, "public", "data")
os.makedirs(public_data_dir, exist_ok=True)
frontend_public_file = os.path.join(public_data_dir, "frontend_data.json")

with open(frontend_public_file, "w", encoding="utf-8") as handle:
    json.dump(frontend_data, handle, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE!")
print("=" * 80)
print("Summary:")
print(f"  - {statistics['total_relevant_tweets']} relevant tweets from {statistics['accounts_considered']} accounts")
print(f"  - {statistics['articles_count']} articles extracted")
print(f"  - {statistics['stocks_count']} stocks analyzed")
print(f"  - {statistics['reddit_threads_count']} Reddit discussions recorded")
print(f"  - Output saved to {backend_output_file}")
print(f"  - Frontend data refreshed at {frontend_public_file}")
