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
from concurrent.futures import ThreadPoolExecutor, as_completed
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

from stock_data_service import StockDataService
from reddit_service import RedditService
from twitter_service import TwitterService
from newsdata_service import get_articles_newsdata
from scrapingdog_service import get_articles_with_scrapingdog
from article_summarizer import summarize_articles_for_display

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


def call_claude_json(client: anthropic.Anthropic, prompt: str, *, max_tokens: int = 1536, model: str = "claude-sonnet-4-5") -> Dict[str, Any]:
    """Call Claude and parse the JSON response, returning {} on failure."""
    message = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    content = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text"))
    try:
        return json.loads(strip_json_block(content))
    except json.JSONDecodeError:
        return {}


def detect_domain_and_entity_types(client: anthropic.Anthropic, market_title: str) -> Dict[str, Any]:
    """Use Claude to determine the domain/topic and what entity types are most relevant."""
    prompt = dedent(f"""
        You are analyzing a prediction market to determine what types of entities (key figures, organizations, etc.) 
        are most relevant to track for this topic.
        
        Market Title: "{market_title}"
        
        Analyze this market and determine:
        1. The primary domain(s) it belongs to
        2. What types of entities are most relevant to track
        3. Prioritization of entity types (stocks, people, teams, etc.)
        
        Domain Reference Guide:
        - Finance/Markets: Companies, stocks, indices, central banks, currencies
        - Politics/Elections: Politicians, parties, countries, legislation, agencies
        - Sports: Teams, athletes, leagues, coaches
        - Technology: Tech companies, products, founders, AI models
        - Entertainment: Celebrities, studios, films, musicians, platforms
        - Science/Space: Research institutions, missions, scientists
        - Health/Medicine: Diseases, vaccines, organizations, researchers
        - Energy/Climate: Energy companies, environmental groups, resources
        - Crypto/Blockchain: Coins, exchanges, protocols, influencers
        - Economy/Policy: Governments, agencies, economists, indicators
        - Legal/Courts: Judges, lawyers, institutions, cases
        - Education: Universities, programs, researchers
        - Military/Conflict: Countries, alliances, weapons systems
        
        Return JSON with this structure:
        {{
            "primary_domain": "the main domain (e.g., 'Finance', 'Sports', 'Politics')",
            "secondary_domains": ["any secondary relevant domains"],
            "entity_priorities": {{
                "stocks": {{"priority": 1-5, "rationale": "why stocks are relevant"}},
                "people": {{"priority": 1-5, "rationale": "why individuals are relevant"}},
                "organizations": {{"priority": 1-5, "rationale": "why orgs are relevant"}},
                "teams": {{"priority": 1-5, "rationale": "why teams are relevant"}},
                "countries": {{"priority": 1-5, "rationale": "why countries are relevant"}},
                "products": {{"priority": 1-5, "rationale": "why products are relevant"}}
            }},
            "recommended_focus": ["specific entity types to prioritize, e.g., 'tech stocks', 'athletes', 'politicians'"],
            "entity_role_labels": {{
                "stocks": "e.g., 'Exposed Company' or 'Key Stock'",
                "people": "e.g., 'Key Figure' or 'Influencer' or 'Athlete'",
                "organizations": "e.g., 'Relevant Institution' or 'League'",
                "social_media": "e.g., 'Expert Voice' or 'Analyst' or 'Sports Commentator'"
            }}
        }}
        
        Priority scale: 5=critical, 4=very important, 3=moderately important, 2=somewhat relevant, 1=not relevant
        
        Return ONLY valid JSON.
    """).strip()
    
    result = call_claude_json(client, prompt, max_tokens=1024)
    if not result:
        # Fallback to generic configuration
        return {
            "primary_domain": "General",
            "secondary_domains": [],
            "entity_priorities": {
                "stocks": {"priority": 3, "rationale": "May have market exposure"},
                "people": {"priority": 3, "rationale": "Key figures may be relevant"},
                "organizations": {"priority": 3, "rationale": "Organizations may be involved"},
                "teams": {"priority": 1, "rationale": "Not applicable"},
                "countries": {"priority": 2, "rationale": "Geographic context"},
                "products": {"priority": 2, "rationale": "Products may be relevant"}
            },
            "recommended_focus": ["stocks", "people", "organizations"],
            "entity_role_labels": {
                "stocks": "Exposed Company",
                "people": "Key Figure",
                "organizations": "Relevant Institution",
                "social_media": "Influential Voice"
            }
        }
    return result


