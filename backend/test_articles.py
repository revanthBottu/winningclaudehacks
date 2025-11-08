"""
Test script for article extraction pipeline
Tests the complete flow: Prompt Generation -> Claude AI -> Article Extraction

OPTIMIZATION:
- Minimal fields from Claude: title, url, source, date only
- Selenium extraction: main article text only (no nav/ads/footers)
- Token efficient: essential information for analysis
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
import anthropic

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from market_prompts import get_articles_prompt
from article_extractor import ArticleExtractor

# Load environment variables
load_dotenv()

def test_article_analysis():
    """
    Test the complete article analysis pipeline
    """
    # Test market
    market_title = "When will the Government shutdown end?"
    
    print("=" * 80)
    print(f"TESTING ARTICLE ANALYSIS PIPELINE")
    print(f"Market: {market_title}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 80)
    print()
    
    # Step 1: Generate Articles prompt
    print("STEP 1: Generating Articles Analysis Prompt")
    print("-" * 80)
    articles_prompt = get_articles_prompt(market_title)
    print(f"Prompt generated ({len(articles_prompt)} characters)")
    print()
    
    # Step 2: Send prompt to Claude
    print("STEP 2: Sending Prompt to Claude AI")
    print("-" * 80)
    
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY not found in .env file")
        return
    
    try:
        client = anthropic.Anthropic(api_key=api_key)
        
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=8192,
            messages=[{
                "role": "user",
                "content": articles_prompt
            }]
        )
        
        claude_response = message.content[0].text
        print(f"Claude response received ({len(claude_response)} characters)")
        print()
        
        # Parse JSON response
        try:
            claude_data = json.loads(claude_response)
            articles = claude_data.get('articles', [])
            print(f"Found {len(articles)} articles:")
            for article in articles:
                print(f"  - {article.get('title', 'Untitled')} ({article.get('source', 'Unknown')})")
            print()
        except json.JSONDecodeError:
            print("WARNING: Could not parse Claude response as JSON")
            articles = []
            claude_data = {"error": "Invalid JSON response"}
    
    except Exception as e:
        print(f"ERROR calling Claude API: {str(e)}")
        claude_response = f"ERROR: {str(e)}"
        claude_data = {"error": str(e)}
        articles = []
    
    # Step 3: Extract article content with Selenium
    print("STEP 3: Extracting Article Content with Selenium")
    print("-" * 80)
    
    extraction_results = []
    
    if articles:
        try:
            # Test with first 3 articles
            test_articles = articles[:3]
            print(f"Testing with first {len(test_articles)} articles...")
            print()
            
            with ArticleExtractor(headless=True) as extractor:
                for i, article in enumerate(test_articles, 1):
                    url = article.get('url', '')
                    title = article.get('title', 'Untitled')
                    
                    print(f"[{i}/{len(test_articles)}] {title}")
                    print(f"  URL: {url}")
                    
                    if not url:
                        print(f"  ✗ No URL provided")
                        extraction_results.append({
                            "article": article,
                            "success": False,
                            "error": "No URL provided"
                        })
                        print()
                        continue
                    
                    try:
                        result = extractor.extract_article(url, title)
                        
                        if result['success']:
                            print(f"  ✓ Extracted {result['word_count']} words")
                            
                            # Save to file
                            output_dir = "test_articles_output/articles"
                            filepath = extractor.save_article(result, output_dir)
                            print(f"  ✓ Saved to: {filepath}")
                            
                            extraction_results.append({
                                "article": article,
                                "success": True,
                                "word_count": result['word_count'],
                                "saved_to": filepath
                            })
                        else:
                            print(f"  ✗ Extraction failed: {result.get('error', 'Unknown error')}")
                            extraction_results.append({
                                "article": article,
                                "success": False,
                                "error": result.get('error', 'Unknown error')
                            })
                    except Exception as e:
                        print(f"  ✗ Error: {str(e)}")
                        extraction_results.append({
                            "article": article,
                            "success": False,
                            "error": str(e)
                        })
                    print()
        except Exception as e:
            print(f"ERROR initializing Article Extractor: {str(e)}")
            print("Skipping article extraction")
            print()
    else:
        print("No articles to extract (Claude did not return articles)")
        print()
    
    # Step 4: Save results
    print("STEP 4: Saving Results")
    print("-" * 80)
    
    output = {
        "test_info": {
            "market_title": market_title,
            "timestamp": datetime.now().isoformat(),
            "test_purpose": "Test complete pipeline: Prompt -> Claude -> Article Extraction"
        },
        "step_1_prompt": {
            "prompt": articles_prompt,
            "length": len(articles_prompt)
        },
        "step_2_claude": {
            "raw_response": claude_response,
            "parsed_data": claude_data,
            "articles_found": articles
        },
        "step_3_extraction": {
            "results": extraction_results,
            "total_articles_tested": len(extraction_results)
        }
    }
    
    # Save to JSON file
    output_dir = "test_articles_output"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "test_results.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Results saved to: {output_file}")
    
    # Save to readable text file
    text_file = os.path.join(output_dir, "test_results.txt")
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("ARTICLE ANALYSIS PIPELINE TEST RESULTS\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Market Title: {market_title}\n")
        f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 1: ARTICLES ANALYSIS PROMPT\n")
        f.write("-" * 80 + "\n")
        f.write(articles_prompt)
        f.write("\n\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 2: CLAUDE AI RESPONSE\n")
        f.write("-" * 80 + "\n")
        f.write(claude_response)
        f.write("\n\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 3: ARTICLE EXTRACTION RESULTS\n")
        f.write("-" * 80 + "\n")
        if extraction_results:
            for i, result in enumerate(extraction_results, 1):
                article = result['article']
                f.write(f"\nArticle {i}: {article.get('title', 'Untitled')}\n")
                f.write(f"  Source: {article.get('source', 'Unknown')}\n")
                f.write(f"  URL: {article.get('url', 'N/A')}\n")
                f.write(f"  Date: {article.get('published_date', 'N/A')}\n")
                if result['success']:
                    f.write(f"  ✓ Successfully extracted {result['word_count']} words\n")
                    f.write(f"  ✓ Saved to: {result['saved_to']}\n")
                else:
                    f.write(f"  ✗ Error: {result['error']}\n")
        else:
            f.write("No extraction results (no articles provided by Claude)\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("END OF TEST RESULTS\n")
        f.write("=" * 80 + "\n")
    
    print(f"Readable results saved to: {text_file}")
    print()
    
    # Print summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"✓ Prompt generated: {len(articles_prompt)} characters")
    print(f"✓ Claude API called: {len(claude_response)} characters response")
    print(f"✓ Articles identified: {len(articles)}")
    print(f"✓ Articles tested: {len(extraction_results)}")
    successful_extractions = sum(1 for r in extraction_results if r.get('success'))
    print(f"✓ Successful extractions: {successful_extractions}/{len(extraction_results)}")
    print()
    print(f"Results saved to:")
    print(f"  - {output_file} (JSON format)")
    print(f"  - {text_file} (Human-readable)")
    if successful_extractions > 0:
        print(f"  - test_articles_output/articles/ (Extracted article text files)")
    print()


if __name__ == "__main__":
    test_article_analysis()
