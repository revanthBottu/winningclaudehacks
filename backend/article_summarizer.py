"""
Article Summarizer for Polymarket Analysis
Uses Claude to create clean, formatted summaries of extracted articles
"""

import os
import anthropic
from typing import List, Dict, Any
from pathlib import Path
from dotenv import load_dotenv
import json

# Load .env
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


def summarize_articles_for_display(
    market_title: str,
    articles: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Use Claude to create clean, formatted summaries of articles for UI display
    
    Args:
        market_title: The market question
        articles: List of articles with full content
        
    Returns:
        Articles with added 'display_summary' field
    """
    if not articles:
        return []
    
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    if not anthropic_key:
        print("  ⚠️  No ANTHROPIC_API_KEY, skipping article summarization")
        return articles
    
    print(f"  Generating display summaries for {len(articles)} articles...")
    
    # Build article list with content for summarization
    article_list = []
    for i, article in enumerate(articles):
        content = article.get('content', '')
        # Use first 800 chars for summarization (faster, still good quality)
        content_preview = content[:800] if content else article.get('description', '')
        
        article_list.append({
            'index': i,
            'title': article.get('title', 'Untitled'),
            'source': article.get('source', 'Unknown'),
            'date': article.get('date', 'N/A'),
            'url': article.get('url', ''),
            'content': content_preview
        })
    
    prompt = f"""Create concise summaries for a prediction market dashboard.

Market: "{market_title}"

For each article, create:
1. 2 sentence summary with key market-relevant insight
2. One sentence key takeaway

Focus on: data, predictions, expert opinions, actionable insights

Return ONLY JSON:
[{{"index": 0, "display_summary": "2 sentences.", "key_insight": "1 sentence takeaway"}}, ...]

Articles:
{json.dumps(article_list, indent=2)}"""

    try:
        client = anthropic.Anthropic(api_key=anthropic_key)
        
        response = client.messages.create(
            model="claude-3-5-haiku-20241022",  # Fast & cheap
            max_tokens=800,  # Reduced from 1500 for speed
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text.strip()
        
        # Extract JSON
        if '```json' in content:
            content = content.split('```json')[1].split('```')[0].strip()
        elif '```' in content:
            content = content.split('```')[1].split('```')[0].strip()
        
        summaries = json.loads(content)
        
        # Add summaries to articles
        for summary in summaries:
            index = summary.get('index', -1)
            if 0 <= index < len(articles):
                articles[index]['display_summary'] = summary.get('display_summary', '')
                articles[index]['key_insight'] = summary.get('key_insight', '')
        
        print(f"  ✓ Generated {len(summaries)} article summaries")
        return articles
        
    except Exception as e:
        print(f"  ⚠️  Article summarization error: {str(e)[:100]}")
        # Fallback: use first 200 chars of content
        for article in articles:
            content = article.get('content', '') or article.get('description', '')
            article['display_summary'] = content[:200] + '...' if len(content) > 200 else content
            article['key_insight'] = article.get('title', 'No title')
        return articles


if __name__ == "__main__":
    # Test the summarizer
    test_articles = [
        {
            'title': 'Bitcoin Slides Below $100K as Fear Index Hits 21',
            'source': 'Analytics Insight',
            'date': '2025-11-07',
            'url': 'https://example.com/article1',
            'content': '''October ended with deep losses, marking the worst month for crypto in a decade. 
            Traders hoped November would bring recovery, but instead, about $1.7 billion in leveraged 
            positions were liquidated in a single day. Bitcoin fell near $99,949 as the Fear and Greed 
            Index dropped to 21, signaling extreme fear in the market. Analysts warn this could trigger 
            a deeper correction if support levels fail.'''
        },
        {
            'title': 'JP Morgan Predicts Bitcoin Could Hit $170K',
            'source': 'CoinDesk',
            'date': '2025-11-08',
            'url': 'https://example.com/article2',
            'content': '''JP Morgan analysts released a new report predicting Bitcoin could reach $170,000 
            if institutional adoption continues at current rates. The bank points to increasing ETF inflows 
            and corporate treasury allocations as key drivers. However, they caution that regulatory 
            uncertainty remains a significant headwind.'''
        }
    ]
    
    print("Testing article summarizer...\n")
    result = summarize_articles_for_display(
        "Will Bitcoin reach 100k in 2024",
        test_articles
    )
    
    print("\n" + "="*80)
    print("Results:")
    print("="*80 + "\n")
    
    for article in result:
        print(f"Title: {article['title']}")
        print(f"Display Summary: {article.get('display_summary', 'N/A')}")
        print(f"Key Insight: {article.get('key_insight', 'N/A')}")
        print()