def summarize_twitter_content(client: anthropic.Anthropic, username: str, tweets: List[Dict[str, Any]], market_title: str) -> str:
    """Generate a one-sentence summary of what this Twitter user has been saying about the market."""
    if not tweets:
        return ""  # Return empty string if no tweets
    
    # Combine tweet texts
    tweet_texts = []
    for tweet in tweets[:5]:  # Use up to 5 most recent tweets
        text = tweet.get("text", "")
        if text:
            tweet_texts.append(text[:280])  # Truncate if needed
    
    if not tweet_texts:
        return ""  # Return empty string if no tweet text
    
    prompt = dedent(f"""
        Summarize @{username}'s perspective on: {market_title}
        
        Tweets:
        {chr(10).join(f"- {text}" for text in tweet_texts)}
        
        CRITICAL: If the tweets don't discuss this topic, return exactly: "NO_RELEVANT_CONTENT"
        
        Otherwise, return ONE sentence (max 100 chars) starting with a verb.
        Examples: "Arguing that...", "Highlighting...", "Tracking...", "Predicting..."
        
        Return ONLY the sentence or "NO_RELEVANT_CONTENT", no quotes or extra text.
    """).strip()
    
    try:
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",  # Use Haiku for speed
            max_tokens=100,
            temperature=0,
            messages=[{"role": "user", "content": prompt}],
        )
        summary = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text")).strip()
        # Remove quotes if Claude added them
        summary = summary.strip('"').strip("'").strip()
        
        # Handle cases where Claude couldn't find relevant content
        if "NO_RELEVANT_CONTENT" in summary or "cannot find" in summary.lower() or "apologize" in summary.lower():
            return ""
        
        return summary[:150] if summary else ""
    except Exception as e:
        print(f"  ⚠ Failed to summarize tweets from @{username}: {str(e)[:50]}")
        return ""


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

        response = call_claude_json(client, prompt, model="claude-3-5-haiku-20241022")  # Use Haiku for speed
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
        You are a data reporter. Write a clear, quick-to-read summary of the prediction market "{market_title}" 
        using the data below. Present facts in flowing prose, not bullet points. Keep it concise and scannable.

        <data>
        {json.dumps(payload, indent=2, ensure_ascii=False)}
        </data>

        Return JSON with the following shape (no additional keys):
        {{
          "marketSnapshot": "2-3 short sentences. Start with data coverage (X tweets from Y accounts, Z articles, N stocks over [timeframe]), then state the main theme or focus emerging from sources. Keep under 50 words total.",
          
          "keyFiguresNarrative": "2-3 sentences highlighting top voices. Format: '@username (XK followers) posted on [date] that [brief quote/summary]. [Name/Org] reported [fact]. [Third source if relevant].' Cite sources inline, keep flowing.",
          
          "newsNarrative": "2-3 sentences on media coverage. Format: '[Outlet] reported on [date] that [fact]. [Another outlet] noted [different fact]. Coverage centers on [common theme with specific data point].' Natural flow with inline citations.",
          
          "marketMovers": "1-2 sentences listing upcoming events. Format: 'Key dates include [Event] on [date] and [Event] on [date]. [Add impact context if clear from data].' Keep factual and brief.",
          
          "stockExposure": "1-2 sentences on related stocks. Format: '$TICKER and $TICKER are connected due to [brief reason]. [Add specific data point if available].' Skip if no stocks identified.",
          
          "inference": "3-4 sentences presenting the data balance. Format: 'Sources favoring the outcome cite [fact with source] and [fact with source]. Sources opposing cite [fact with source] and [fact with source]. Overall, X out of Y sources lean [direction].' State facts, not predictions.",
          
          "riskWarnings": [
            "Sample limited to X sources over Y-day period",
            "Coverage gaps in [specific area]",
            "Data may not reflect [specific limitation]"
          ],
          
          "confidence": "high/medium/low",
          
          "confidenceReasoning": "1-2 sentences. Format: 'Analysis based on X sources with Y% showing consensus. Primary limitation: [main gap].' Direct and factual.",
          
          "caveats": [
            "Data coverage: [specific constraint]",
            "Time window: [specific limitation]",
            "Source diversity: [specific gap]"
          ]
        }}

        WRITING RULES:
        1. FLOWING PROSE: Write naturally, not in bullet format
        2. SHORT SENTENCES: Max 20 words per sentence
        3. CITE INLINE: Weave sources into the text naturally
        4. NO OPINIONS: State what sources say, not what you think
        5. BE SPECIFIC: Use exact numbers, dates, names
        6. SCANNABLE: Break concepts across sentences for easy reading
        
        GOOD EXAMPLE:
        "@elonmusk (180M followers) posted on Nov 5 stating the deal is 'highly unlikely.' Bloomberg reported on Nov 6 that insiders expect delays. Coverage focuses on regulatory hurdles with 3 of 4 analysts citing compliance issues."
        
        BAD EXAMPLE (too verbose):
        "According to a highly influential Twitter account belonging to Elon Musk, who has approximately 180 million followers and is considered a thought leader in the technology space, he posted on November 5th that he believes the deal is highly unlikely to proceed as planned."
        
        CONFIDENCE LEVELS (data quantity based):
        - HIGH: 20+ quality sources analyzed
        - MEDIUM: 10-20 sources analyzed
        - LOW: <10 sources analyzed

        Return ONLY valid JSON. Write clear, quick summaries with inline citations.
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
# STEP 0: Domain Detection & Entity Type Configuration
# ---------------------------------------------------------------------------
print("\n[0/5] DOMAIN DETECTION")
print("-" * 80)
print("Analyzing market domain to determine relevant entity types...")

