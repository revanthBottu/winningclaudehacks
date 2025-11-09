"""
ScrapingDog Article Extraction Service
Extracts full article content using ScrapingDog API
Combined with NewsData.io for article discovery
"""

import os
import requests
from typing import List, Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv
from bs4 import BeautifulSoup
import time

# Load .env from backend directory
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class ScrapingDogService:
    """
    Extract article content using ScrapingDog API
    """
    
    def __init__(self):
        self.api_key = os.getenv("SCRAPINGDOG_API_KEY")
        if not self.api_key:
            raise ValueError("SCRAPINGDOG_API_KEY not found in .env file")
        
        self.base_url = "https://api.scrapingdog.com/scrape"
    
    def extract_article_content(self, url: str, max_retries: int = 2) -> Dict[str, Any]:
        """
        Extract full article content from URL using ScrapingDog
        
        Args:
            url: Article URL to extract
            max_retries: Number of retry attempts
            
        Returns:
            Dictionary with extracted content
        """
        params = {
            'api_key': self.api_key,
            'url': url,
            'dynamic': 'false',  # Set to 'true' if site uses JavaScript rendering
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.get(self.base_url, params=params, timeout=30)
                response.raise_for_status()
                
                # Parse HTML content
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract article content (common patterns)
                content = self._extract_article_text(soup)
                
                # Extract title if not provided
                title = soup.find('title')
                title_text = title.get_text().strip() if title else ''
                
                # Get meta description
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                description = meta_desc.get('content', '') if meta_desc else ''
                
                word_count = len(content.split()) if content else 0
                
                return {
                    'success': True,
                    'url': url,
                    'title': title_text,
                    'content': content,
                    'description': description,
                    'word_count': word_count,
                    'snippet': content[:500] if content else description[:500]
                }
                
            except requests.exceptions.RequestException as e:
                print(f"  ⚠️  ScrapingDog attempt {attempt + 1} failed: {str(e)[:100]}")
                if attempt < max_retries - 1:
                    time.sleep(2)  # Wait before retry
                continue
        
        return {
            'success': False,
            'url': url,
            'error': 'Failed to extract content'
        }
    
    def _extract_article_text(self, soup: BeautifulSoup) -> str:
        """
        Extract main article text from HTML
        Tries common article selectors
        """
        # Remove script, style, nav, footer elements
        for tag in soup.find_all(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            tag.decompose()
        
        # Try common article selectors in order of specificity
        selectors = [
            'article',
            '[class*="article-content"]',
            '[class*="post-content"]',
            '[class*="entry-content"]',
            '[class*="story-body"]',
            '[class*="article-body"]',
            'main',
            '[role="main"]',
        ]
        
        for selector in selectors:
            article = soup.select_one(selector)
            if article:
                # Get all paragraph text
                paragraphs = article.find_all('p')
                if paragraphs:
                    text = '\n\n'.join(p.get_text().strip() for p in paragraphs if p.get_text().strip())
                    if len(text) > 200:  # Minimum viable content
                        return text
        
        # Fallback: get all paragraphs from body
        paragraphs = soup.find_all('p')
        if paragraphs:
            text = '\n\n'.join(p.get_text().strip() for p in paragraphs if p.get_text().strip())
            return text
        
        return ''
    
    def extract_multiple_articles(
        self, 
        articles: List[Dict[str, Any]], 
        max_articles: int = 7,
        delay: float = 1.0,
        parallel: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Extract content from multiple article URLs
        Can run in parallel for faster extraction
        
        Args:
            articles: List of article dicts with 'url' field
            max_articles: Maximum articles to extract
            delay: Delay between requests (seconds) - only used if not parallel
            parallel: Use concurrent requests (faster but more API calls at once)
            
        Returns:
            List of articles with extracted content
        """
        extracted = []
        articles_to_process = articles[:max_articles]
        
        if parallel and len(articles_to_process) > 1:
            # Parallel extraction using threading
            import concurrent.futures
            
            def extract_with_retry(article_tuple):
                idx, article = article_tuple
                url = article.get('url')
                if not url:
                    return None
                
                result = self.extract_article_content(url)
                
                if result.get('success'):
                    article['content'] = result['content']
                    article['word_count'] = result['word_count']
                    article['snippet'] = result['snippet']
                    return (idx, article, result['word_count'])
                return None
            
            print(f"  Extracting {len(articles_to_process)} articles in parallel...")
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                # Submit all extractions
                futures = {
                    executor.submit(extract_with_retry, (i, article)): i 
                    for i, article in enumerate(articles_to_process)
                }
                
                # Collect results as they complete
                for future in concurrent.futures.as_completed(futures):
                    result = future.result()
                    if result:
                        idx, article, word_count = result
                        extracted.append(article)
                        print(f"    ✓ [{len(extracted)}/{len(articles_to_process)}] {article.get('title', '')[:50]}... ({word_count} words)")
                    else:
                        print(f"    ✗ Failed")
        else:
            # Sequential extraction (original method)
            for i, article in enumerate(articles_to_process):
                url = article.get('url')
                if not url:
                    continue
                
                print(f"  Extracting ({i+1}/{len(articles_to_process)}): {article.get('title', 'Untitled')[:50]}...")
                
                result = self.extract_article_content(url)
                
                if result.get('success'):
                    article['content'] = result['content']
                    article['word_count'] = result['word_count']
                    article['snippet'] = result['snippet']
                    extracted.append(article)
                    print(f"    ✓ Extracted {result['word_count']} words")
                else:
                    print(f"    ✗ Failed")
                
                # Rate limiting
                if i < len(articles_to_process) - 1:
                    time.sleep(delay)
        
        return extracted


def get_articles_with_scrapingdog(
    market_title: str,
    target_count: int = 6,
    days_back: int = 30
) -> List[Dict[str, Any]]:
    """
    Optimized hybrid approach: 
    1. NewsData.io finds URLs
    2. Claude filters based on NewsData snippets (FAST)
    3. ScrapingDog extracts ONLY the filtered articles (saves time)
    4. Claude summarizes for display
    
    Args:
        market_title: The market topic
        target_count: Target number of articles
        days_back: Days to look back
        
    Returns:
        List of articles with full content, filtered by Claude
    """
    import anthropic
    import json
    
    # Step 1: Use NewsData.io to find article URLs
    print("  Step 1: Finding articles with NewsData.io...")
    from newsdata_service import NewsDataService
    
    newsdata = NewsDataService()
    raw_articles = newsdata.fetch_articles(
        market_title,
        max_results=10,
        days_back=days_back
    )
    
    if not raw_articles:
        print("  No articles found from NewsData.io")
        return []
    
    print(f"  Found {len(raw_articles)} candidate URLs")
    
    # Step 2: FAST filter using NewsData descriptions (saves ScrapingDog requests)
    print(f"  Step 2: Pre-filtering with Claude Haiku (using descriptions only)...")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if anthropic_key and len(raw_articles) > target_count:
        # Quick filter based on title + description only
        article_list = []
        for i, article in enumerate(raw_articles):
            article_list.append({
                'index': i,
                'title': article['title'],
                'source': article['source'],
                'date': article.get('date', 'N/A'),
                'description': article.get('description', '')[:300]
            })
        
        filter_prompt = f"""Quick relevance check for: "{market_title}"

Rate each article 0-10. Keep only top 5 most relevant.

Return ONLY JSON array:
[{{"index": 0, "score": 8}}, ...]

Articles:
{json.dumps(article_list, indent=2)}"""
        
        try:
            client = anthropic.Anthropic(api_key=anthropic_key)
            response = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=500,  # Minimal tokens for speed
                messages=[{"role": "user", "content": filter_prompt}]
            )
            
            content = response.content[0].text.strip()
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                content = content.split('```')[1].split('```')[0].strip()
            
            scores = json.loads(content)
            scores.sort(key=lambda x: x.get('score', 0), reverse=True)
            
            # Keep only top 5 articles for extraction
            top_indices = [s['index'] for s in scores[:5] if s.get('score', 0) >= 5]
            raw_articles = [raw_articles[i] for i in top_indices if i < len(raw_articles)]
            
            print(f"  Pre-filtered to 5 articles (saves ScrapingDog requests)")
        except Exception as e:
            print(f"  ⚠️  Pre-filter failed: {str(e)[:100]}, extracting all")
    
    # Step 3: Use ScrapingDog to extract ONLY filtered articles (much faster!)
    print(f"  Step 3: Extracting {len(raw_articles)} filtered articles with ScrapingDog...")
    scraper = ScrapingDogService()
    extracted = scraper.extract_multiple_articles(
        raw_articles,
        max_articles=5,  # Extract exactly 5 articles
        delay=0.3,  # Faster delay since we're doing fewer requests
        parallel=True  # Use parallel extraction for speed
    )
    
    if not extracted:
        print("  No articles successfully extracted")
        return []
    
    print(f"  Successfully extracted {len(extracted)} articles")
    
    # Step 4: Final filtering with Claude using full content
    if not anthropic_key or len(extracted) == 0:
        return extracted
    
    print(f"  Step 4: Final filtering with Claude using full content...")
    
    # Build final filter prompt with full content
    article_list = []
    for i, article in enumerate(extracted):
        content = article.get('content', '')
        # Use first 1000 chars for final quality check
        content_preview = content[:1000] if content else article.get('description', '')
        
        article_list.append({
            'index': i,
            'title': article['title'],
            'source': article['source'],
            'content_preview': content_preview
        })
    
    final_prompt = f"""Final quality check for: "{market_title}"

Analyze FULL CONTENT. Only keep articles that:
- Directly address the market question
- Provide substantial analysis, data, or expert opinions
- Are genuinely useful for prediction

Rate 0-10. Keep ONLY articles scoring 7+.
If fewer than 3 score 7+, keep articles scoring 6+.

Return ONLY JSON:
[{{"index": 0, "score": 8, "reason": "Brief why"}}, ...]

Articles:
{json.dumps(article_list, indent=2)}"""
    
    try:
        client = anthropic.Anthropic(api_key=anthropic_key)
        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=600,
            messages=[{"role": "user", "content": final_prompt}]
        )
        
        content = response.content[0].text.strip()
        if '```json' in content:
            content = content.split('```json')[1].split('```')[0].strip()
        elif '```' in content:
            content = content.split('```')[1].split('```')[0].strip()
        
        scores = json.loads(content)
        scores.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        # Keep articles scoring 7+ (high quality)
        high_quality = [s for s in scores if s.get('score', 0) >= 7]
        
        # If we have fewer than 3 high-quality, include 6+ scores
        if len(high_quality) < 3:
            medium_quality = [s for s in scores if 6 <= s.get('score', 0) < 7]
            final_indices = [s['index'] for s in high_quality + medium_quality]
        else:
            final_indices = [s['index'] for s in high_quality]
        
        filtered_articles = [extracted[i] for i in final_indices if i < len(extracted)]
        
        print(f"  Final: {len(filtered_articles)} high-quality articles (from {len(extracted)} extracted)")
        return filtered_articles
        
    except Exception as e:
        print(f"  ⚠️  Final filter failed: {str(e)[:100]}, returning all extracted")
        return extracted


if __name__ == "__main__":
    import sys
    
    # Test the service
    market_title = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
                   "Will Donald Trump win the 2024 presidential election?"
    
    print(f"Testing ScrapingDog service for: {market_title}\n")
    
    try:
        scraper = ScrapingDogService()
        
        # Test with a sample article
        test_url = "https://www.coindesk.com/business/2024/11/08/bitcoin-btc-slides-below-100k/"
        
        print(f"Testing extraction from: {test_url}\n")
        result = scraper.extract_article_content(test_url)
        
        if result.get('success'):
            print(f"✓ Success!")
            print(f"  Title: {result.get('title', 'N/A')[:80]}")
            print(f"  Word count: {result.get('word_count', 0)}")
            print(f"  Content preview: {result.get('content', '')[:300]}...")
        else:
            print(f"✗ Failed: {result.get('error')}")
            
    except ValueError as e:
        print(f"\n⚠️  {e}")
        print("\nTo use ScrapingDog, add to your .env file:")
        print("SCRAPINGDOG_API_KEY=your_api_key_here")
        print("\nSign up at: https://www.scrapingdog.com/")
