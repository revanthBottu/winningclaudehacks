"""
NewsData.io Article Service
Fast, free article fetching using NewsData.io API
Replaces slow Selenium-based web scraping
"""

import os
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
import anthropic
import json

# Load .env from backend directory
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class NewsDataService:
    """
    Fetch and filter news articles using NewsData.io API + Claude Haiku
    """
    
    def __init__(self):
        self.api_key = os.getenv("NEWSDATA_API_KEY")
        if not self.api_key:
            raise ValueError("NEWSDATA_API_KEY not found in .env file")
        
        self.base_url = "https://newsdata.io/api/1/news"
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    def _build_search_query(self, market_title: str) -> str:
        """
        Extract keywords from market title for better search
        Remove common words to focus on core topic
        """
        stop_words = {
            'will', 'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 
            'and', 'or', 'be', 'is', 'are', 'was', 'were', 'have', 'has',
            'by', 'from', 'with', 'into', 'during', 'before', 'after'
        }
        
        # Extract meaningful keywords
        words = market_title.lower().split()
        keywords = [w.strip('?.,!') for w in words if w.lower() not in stop_words and len(w) > 2]
        
        # Join with spaces for better matching
        return ' '.join(keywords[:6])  # Limit to 6 most important keywords
    
    def fetch_articles(
        self, 
        market_title: str, 
        max_results: int = 10,
        days_back: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Fetch articles from NewsData.io API
        
        Args:
            market_title: The market/topic to search for
            max_results: Maximum articles to return (max 10 on free tier)
            days_back: Look back N days for articles (note: from_date not available on free tier)
            
        Returns:
            List of article dictionaries
        """
        query = self._build_search_query(market_title)
        
        params = {
            'apikey': self.api_key,
            'q': query,
            'language': 'en',
            'size': min(max_results, 10),  # API limit is 10
            'prioritydomain': 'top'  # Prioritize major news sources
        }
        # Note: from_date is not available on free tier, so we filter by date after fetching
        
        print(f"  Searching NewsData.io: {query}")
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 'success':
                error_msg = data.get('results', {}).get('message', data.get('message', 'Unknown error'))
                print(f"  ❌ NewsData API error: {error_msg}")
                return []
            
            articles = []
            cutoff_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            
            for result in data.get('results', []):
                # Ensure required fields exist
                if not result.get('title') or not result.get('link'):
                    continue
                
                # Filter by date (since from_date param not available on free tier)
                pub_date = result.get('pubDate', '')[:10]
                if pub_date and pub_date < cutoff_date:
                    continue  # Skip old articles
                
                articles.append({
                    'title': result['title'],
                    'url': result['link'],
                    'source': result.get('source_id', 'Unknown'),
                    'date': pub_date,  # YYYY-MM-DD format
                    'description': result.get('description', '')[:500],  # Limit description length
                    'snippet': result.get('description', '')[:260],  # For compatibility
                    'content': result.get('content', result.get('description', ''))  # Full content if available
                })
            
            print(f"  Found {len(articles)} articles from NewsData.io")
            return articles
            
        except requests.exceptions.RequestException as e:
            print(f"  ❌ NewsData API request failed: {str(e)[:200]}")
            # Try to get error details from response
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    print(f"  Error details: {error_data}")
                except:
                    print(f"  Response text: {e.response.text[:200]}")
            return []
    
    def filter_articles_with_claude(
        self,
        market_title: str,
        articles: List[Dict[str, Any]],
        target_count: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Use Claude Haiku to filter articles for relevance
        Uses PROMPT_ARTICLES from .env for filtering criteria
        Analyzes both title AND content snippet for better filtering
        Fast and cheap - only costs ~$0.002 per call
        
        Args:
            market_title: The market topic
            articles: List of candidate articles
            target_count: Target number of articles to keep (5-7)
            
        Returns:
            Filtered list of most relevant articles
        """
        if not articles:
            return []
        
        if not self.anthropic_key:
            print("  ⚠️  ANTHROPIC_API_KEY not found, returning all articles")
            return articles[:target_count]
        
        # Get the main article prompt from .env (used for context/criteria)
        article_prompt = os.getenv("PROMPT_ARTICLES", "")
        
        # Build article candidate list with BOTH title and content snippet
        article_list = []
        for i, article in enumerate(articles):
            content = article.get('content') or article.get('description', '')
            snippet = content[:400] if content else ''  # Get more content for better analysis
            
            article_list.append({
                'index': i,
                'title': article['title'],
                'source': article['source'],
                'date': article.get('date', 'N/A'),
                'snippet': snippet  # Include content snippet for analysis
            })
        
        # Create filtering prompt that uses the criteria from PROMPT_ARTICLES
        # but adapted for scoring existing articles rather than searching
        filter_prompt = f"""You are filtering articles for a prediction market. Use the same strict relevance criteria as when searching for articles.

Market Title: "{market_title}"

CRITICAL FILTERING CRITERIA (from article search guidelines):
1. The headline AND body snippet must focus on the exact scenario, event, decision, or outcome described in the market title
2. Exclude articles that only mention the topic in passing or pivot to an unrelated angle  
3. Confirm the article analyzes drivers, probabilities, timelines, or consequences tied to the market
4. Derive required keywords, entities, and metrics from the market title
5. Confirm each article references at least two of those elements in the headline or body snippet
6. When relevance is uncertain, exclude the article

Rate each article's relevance on a 0-10 scale:
- 8-10: Directly analyzes this market's outcome with substantial focus
- 6-7: Relevant coverage but may be broader or less focused
- 4-5: Mentions topic but not the specific market scenario
- 0-3: Tangential or unrelated

Return ONLY a JSON array (no markdown, no explanation):
[{{"index": 0, "score": 8, "reason": "One sentence explaining relevance"}}, ...]

Articles to evaluate:
{json.dumps(article_list, indent=2)}"""

        try:
            client = anthropic.Anthropic(api_key=self.anthropic_key)
            
            model_name = "claude-3-5-haiku-20241022"
            print(f"  Filtering {len(articles)} articles with Claude Haiku...")
            print(f"  Using model: {model_name}")
            print(f"  Analyzing title + content snippets (up to 400 chars each)")
            
            response = client.messages.create(
                model=model_name,  # Cheap & fast model
                max_tokens=1000,  # Enough for detailed filtering
                messages=[{"role": "user", "content": filter_prompt}]
            )
            
            content = response.content[0].text.strip()
            
            # Extract JSON from response (handle markdown code blocks)
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                content = content.split('```')[1].split('```')[0].strip()
            
            scores = json.loads(content)
            
            # Sort by score to prioritize best articles
            scores.sort(key=lambda x: x.get('score', 0), reverse=True)
            
            # Filter articles with score >= 5 (somewhat relevant)
            # Prioritize score >= 7 (highly relevant) and >= 6 (relevant)
            highly_relevant = [
                s for s in scores 
                if isinstance(s.get('score'), (int, float)) and s.get('score', 0) >= 7
            ]
            moderately_relevant = [
                s for s in scores 
                if isinstance(s.get('score'), (int, float)) and 6 <= s.get('score', 0) < 7
            ]
            somewhat_relevant = [
                s for s in scores 
                if isinstance(s.get('score'), (int, float)) and 5 <= s.get('score', 0) < 6
            ]
            
            # Start with highly relevant, add others as needed to reach target
            selected = []
            for group in [highly_relevant, moderately_relevant, somewhat_relevant]:
                for item in group:
                    if len(selected) >= target_count:
                        break
                    if item['index'] < len(articles):
                        selected.append(articles[item['index']])
                if len(selected) >= target_count:
                    break
            
            # If we still don't have enough, take the top-scored ones
            if len(selected) < 3 and scores:
                for s in scores:
                    if len(selected) >= target_count:
                        break
                    if s['index'] < len(articles):
                        article = articles[s['index']]
                        if article not in selected:
                            selected.append(article)
            
            print(f"  AI kept {len(selected)} relevant articles (from {len(scores)} scored)")
            return selected
            
        except json.JSONDecodeError as e:
            print(f"  ⚠️  JSON parse error: {e}")
            print(f"  Response: {content[:200]}")
            return articles[:target_count]  # Fallback
        except Exception as e:
            print(f"  ⚠️  Claude filtering error: {str(e)[:100]}")
            return articles[:target_count]  # Fallback


def get_articles_newsdata(
    market_title: str,
    target_count: int = 6,
    days_back: int = 30
) -> List[Dict[str, Any]]:
    """
    Convenience function to fetch and filter articles
    Uses multiple search strategies to maximize article count
    
    Args:
        market_title: The market topic
        target_count: Target number of filtered articles (5-7)
        days_back: Days to look back for articles
        
    Returns:
        Filtered list of relevant articles
    """
    service = NewsDataService()
    all_articles = []
    seen_urls = set()
    
    # Strategy 1: Primary search with processed query
    raw_articles = service.fetch_articles(
        market_title,
        max_results=10,  # Max on free tier
        days_back=days_back
    )
    
    for article in raw_articles:
        if article['url'] not in seen_urls:
            all_articles.append(article)
            seen_urls.add(article['url'])
    
    # Strategy 2: If we got very few results, try simpler search
    if len(all_articles) < 5:
        # Try just the core topic without filtering words
        simple_query = ' '.join(market_title.split()[:4])  # First 4 words
        print(f"  Trying broader search: {simple_query}")
        
        backup_articles = service.fetch_articles(
            simple_query,
            max_results=10,
            days_back=days_back * 2  # Look back further
        )
        
        for article in backup_articles:
            if article['url'] not in seen_urls:
                all_articles.append(article)
                seen_urls.add(article['url'])
    
    if not all_articles:
        print("  ⚠️  No articles found from NewsData.io")
        return []
    
    # Filter with Claude Haiku
    filtered = service.filter_articles_with_claude(
        market_title,
        all_articles,
        target_count=target_count
    )
    
    return filtered


if __name__ == "__main__":
    import sys
    
    # Test the service
    market_title = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
                   "Will Donald Trump win the 2024 presidential election?"
    
    print(f"Testing NewsData service for: {market_title}\n")
    
    articles = get_articles_newsdata(market_title, target_count=6)
    
    print(f"\n{'='*80}")
    print(f"Final Results: {len(articles)} articles")
    print(f"{'='*80}\n")
    
    for i, article in enumerate(articles, 1):
        print(f"{i}. {article['title']}")
        print(f"   Source: {article['source']} | Date: {article['date']}")
        print(f"   URL: {article['url']}")
        print(f"   Description: {article.get('description', '')[:100]}...")
        print()