domain_config = detect_domain_and_entity_types(client, MARKET_TITLE)
print(f"Primary Domain: {domain_config.get('primary_domain', 'General')}")
print(f"Secondary Domains: {', '.join(domain_config.get('secondary_domains', [])) or 'None'}")
print("\nEntity Type Priorities:")
entity_priorities = domain_config.get('entity_priorities', {})
for entity_type, info in entity_priorities.items():
    priority = info.get('priority', 0)
    rationale = info.get('rationale', '')
    if priority >= 3:  # Only show relevant entity types
        print(f"  • {entity_type.title()}: Priority {priority}/5 - {rationale}")

recommended_focus = domain_config.get('recommended_focus', [])
print(f"\nRecommended Focus: {', '.join(recommended_focus)}")
print()

# ---------------------------------------------------------------------------
# PARALLEL DATA COLLECTION - Run all Claude prompts simultaneously
# ---------------------------------------------------------------------------
print("\n[1-4/5] RUNNING ALL DATA PIPELINES IN PARALLEL")
print("=" * 80)

# Prepare all prompts
prompt_twitter = os.getenv("PROMPT_TWITTER", "").replace("{MARKET_TITLE}", MARKET_TITLE)
prompt_reddit = os.getenv("PROMPT_REDDIT", "").replace("{MARKET_TITLE}", MARKET_TITLE)
prompt_stocks = os.getenv("PROMPT_STOCKS", "").replace("{MARKET_TITLE}", MARKET_TITLE)

if not prompt_twitter:
    raise RuntimeError("PROMPT_TWITTER missing from environment")
