"""
Context Generation System
Combines Twitter, Articles, and Stocks data into a comprehensive context
Then uses Claude AI to generate structured output for the frontend
"""

import os
import sys
import json
from datetime import datetime
from typing import Any, Dict, List
from dotenv import load_dotenv
import anthropic

# Fix Windows encoding issues
if sys.platform == 'win32':
    reconfigure = getattr(sys.stdout, 'reconfigure', None)
    if callable(reconfigure):
        reconfigure(encoding='utf-8')

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from market_prompts import (
    get_twitter_prompt,
    get_articles_prompt,
    get_stocks_prompt,
    get_reddit_prompt,
)
from twitter_service import TwitterService
from web_search_service import search_articles
from article_extractor import ArticleExtractor
from stock_data_service import StockDataService
from reddit_service import RedditService

load_dotenv()


def _strip_json_block(text: str) -> str:
    """Remove Markdown fences that occasionally wrap Claude JSON."""
    stripped = text.strip()
    if stripped.startswith("```json"):
        stripped = stripped[7:]
    if stripped.startswith("```"):
        stripped = stripped[3:]
    if stripped.endswith("```"):
        stripped = stripped[:-3]
    return stripped.strip()


def _message_to_text(message: Any) -> str:
    """Concatenate text content blocks from an Anthropic response."""
    parts: List[str] = []
    for block in getattr(message, "content", []):
        text = getattr(block, "text", None)
        if text is None and isinstance(block, dict):
            text = block.get("text")
        if text:
            parts.append(text)
    return "".join(parts)


