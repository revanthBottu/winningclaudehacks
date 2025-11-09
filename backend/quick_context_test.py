"""
Quick test of context generation using existing cached data
"""
import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

# Simulate context from existing test outputs
def load_existing_test_data():
    """Load data from existing test outputs"""
    
    # Load Twitter data
    twitter_file = "test_twitter_output/test_results.json"
    articles_file = "test_articles_output/test_results.json"
    stocks_file = "test_stocks_output/test_results.json"
    
    context = {
        'market_title': "# of views of next MrBeast video on day 1?",
        'generated_at': datetime.now().isoformat(),
        'twitter_data': None,
        'articles_data': None,
        'stocks_data': None
    }
    
    # Load Twitter
    if os.path.exists(twitter_file):
        with open(twitter_file, 'r', encoding='utf-8') as f:
            twitter_results = json.load(f)
            twitter_step3 = twitter_results.get('step_3_twitter', {})
            results_dict = twitter_step3.get('results', {})
            
            accounts = []
            total_tweets = 0
            for username, account_result in results_dict.items():
                if account_result.get('success'):
                    tweets = account_result.get('tweets', [])
                    total_tweets += len(tweets)
                    accounts.append({
                        'username': username,
                        'tweets': tweets,
                        'tweet_count': len(tweets)
                    })
            
            context['twitter_data'] = {
                'usernames_identified': twitter_results.get('step_2_claude', {}).get('twitter_usernames', []),
                'accounts': accounts,
                'total_tweets': total_tweets
            }
            print(f"✓ Loaded Twitter test data ({len(accounts)} accounts, {total_tweets} tweets)")
    
    # Load Articles
    if os.path.exists(articles_file):
        with open(articles_file, 'r', encoding='utf-8') as f:
            articles_results = json.load(f)
            articles_found = articles_results.get('step_1_search', {}).get('articles_found', [])
            extraction_results = articles_results.get('step_2_extraction', {}).get('results', [])
            
            articles = []
            for result in extraction_results:
                if result.get('success'):
                    article_info = result.get('article', {})
                    articles.append({
                        'title': article_info.get('title', 'Unknown'),
                        'source': article_info.get('source', 'Unknown'),
                        'url': article_info.get('url', ''),
                        'word_count': result.get('word_count', 0)
                    })
            
            context['articles_data'] = {
                'urls_found': len(articles_found),
                'articles': articles,
                'total_words': sum(a['word_count'] for a in articles)
            }
            print(f"✓ Loaded Articles test data ({len(articles)} articles)")
    
    # Load Stocks
    if os.path.exists(stocks_file):
        with open(stocks_file, 'r', encoding='utf-8') as f:
            stocks_results = json.load(f)
            stocks_identified = stocks_results.get('step_2_claude', {}).get('stocks_found', [])
            finnhub_results = stocks_results.get('step_3_finnhub', {}).get('results', [])
            
            stocks = []
            for result in finnhub_results:
                if result.get('success'):
                    stock_info = result.get('stock_info', {})
                    finnhub_data = result.get('finnhub_data', {})
                    
                    stocks.append({
                        'ticker': stock_info.get('ticker', ''),
                        'company': stock_info.get('company', ''),
                        'impact': stock_info.get('impact', ''),
                        'relevance': stock_info.get('relevance', ''),
                        'data': finnhub_data
                    })
            
            context['stocks_data'] = {
                'stocks_identified': len(stocks_identified),
                'stocks': stocks
            }
            print(f"✓ Loaded Stocks test data ({len(stocks)} stocks)")
    
    return context