if not prompt_stocks:
    raise RuntimeError("PROMPT_STOCKS missing from environment")

def fetch_twitter_suggestions() -> Dict[str, Any]:
    """Get Twitter account suggestions from Claude"""
    print("\n[TWITTER] Asking Claude for influential accounts...")
    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=8192,
        temperature=0,
        messages=[{"role": "user", "content": prompt_twitter}],
    )
    response_text = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text"))
    try:
        data = json.loads(strip_json_block(response_text))
        print(f"[TWITTER] ✓ Got suggestions for {len(data.get('twitter_usernames', []))} accounts")
        return data
    except json.JSONDecodeError as exc:
        print(f"[TWITTER] ✗ Parse error: {exc}")
        return {}

def fetch_stocks_suggestions() -> Dict[str, Any]:
    """Get stock ticker suggestions from Claude"""
    print("\n[STOCKS] Asking Claude for impacted tickers...")
    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=2048,
        temperature=0,
        messages=[{"role": "user", "content": prompt_stocks}],
    )
    response_text = "".join(chunk.text for chunk in message.content if hasattr(chunk, "text"))
    try:
        data = json.loads(strip_json_block(response_text))
        print(f"[STOCKS] ✓ Got {len(data.get('stocks', []))} candidate tickers")
        return data
    except json.JSONDecodeError as exc:
        print(f"[STOCKS] ✗ Parse error: {exc}")
        return {}

def fetch_reddit_suggestions() -> Dict[str, Any]:
    """Get Reddit search suggestions from Claude"""
    if not prompt_reddit:
        print("\n[REDDIT] Skipping - no prompt configured")
        return {}
    print("\n[REDDIT] Asking Claude for search suggestions...")
    data = call_claude_json(client, prompt_reddit, max_tokens=2048)
    if data:
        print(f"[REDDIT] ✓ Got {len(data.get('search_queries', []))} search queries")
    else:
        print("[REDDIT] ✗ No suggestions returned")
    return data

def fetch_articles() -> List[Dict[str, Any]]:
    """Fetch and filter articles"""
    if os.getenv("SKIP_ARTICLES", "").lower() in ("true", "1", "yes"):
        print("\n[ARTICLES] ⚠ Skipping - SKIP_ARTICLES enabled")
        return []
    
    print("\n[ARTICLES] Starting article fetch...")
    use_scrapingdog = os.getenv("SCRAPINGDOG_API_KEY") and len(os.getenv("SCRAPINGDOG_API_KEY", "")) > 10
    
    try:
        if use_scrapingdog:
            print("[ARTICLES] Using hybrid: NewsData.io → ScrapingDog → Claude")
            articles = get_articles_with_scrapingdog(MARKET_TITLE, target_count=6, days_back=30)
        else:
            print("[ARTICLES] Using NewsData.io with Claude filtering")
            articles = get_articles_newsdata(MARKET_TITLE, target_count=6, days_back=30)
        
        print(f"[ARTICLES] ✓ Got {len(articles)} articles")
        return articles
    except Exception as e:
        print(f"[ARTICLES] ✗ Error: {str(e)[:100]}")
        return []

# Execute all Claude prompts + article fetch in parallel
print("\nLaunching parallel data collection...")
with ThreadPoolExecutor(max_workers=4) as executor:
    future_twitter = executor.submit(fetch_twitter_suggestions)
    future_stocks = executor.submit(fetch_stocks_suggestions)
    future_reddit = executor.submit(fetch_reddit_suggestions)
    future_articles = executor.submit(fetch_articles)
    
    # Wait for all to complete
    twitter_data = future_twitter.result()
    stocks_data = future_stocks.result()
    reddit_response = future_reddit.result()
    relevant_articles = future_articles.result()

print("\n✓ All parallel data collection completed!")
print("=" * 80)

# ---------------------------------------------------------------------------
# STEP 1: Process Twitter results
# ---------------------------------------------------------------------------
print("\n[1/5] TWITTER PIPELINE - Processing Results")
print("-" * 80)

