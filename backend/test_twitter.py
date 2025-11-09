"""
Test script for market analysis pipeline
Tests the complete flow: Prompt Generation -> Claude AI -> Twitter API

TOKEN OPTIMIZATION:
- Removed likes/retweets (unnecessary engagement metrics)
- Only keeping text and date for tweets
- Truncating tweets at 280 characters
- Storing ALL tweets from last 2 weeks (for later filtering by relevance)
- Result: Essential data only, ready for AI analysis
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
import anthropic

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from market_prompts import get_twitter_prompt, get_all_prompts
from twitter_service import TwitterService

# Load environment variables
load_dotenv()

def test_market_analysis():
    """
    Test the complete market analysis pipeline
    """
    # Test market
    market_title = "# of views of next MrBeast video on day 1?"
    
    print("=" * 80)
    print(f"TESTING MARKET ANALYSIS PIPELINE")
    print(f"Market: {market_title}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 80)
    print()
    
    # Step 1: Generate Twitter prompt
    print("STEP 1: Generating Twitter Analysis Prompt")
    print("-" * 80)
    twitter_prompt = get_twitter_prompt(market_title)
    print(f"Prompt generated ({len(twitter_prompt)} characters)")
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
                "content": twitter_prompt
            }]
        )
        
        claude_response = message.content[0].text
        print(f"Claude response received ({len(claude_response)} characters)")
        print()
        
        # Parse JSON response
        try:
            claude_data = json.loads(claude_response)
            twitter_usernames = claude_data.get('twitter_usernames', [])
            print(f"Found {len(twitter_usernames)} Twitter accounts:")
            for username in twitter_usernames:
                print(f"  - @{username}")
            print()
        except json.JSONDecodeError:
            print("WARNING: Could not parse Claude response as JSON")
            twitter_usernames = []
            claude_data = {"error": "Invalid JSON response"}
    
    except Exception as e:
        print(f"ERROR calling Claude API: {str(e)}")
        claude_response = f"ERROR: {str(e)}"
        claude_data = {"error": str(e)}
        twitter_usernames = []
    
    # Step 3: Fetch Twitter data
    print("STEP 3: Fetching Twitter Data")
    print("-" * 80)
    
    twitter_results = {}
    
    if twitter_usernames:
        try:
            twitter_service = TwitterService()
            
            # Test with ALL usernames (no limit)
            test_usernames = twitter_usernames
            print(f"Testing with all {len(test_usernames)} accounts...")
            print()
            
            for username in test_usernames:
                print(f"Fetching tweets for @{username}...")
                try:
                    tweets = twitter_service.fetch_user_tweets(username, force_refresh=True)
                    
                    # Optimize tweets - keep only essential fields, but save ALL tweets
                    optimized_tweets = []
                    for tweet in tweets:  # Save ALL tweets from last 2 weeks
                        optimized_tweets.append({
                            "text": tweet.get('text', 'N/A'),
                            "created_at": tweet.get('created_at', 'N/A')
                        })
                    
                    twitter_results[username] = {
                        "success": True,
                        "tweet_count": len(tweets),
                        "tweets": optimized_tweets  # All tweets, not just first 5
                    }
                    print(f"  ✓ Found {len(tweets)} tweets from last 2 weeks")
                except Exception as e:
                    twitter_results[username] = {
                        "success": False,
                        "error": str(e)
                    }
                    print(f"  ✗ Error: {str(e)}")
                print()
        except Exception as e:
            print(f"ERROR initializing Twitter service: {str(e)}")
            print("Skipping Twitter API calls (API key not configured)")
            print()
    else:
        print("No Twitter usernames to fetch (Claude did not return usernames)")
        print()
    
    # Step 4: Save results
    print("STEP 4: Saving Results")
    print("-" * 80)
    
    output = {
        "test_info": {
            "market_title": market_title,
            "timestamp": datetime.now().isoformat(),
            "test_purpose": "Test complete pipeline: Prompt -> Claude -> Twitter API"
        },
        "step_1_prompt": {
            "prompt": twitter_prompt,
            "length": len(twitter_prompt)
        },
        "step_2_claude": {
            "raw_response": claude_response,
            "parsed_data": claude_data,
            "usernames_found": twitter_usernames
        },
        "step_3_twitter": {
            "results": twitter_results,
            "total_accounts_tested": len(twitter_results)
        }
    }
    
    # Save to JSON file
    output_dir = "test_twitter_output"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "test_results.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Results saved to: {output_file}")
    
    # Save to readable text file
    text_file = os.path.join(output_dir, "test_results.txt")
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("MARKET ANALYSIS PIPELINE TEST RESULTS\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Market Title: {market_title}\n")
        f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 1: TWITTER ANALYSIS PROMPT\n")
        f.write("-" * 80 + "\n")
        f.write(twitter_prompt)
        f.write("\n\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 2: CLAUDE AI RESPONSE\n")
        f.write("-" * 80 + "\n")
        f.write(claude_response)
        f.write("\n\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 3: TWITTER API RESULTS\n")
        f.write("-" * 80 + "\n")
        if twitter_results:
            for username, result in twitter_results.items():
                f.write(f"\n@{username}:\n")
                if result['success']:
                    f.write(f"  ✓ Successfully fetched {result['tweet_count']} tweets\n")
                    f.write(f"  All tweets from last 2 weeks:\n")
                    for i, tweet in enumerate(result['tweets'], 1):
                        f.write(f"\n  Tweet {i}:\n")
                        # Truncate long tweets
                        tweet_text = tweet.get('text', 'N/A')
                        if len(tweet_text) > 280:
                            tweet_text = tweet_text[:280] + "..."
                        f.write(f"    Text: {tweet_text}\n")
                        f.write(f"    Date: {tweet.get('created_at', 'N/A')}\n")
                else:
                    f.write(f"  ✗ Error: {result['error']}\n")
        else:
            f.write("No Twitter results (no usernames provided by Claude)\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("END OF TEST RESULTS\n")
        f.write("=" * 80 + "\n")
    
    print(f"Readable results saved to: {text_file}")
    print()
    
    # Print summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"✓ Prompt generated: {len(twitter_prompt)} characters")
    print(f"✓ Claude API called: {len(claude_response)} characters response")
    print(f"✓ Twitter usernames identified: {len(twitter_usernames)}")
    print(f"✓ Twitter accounts tested: {len(twitter_results)}")
    successful_fetches = sum(1 for r in twitter_results.values() if r.get('success'))
    print(f"✓ Successful Twitter fetches: {successful_fetches}/{len(twitter_results)}")
    print()
    print(f"Results saved to:")
    print(f"  - {output_file} (JSON format)")
    print(f"  - {text_file} (Human-readable)")
    print()


if __name__ == "__main__":
    test_market_analysis()
