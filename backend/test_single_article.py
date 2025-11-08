"""
Test with a single real article to verify full extraction
"""
from article_extractor import ArticleExtractor
import os

url = "https://www.bbc.com/news/articles/cx2lv47dlwvo"
title = "BBC News Article"

print(f"Extracting article from: {url}")
print("=" * 80)

with ArticleExtractor(headless=True) as extractor:
    result = extractor.extract_article(url, title)
    
    if result['success']:
        print(f"✓ SUCCESS!")
        print(f"Word count: {result['word_count']}")
        print(f"\nFull content:\n")
        print("-" * 80)
        print(result['content'])
        print("-" * 80)
        
        # Save to file
        output_dir = "test_single_article"
        filepath = extractor.save_article(result, output_dir)
        print(f"\n✓ Saved to: {filepath}")
    else:
        print(f"✗ FAILED: {result.get('error')}")
