"""
Quick test of article extractor with real URLs
"""
from article_extractor import ArticleExtractor

# Test with real, current news article URLs (not homepages)
test_urls = [
    {
        "url": "https://www.bbc.com/news/articles/cx2lv47dlwvo",
        "title": "BBC Article"
    },
    {
        "url": "https://apnews.com/article/trump-united-states-government-congress-a8b5e3f3e3f3e3f3e3f3e3f3e3f3e3f3",
        "title": "AP News Article"
    },
    {
        "url": "https://www.nytimes.com/",
        "title": "NY Times"
    }
]

print("Testing Article Extractor with Real URLs")
print("=" * 80)

with ArticleExtractor(headless=False) as extractor:  # Not headless so we can see what's happening
    for i, article in enumerate(test_urls, 1):
        print(f"\n[{i}/{len(test_urls)}] Testing: {article['title']}")
        print(f"URL: {article['url']}")
        print("-" * 80)
        
        result = extractor.extract_article(article['url'], article['title'])
        
        if result['success']:
            print(f"✓ SUCCESS: Extracted {result['word_count']} words")
            print(f"First 200 chars: {result['content'][:200]}...")
        else:
            print(f"✗ FAILED: {result.get('error', 'Unknown error')}")
        
        print()

print("=" * 80)
print("Test complete")