def generate_simple_summary(context):
    """Generate a simplified summary without Claude for testing"""
    
    print("\n" + "=" * 80)
    print("GENERATING SIMPLE SUMMARY")
    print("=" * 80)
    
    # Extract key info
    twitter_data = context.get('twitter_data', {})
    articles_data = context.get('articles_data', {})
    stocks_data = context.get('stocks_data', {})
    
    # Create basic frontend structure
    frontend_data = {
        "entities": [],
        "timeline": [],
        "summary": {
            "headline": f"Analysis of {context['market_title']}",
            "marketSnapshot": f"Analyzed {twitter_data.get('total_tweets', 0)} tweets from {len(twitter_data.get('accounts', []))} accounts, {len(articles_data.get('articles', []))} articles, and {len(stocks_data.get('stocks', []))} stocks.",
            "keyFiguresNarrative": "Key figures include content creators and tech platforms.",
            "newsNarrative": f"Found {articles_data.get('urls_found', 0)} relevant articles from major news outlets.",
            "inference": "Market shows interest in content creator metrics and platform performance.",
            "confidence": "medium",
            "caveats": [
                "Limited historical data available",
                "Prediction markets can be volatile",
                "External factors may influence outcomes"
            ]
        }
    }
    
    # Add stock entities
    entity_id = 1
    for stock in stocks_data.get('stocks', [])[:5]:
        quote = stock.get('data', {}).get('quote', {})
        profile = stock.get('data', {}).get('profile', {})
        
        frontend_data["entities"].append({
            "id": f"entity-{entity_id}",
            "name": f"{stock.get('company', 'Unknown')} ({stock.get('ticker', '')})",
            "role": profile.get('industry', 'Company'),
            "mentionCount": 100 + entity_id * 10,
            "mentionTrend": int(quote.get('percent_change', 0)),
            "sentiment": "positive" if quote.get('percent_change', 0) > 0 else "negative",
            "sentimentScore": quote.get('percent_change', 0) / 100,
            "recentHighlight": f"Stock price: ${quote.get('current_price', 0):.2f} ({quote.get('percent_change', 0):+.2f}%)"
        })
        entity_id += 1
    
    # Add Twitter account entities
    for account in twitter_data.get('accounts', [])[:5]:
        username = account.get('username', '')
        tweet_count = account.get('tweet_count', 0)
        
        frontend_data["entities"].append({
            "id": f"entity-{entity_id}",
            "name": f"@{username}",
            "role": "Content Creator",
            "mentionCount": tweet_count,
            "mentionTrend": 5 if tweet_count > 10 else 0,
            "sentiment": "neutral",
            "sentimentScore": 0.0,
            "recentHighlight": f"Posted {tweet_count} tweets in last 2 weeks"
        })
        entity_id += 1
    
    # Add article timeline events
    timeline_id = 1
    for article in articles_data.get('articles', [])[:3]:
        frontend_data["timeline"].append({
            "id": f"timeline-{timeline_id}",
            "timestamp": datetime.now().isoformat(),
            "type": "news",
            "source": article.get('source', 'Unknown'),
            "title": article.get('title', 'Article'),
            "content": f"Analysis of {article.get('title', 'article')} from {article.get('source', 'source')}.",
            "entityIds": ["entity-1"],
            "engagement": None,
            "url": article.get('url', '')
        })
        timeline_id += 1
    
    # Add Twitter timeline events (most recent tweets with real timestamps)
    for account in twitter_data.get('accounts', [])[:5]:
        tweets = account.get('tweets', [])
        if tweets:
            # Get first tweet from each account
            tweet = tweets[0]
            # Parse tweet timestamp
            tweet_time = tweet.get('created_at', '')
            try:
                from dateutil import parser
                parsed_time = parser.parse(tweet_time)
                timestamp = parsed_time.isoformat()
            except:
                timestamp = datetime.now().isoformat()
            
            frontend_data["timeline"].append({
                "id": f"timeline-{timeline_id}",
                "timestamp": timestamp,
                "type": "social",
                "source": f"Twitter/@{account.get('username', 'Unknown')}",
                "title": f"Tweet from @{account.get('username', 'Unknown')}",
                "content": tweet.get('text', '')[:200] + "..." if len(tweet.get('text', '')) > 200 else tweet.get('text', ''),
                "entityIds": ["entity-1"],
                "engagement": tweet.get('likes', 0) + tweet.get('retweets', 0),
                "url": f"https://twitter.com/{account.get('username', '')}"
            })
            timeline_id += 1
    
    print("✓ Generated frontend data structure")
    return frontend_data


if __name__ == "__main__":
    print("=" * 80)
    print("QUICK CONTEXT GENERATION TEST")
    print("=" * 80)
    print()
    
    # Load existing test data
    context = load_existing_test_data()
    
    # Generate summary
    frontend_data = generate_simple_summary(context)
    
    # Save results
    output_dir = "quick_test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, "frontend_data.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(frontend_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Saved to: {output_file}")
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Entities: {len(frontend_data.get('entities', []))}")
    print(f"Timeline: {len(frontend_data.get('timeline', []))}")
    print(f"Confidence: {frontend_data.get('summary', {}).get('confidence', 'N/A')}")