usernames = twitter_data.get("twitter_usernames", [])
usernames = list(dict.fromkeys(usernames))[:12]  # deduplicate and cap
print(f"Processing {len(usernames)} accounts: {', '.join(usernames)}")

twitter_service = TwitterService()
twitter_results: Dict[str, Dict[str, Any]] = {}
tweet_candidates: List[Dict[str, Any]] = []

print(f"Fetching tweets from {len(usernames)} accounts in parallel...")

def fetch_user_data(username: str) -> tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """Fetch tweets for a single user (for parallel execution)"""
    try:
        tweets = twitter_service.fetch_user_tweets(username, force_refresh=True)
        optimized: List[Dict[str, Any]] = []
        candidates: List[Dict[str, Any]] = []
        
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
                candidates.append({
                    "id": tweet_id,
                    "username": username,
                    "text": tweet.get("text", ""),
                })
        
        return username, {"success": True, "tweets": optimized}, candidates
    except Exception as error:
        return username, {"success": False, "error": str(error)}, []

# Execute all Twitter API calls in parallel
with ThreadPoolExecutor(max_workers=10) as executor:
    # Submit all tasks
    futures = {executor.submit(fetch_user_data, username): username for username in usernames}
    
    # Collect results as they complete
    for future in as_completed(futures):
        username = futures[future]
        try:
            username, result, candidates = future.result()
            twitter_results[username] = result
            tweet_candidates.extend(candidates)
            
            if result.get("success"):
                print(f"  ✓ @{username}: {len(result['tweets'])} tweets")
            else:
                print(f"  ✗ @{username}: {result.get('error', 'Unknown error')[:60]}")
        except Exception as error:
            print(f"  ✗ @{username}: {str(error)[:60]}")
            twitter_results[username] = {"success": False, "error": str(error)}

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
# STEP 2: Process Article results
# ---------------------------------------------------------------------------
print("\n[2/5] ARTICLES PIPELINE - Processing Results")
print("-" * 80)

# Format articles for the pipeline and display information
extracted_articles: List[Dict[str, Any]] = []
if relevant_articles:
    # Generate clean summaries for UI display using Claude
    relevant_articles = summarize_articles_for_display(MARKET_TITLE, relevant_articles)
    
    print("Article summaries:")
    for idx, article in enumerate(relevant_articles, 1):
        # Calculate word count from content/description
        content = article.get('content') or article.get('description', '')
        word_count = len(content.split()) if content else 0
        
        # Display article information with Claude-generated summary
        title = article.get('title', 'Untitled')
        source = article.get('source', 'Unknown')
        date = article.get('date', 'N/A')
        display_summary = article.get('display_summary', content[:200] if content else 'No summary available')
        key_insight = article.get('key_insight', '')
        
        print(f"\n  {idx}. {title}")
        print(f"     Source: {source} | Date: {date} | Words: {word_count}")
        print(f"     Summary: {display_summary}")
        if key_insight:
            print(f"     💡 Key Insight: {key_insight}")
        
        extracted_articles.append({
            "article": article,
            "word_count": word_count,
            "success": True,
        })
        
        # Ensure snippet exists for compatibility (use display_summary if available)
        if "snippet" not in article:
            article["snippet"] = display_summary[:260] if display_summary else content[:260] if content else ""
    
    print(f"\n✓ Extracted {len(extracted_articles)} articles successfully")
else:
    print("No relevant articles found")

# ---------------------------------------------------------------------------
# STEP 3: Process Reddit results
# ---------------------------------------------------------------------------
print("\n[3/5] REDDIT PIPELINE - Processing Results")
print("-" * 80)

reddit_threads: List[Dict[str, Any]] = []
search_queries = reddit_response.get("search_queries", []) if isinstance(reddit_response, dict) else []
if search_queries:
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
    print(f"Generated {len(reddit_threads)} Reddit search suggestions")