class ContextGenerator:
    """
    Generate comprehensive market analysis context from multiple sources
    """
    
    def __init__(self):
        self.anthropic_key = os.getenv('ANTHROPIC_API_KEY')
        if not self.anthropic_key:
            raise RuntimeError('ANTHROPIC_API_KEY not set in environment')
        self.client = anthropic.Anthropic(api_key=self.anthropic_key)
        self.twitter_service = TwitterService()
        self.stock_service = StockDataService()
        self.reddit_service = RedditService()
        
    def generate_full_context(self, market_title: str) -> Dict[str, Any]:
        """
        Generate full context from all 3 pipelines
        
        Args:
            market_title: The Polymarket prediction title
            
        Returns:
            Dict with twitter_data, articles_data, stocks_data
        """
        print("=" * 80)
        print(f"GENERATING COMPREHENSIVE CONTEXT")
        print(f"Market: {market_title}")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print("=" * 80)
        print()
        
        context = {
            'market_title': market_title,
            'generated_at': datetime.now().isoformat(),
            'twitter_data': None,
            'articles_data': None,
            'reddit_data': None,
            'stocks_data': None
        }
        
        # Pipeline 1: Twitter
        print("PIPELINE 1: TWITTER DATA")
        print("-" * 80)
        try:
            twitter_data = self._generate_twitter_context(market_title)
            context['twitter_data'] = twitter_data
            print(f"✓ Twitter: {len(twitter_data.get('accounts', []))} accounts, {twitter_data.get('total_tweets', 0)} tweets")
        except Exception as e:
            print(f"✗ Twitter pipeline failed: {str(e)}")
        print()
        
        # Pipeline 2: Articles
        print("PIPELINE 2: ARTICLES DATA")
        print("-" * 80)
        try:
            articles_data = self._generate_articles_context(market_title)
            context['articles_data'] = articles_data
            print(f"✓ Articles: {len(articles_data.get('articles', []))} extracted")
        except Exception as e:
            print(f"✗ Articles pipeline failed: {str(e)}")
        print()
        
        # Pipeline 3: Reddit
        print("PIPELINE 3: REDDIT DATA")
        print("-" * 80)
        try:
            reddit_data = self._generate_reddit_context(market_title)
            context['reddit_data'] = reddit_data
            print(f"✓ Reddit: {len(reddit_data.get('threads', []))} threads")
        except Exception as e:
            print(f"✗ Reddit pipeline failed: {str(e)}")
        print()

        # Pipeline 4: Stocks
        print("PIPELINE 4: STOCKS DATA")
        print("-" * 80)
        try:
            stocks_data = self._generate_stocks_context(market_title)
            context['stocks_data'] = stocks_data
            print(f"✓ Stocks: {len(stocks_data.get('stocks', []))} stocks")
        except Exception as e:
            print(f"✗ Stocks pipeline failed: {str(e)}")
        print()
        
        return context
    
    def _generate_twitter_context(self, market_title: str) -> Dict:
        """Generate Twitter context"""
        # Step 1: Get Claude to identify accounts
        prompt = get_twitter_prompt(market_title)
        
        message = self.client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=8192,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response = _message_to_text(message)
        try:
            data = json.loads(_strip_json_block(response))
        except json.JSONDecodeError as exc:
            raise RuntimeError("Claude returned malformed Twitter JSON") from exc
        usernames = data.get('twitter_usernames', [])
        
        # Step 2: Fetch tweets for ALL accounts (not just 3)
        accounts_data = []
        total_tweets = 0
        
        for username in usernames:
            try:
                tweets = self.twitter_service.fetch_user_tweets(username, force_refresh=True)
                
                # Get only tweets from last 2 weeks with text and date
                optimized_tweets = []
                for tweet in tweets:
                    if tweet.get('text') and tweet.get('date'):
                        optimized_tweets.append({
                            'text': tweet['text'],
                            'date': tweet['date']
                        })
                
                accounts_data.append({
                    'username': username,
                    'tweet_count': len(optimized_tweets),
                    'tweets': optimized_tweets
                })
                total_tweets += len(optimized_tweets)
            except Exception as e:
                print(f"  Warning: Could not fetch @{username}: {str(e)}")
        
        return {
            'usernames_identified': usernames,
            'accounts': accounts_data,
            'total_tweets': total_tweets
        }
    
    def _generate_articles_context(self, market_title: str) -> Dict:
        """Generate Articles context"""
        # Step 1: Search for articles
        article_urls = search_articles(market_title)
        
        # Step 2: Extract ALL articles (not just 5)
        extracted_articles = []

        with ArticleExtractor(headless=True) as extractor:
            for article in article_urls:
                try:
                    url = article.get('url', '')
                    result = extractor.extract_article(url)

                    if result.get('success') and result.get('content'):
                        extracted_articles.append({
                            'title': article.get('title', 'Unknown'),
                            'source': article.get('source', 'Unknown'),
                            'url': url,
                            'content': result.get('content', ''),
                            'word_count': result.get('word_count', 0)
                        })
                except Exception as e:
                    print(f"  Warning: Could not extract article: {str(e)}")
        
        return {
            'urls_found': len(article_urls),
            'articles': extracted_articles,
            'total_words': sum(a['word_count'] for a in extracted_articles)
        }
    
    def _generate_stocks_context(self, market_title: str) -> Dict:
        """Generate Stocks context"""
        # Step 1: Get Claude to identify stocks
        prompt = get_stocks_prompt(market_title)
        
        message = self.client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=8192,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response = _message_to_text(message)
        try:
            data = json.loads(_strip_json_block(response))
        except json.JSONDecodeError as exc:
            raise RuntimeError("Claude returned malformed stocks JSON") from exc
        stocks_identified = data.get('stocks', [])
        
        # Step 2: Fetch stock data for ALL stocks
        stocks_data = []
        
        for stock in stocks_identified:
            ticker = stock.get('ticker', '')
            try:
                result = self.stock_service.get_stock_data_full(ticker)
                
                if result.get('success'):
                    stocks_data.append({
                        'ticker': ticker,
                        'company': stock.get('company', 'Unknown'),
                        'impact': stock.get('impact', 'neutral'),
                        'relevance': stock.get('relevance', ''),
                        'data': result
                    })
            except Exception as e:
                print(f"  Warning: Could not fetch {ticker}: {str(e)}")
        
        return {
            'stocks_identified': len(stocks_identified),
            'stocks': stocks_data
        }
    
    def generate_frontend_summary(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use Claude to generate structured frontend-ready output
        
        Args:
            context: Full context from generate_full_context()
            
        Returns:
            Structured data matching frontend types (entities, timeline, summary)
        """
        print("=" * 80)
        print("GENERATING FRONTEND SUMMARY WITH CLAUDE AI")
        print("=" * 80)
        print()
        
        # Create comprehensive prompt for Claude
        summary_prompt = self._create_summary_prompt(context)
        
        # Call Claude to generate structured output
        
        message = self.client.messages.create(
            model="claude-3-5-haiku-20241022",  # Use Haiku
            max_tokens=8192,
            messages=[{"role": "user", "content": summary_prompt}]
        )
        
        response = _message_to_text(message)
        print(f"✓ Claude generated {len(response)} characters")
        print()
        
        # Parse Claude's response
        try:
            frontend_data = json.loads(response)
            print("✓ Successfully parsed frontend data")
            return frontend_data
        except json.JSONDecodeError:
            print("✗ Failed to parse JSON, returning raw response")
            return {"error": "Failed to parse JSON", "raw_response": response}
    
    def _generate_reddit_context(self, market_title: str) -> Dict:
        """Generate Reddit context"""
        prompt = get_reddit_prompt(market_title)
        message = self.client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response = _message_to_text(message)
        try:
            data = json.loads(_strip_json_block(response))
        except json.JSONDecodeError as exc:
            raise RuntimeError("Claude returned malformed Reddit JSON") from exc
        threads = data.get('threads', []) if isinstance(data, dict) else []

        collected_threads = []
        for thread_info in threads[:2]:
            url = thread_info.get('url')
            if not url:
                continue
            thread = self.reddit_service.fetch_thread(url)
            if not thread:
                continue
            collected_threads.append({
                'title': thread.title or thread_info.get('title', ''),
                'subreddit': thread.subreddit or thread_info.get('subreddit', ''),
                'url': thread.permalink,
                'author': thread.author,
                'upvotes': thread.upvotes or int(thread_info.get('upvotes', 0) or 0),
                'comments': thread.comments or int(thread_info.get('comments', 0) or 0),
                'created_at': thread.created_at_iso,
                'selftext': thread.selftext,
                'top_comment': thread.top_comment,
            })

        return {
            'threads_identified': len(threads),
            'threads': collected_threads
        }

    def _create_summary_prompt(self, context: Dict[str, Any]) -> str:
        """Create detailed prompt for Claude to generate frontend summary"""
        
        market_title = context['market_title']
        twitter_data = context.get('twitter_data', {})
        articles_data = context.get('articles_data', {})
        reddit_data = context.get('reddit_data', {})
        stocks_data = context.get('stocks_data', {})
        
        # Trim article content to first 500 words to avoid token limits
        if articles_data and 'articles' in articles_data:
            for article in articles_data['articles']:
                if 'content' in article and isinstance(article['content'], str):
                    words = article['content'].split()
                    if len(words) > 500:
                        article['content'] = ' '.join(words[:500]) + '...'
        
        prompt = f"""You are an expert market analyst. Given comprehensive context about a prediction market, generate a structured analysis for a frontend dashboard.

MARKET QUESTION: "{market_title}"

=== TWITTER DATA ===
{json.dumps(twitter_data, indent=2)}

=== ARTICLES DATA ===
{json.dumps(articles_data, indent=2)}

=== REDDIT DATA ===
{json.dumps(reddit_data, indent=2)}

=== STOCKS DATA ===
{json.dumps(stocks_data, indent=2)}

=== YOUR TASK ===
Analyze ALL this data and generate a JSON response with this EXACT structure:

{{
  "entities": [
    {{
      "id": "entity-1",
      "name": "Person or Organization Name",
      "role": "Their role (e.g., CEO, Federal Chair, Media Outlet)",
      "mentionCount": <number of times mentioned across all sources>,
      "mentionTrend": <percentage change, use your judgment>,
      "sentiment": "positive" | "negative" | "neutral" | "mixed",
      "sentimentScore": <-1.0 to 1.0>,
      "recentHighlight": "Brief summary of their most recent relevant activity or statement"
    }}
  ],
  "timeline": [
    {{
      "id": "timeline-1",
      "timestamp": "<ISO timestamp>",
      "type": "news" | "social" | "market",
      "source": "Source name (Twitter, Bloomberg, etc.)",
      "title": "Brief headline",
      "content": "2-3 sentence summary of the event/post/article",
      "entityIds": ["entity-1", "entity-2"],
      "engagement": <number if social media, null otherwise>,
      "url": "<URL if available>"
    }}
  ],
  "summary": {{
    "headline": "Compelling 10-15 word headline about market movement",
    "marketSnapshot": "2-3 sentences about current market state and recent movement",
    "keyFiguresNarrative": "Paragraph describing the key people/organizations involved and their positions/actions",
    "newsNarrative": "Paragraph summarizing the major news developments and article findings",
    "inference": "Your analytical conclusion about likely market direction with specific reasoning",
    "confidence": "high" | "medium" | "low",
    "caveats": ["Important caveat 1", "Important caveat 2", "Important caveat 3"]
  }}
}}

CRITICAL INSTRUCTIONS:
1. **Entities**: Identify 5-8 KEY people, organizations, or companies mentioned across ALL sources
   - Include stock tickers as entities (e.g., "Alphabet Inc (GOOG)")
   - Calculate mention counts by scanning all tweets, articles, and stock relevance
   - Determine sentiment based on context of mentions
   - Recent highlight should be their LATEST action/statement from the data

2. **Timeline**: Create 8-12 timeline events chronologically
   - Mix of tweets (social), articles (news), and stock movements (market)
   - Use actual timestamps from the data
   - Link to relevant entities using their IDs
   - Include engagement numbers for tweets
   - Keep content concise but informative

3. **Summary**: Provide comprehensive analysis
   - Headline should capture the market's current state/movement
   - Market snapshot: current probability movement, volume, key trends
   - Key figures: WHO is involved and WHAT they're doing/saying
   - News narrative: WHAT is being reported and from WHERE
   - Inference: YOUR analysis of what this means for the market
   - Confidence: based on data quality and consistency
   - Caveats: 3 important limitations or risks to your analysis

4. **Quality**:
   - Use REAL data from the context (names, quotes, numbers, timestamps)
   - Be specific and detailed, not generic
   - Maintain journalistic objectivity
   - Focus on the MOST impactful information

Return ONLY valid JSON, no additional text."""

        return prompt


def generate_full_analysis(market_title: str, output_dir: str = "context_generation_output") -> Dict[str, Any]:
    """
    Main function to generate complete analysis
    
    Args:
        market_title: The Polymarket prediction title
        output_dir: Directory to save results
        
    Returns:
        Complete analysis data
    """
    generator = ContextGenerator()
    
    # Step 1: Generate comprehensive context
    context = generator.generate_full_context(market_title)
    
    # Step 2: Generate frontend summary
    frontend_data = generator.generate_frontend_summary(context)
    
    # Step 3: Save results
    os.makedirs(output_dir, exist_ok=True)
    
    # Save raw context
    context_file = os.path.join(output_dir, "raw_context.json")
    with open(context_file, 'w', encoding='utf-8') as f:
        json.dump(context, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved raw context: {context_file}")
    
    # Save frontend data
    frontend_file = os.path.join(output_dir, "frontend_data.json")
    with open(frontend_file, 'w', encoding='utf-8') as f:
        json.dump(frontend_data, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved frontend data: {frontend_file}")
    
    # Save readable summary
    summary_file = os.path.join(output_dir, "summary.txt")
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write(f"MARKET ANALYSIS: {market_title}\n")
        f.write("=" * 80 + "\n\n")
        
        if 'summary' in frontend_data:
            summary = frontend_data['summary']
            f.write(f"HEADLINE: {summary.get('headline', 'N/A')}\n\n")
            f.write(f"MARKET SNAPSHOT:\n{summary.get('marketSnapshot', 'N/A')}\n\n")
            f.write(f"KEY FIGURES:\n{summary.get('keyFiguresNarrative', 'N/A')}\n\n")
            f.write(f"NEWS NARRATIVE:\n{summary.get('newsNarrative', 'N/A')}\n\n")
            f.write(f"INFERENCE:\n{summary.get('inference', 'N/A')}\n\n")
            f.write(f"CONFIDENCE: {summary.get('confidence', 'N/A').upper()}\n\n")
            f.write(f"CAVEATS:\n")
            for i, caveat in enumerate(summary.get('caveats', []), 1):
                f.write(f"  {i}. {caveat}\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write(f"Entities: {len(frontend_data.get('entities', []))}\n")
        f.write(f"Timeline Events: {len(frontend_data.get('timeline', []))}\n")
        f.write("=" * 80 + "\n")
    
    print(f"✓ Saved readable summary: {summary_file}")
    print()
    
    return {
        'context': context,
        'frontend_data': frontend_data
    }


if __name__ == "__main__":
    # Test with MrBeast market
    market = "# of views of next MrBeast video on day 1?"
    result = generate_full_analysis(market)
    
    print("=" * 80)
    print("ANALYSIS COMPLETE!")
    print("=" * 80)
    print(f"Entities: {len(result['frontend_data'].get('entities', []))}")
    print(f"Timeline: {len(result['frontend_data'].get('timeline', []))}")
    print(f"Summary confidence: {result['frontend_data'].get('summary', {}).get('confidence', 'N/A')}")
