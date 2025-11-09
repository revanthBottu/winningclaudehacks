"""
Test script for Polymarket API
Run this to verify the API is working correctly
"""

from polymarket_api import PolymarketAPI


def main():
    print("=" * 70)
    print("POLYMARKET API TEST")
    print("=" * 70)
    
    api = PolymarketAPI()
    
    # Test 1: Search for markets
    print("\n1. Testing search functionality...")
    try:
        results = api.search_markets("Trump", limit=3)
        print(f"✓ Found {results['total']} markets")
        
        for i, market in enumerate(results['markets'], 1):
            print(f"\n   {i}. {market['question']}")
            print(f"      ID: {market['id']}")
            print(f"      Volume: ${market['volume']:,.0f}")
            print(f"      Category: {market['category']}")
            
            if market['outcomes']:
                print(f"      Outcomes:")
                for outcome in market['outcomes']:
                    print(f"        - {outcome['title']}: {outcome['price']:.1f}¢")
    except Exception as e:
        print(f"✗ Search failed: {e}")
    
    # Test 2: Get active markets
    print("\n2. Testing active markets...")
    try:
        active = api.get_active_markets(limit=5)
        print(f"✓ Found {len(active)} active markets")
        
        for i, market in enumerate(active, 1):
            print(f"\n   {i}. {market['question'][:60]}...")
            print(f"      Volume: ${market['volume']:,.0f}")
            print(f"      Liquidity: ${market['liquidity']:,.0f}")
            print(f"      Category: {market['category']}")
    except Exception as e:
        print(f"✗ Active markets failed: {e}")
    
    # Test 3: Universal getter
    print("\n3. Testing universal getter...")
    test_identifiers = [
        "Trump 2024",
        "election",
    ]
    
    for identifier in test_identifiers:
        try:
            market = api.get_market(identifier)
            print(f"✓ '{identifier}' -> {market['question'][:50]}...")
        except Exception as e:
            print(f"✗ '{identifier}' failed: {str(e)[:50]}...")
    
    # Test 4: URL parsing
    print("\n4. Testing URL parsing...")
    test_urls = [
        "https://polymarket.com/event/will-trump-win-2024",
        "https://polymarket.com/market/0x123abc",
    ]
    
    for url in test_urls:
        parsed = api.parse_polymarket_url(url)
        if parsed:
            print(f"✓ {url}")
            print(f"   Type: {parsed['type']}, Value: {parsed['value']}")
        else:
            print(f"✗ Failed to parse: {url}")
    
    # Test 5: Convert to analytics format
    print("\n5. Testing analytics conversion...")
    try:
        results = api.search_markets("election", limit=1)
        if results['markets']:
            market = results['markets'][0]
            analytics = api.convert_to_analytics_data(market)
            
            print(f"✓ Converted: {analytics['event']['question']}")
            print(f"   Probability: {analytics['event']['currentProbability']:.1f}%")
            print(f"   Summary: {analytics['summary']['marketSnapshot'][:60]}...")
    except Exception as e:
        print(f"✗ Conversion failed: {e}")
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