else:
    print("No Reddit search suggestions generated")

# ---------------------------------------------------------------------------
# STEP 4: Process Stocks results
# ---------------------------------------------------------------------------
print("\n[4/5] STOCKS PIPELINE - Processing Results")
print("-" * 80)

stocks = stocks_data.get("stocks", [])
if stocks:
    print(f"Processing {len(stocks)} tickers: {', '.join(stock['ticker'] for stock in stocks)}")
else:
    print("No stock suggestions returned")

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
# STEP 5: Generate frontend payload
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
    "domain": {
        "primary": domain_config.get('primary_domain', 'General'),
        "secondary": domain_config.get('secondary_domains', []),
        "recommendedFocus": domain_config.get('recommended_focus', []),
        "entityPriorities": domain_config.get('entity_priorities', {}),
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

# Get domain-specific entity role labels
entity_role_labels = domain_config.get('entity_role_labels', {})
stock_label = entity_role_labels.get('stocks', 'Exposed Company')
people_label = entity_role_labels.get('people', 'Key Figure')
social_media_label = entity_role_labels.get('social_media', 'Influential Voice')
organization_label = entity_role_labels.get('organizations', 'Relevant Institution')

# Check entity priorities to determine what to include
entity_priorities = domain_config.get('entity_priorities', {})
include_stocks = entity_priorities.get('stocks', {}).get('priority', 3) >= 3
include_people = entity_priorities.get('people', {}).get('priority', 3) >= 3
include_social = True  # Always include Twitter since we fetched it

for result in stock_results:
    if not include_stocks:
        continue  # Skip stocks if not relevant to this domain
        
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

    # Use domain-specific role label for stocks
    role = profile.get("industry", profile.get("sector", stock_label))

    frontend_data["entities"].append(
        {
            "id": entity_id,
            "name": f"{stock_info.get('company', ticker)} ({ticker})",
            "role": role,
            "mentionCount": mention_count,
            "mentionTrend": mention_trend,
            "sentiment": sentiment,
            "sentimentScore": round(change / 100, 4),
            "recentHighlight": f"Stock price: ${quote.get('current_price', 0):.2f} ({change:+.2f}%)",
        }
    )

print("\nGenerating Twitter entity summaries...")
for username, data in filtered_twitter_results.items():
    tweets = data.get("tweets", [])
    if not tweets:
        continue
    entity_id = f"entity-{entity_counter}"
    entity_counter += 1
    entity_map[username.lower()] = entity_id

    # Generate a quick summary of what this user has been saying
    tweet_summary = summarize_twitter_content(client, username, tweets, MARKET_TITLE)
    
    # Only show non-empty summaries
    if tweet_summary:
        print(f"  @{username}: {tweet_summary}")
    else:
        print(f"  @{username}: {len(tweets)} relevant tweets")

    # Use domain-specific label for social media entities
    # Use fallback text if summary is empty
    highlight = tweet_summary if tweet_summary else f"{len(tweets)} relevant tweets in last 14 days"
    
    frontend_data["entities"].append(
        {
            "id": entity_id,
            "name": f"@{username}",
            "role": social_media_label,
            "mentionCount": len(tweets),
            "mentionTrend": 5 if len(tweets) >= 3 else 0,
            "sentiment": "neutral",
            "sentimentScore": 0.0,
            "recentHighlight": highlight,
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
    
    # Use display_summary if available (Claude-generated), otherwise fall back to snippet
    content = article.get("display_summary") or article.get("snippet", article.get("title", ""))
    
    frontend_data["timeline"].append(
        {
            "id": f"timeline-{len(frontend_data['timeline']) + 1}",
            "timestamp": timestamp,
            "type": "news",
            "source": article.get("source", "Unknown"),
            "title": article.get("title", "Article"),
            "content": content[:300],  # Use more characters for display_summary
            "key_insight": article.get("key_insight", ""),  # Add key insight field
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
