"""
Simple Polymarket API Demo
Run this to see the API in action!
"""

from polymarket_api import PolymarketAPI


def print_separator(char="=", length=70):
    print(char * length)


def demo_search():
    """Demo: Search for markets"""
    print_separator()
    print("DEMO 1: Search for Markets")
    print_separator()
    
    api = PolymarketAPI()
    
    query = input("\nEnter search term (or press Enter for 'Trump'): ").strip()
    if not query:
        query = "Trump"
    
    print(f"\nSearching for '{query}'...")
    
    try:
        results = api.search_markets(query, limit=5)
        
        print(f"\n✓ Found {results['total']} markets\n")
        
        for i, market in enumerate(results['markets'], 1):
            print(f"{i}. {market['question']}")
            print(f"   Category: {market['category']}")
            print(f"   Volume: ${market['volume']:,.0f}")
            print(f"   URL: {market['url']}")
            
            if market['outcomes']:
                print(f"   Current Odds:")
                for outcome in market['outcomes']:
                    print(f"     • {outcome['title']}: {outcome['price']:.1f}%")
            print()
        
        return results['markets'][0] if results['markets'] else None
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return None


def demo_get_market(market_slug=None):
    """Demo: Get specific market"""
    print_separator()
    print("DEMO 2: Get Market Details")
    print_separator()
    
    api = PolymarketAPI()
    
    if not market_slug:
        market_slug = input("\nEnter market slug/URL/ID (or press Enter to skip): ").strip()
    
    if not market_slug:
        print("Skipping...")
        return
    
    print(f"\nFetching market: {market_slug}...")
    
    try:
        market = api.get_market(market_slug)
        
        print("\n✓ Market Found!\n")
        print(f"Question: {market['question']}")
        print(f"Description: {market['description'][:100]}...")
        print(f"\nStats:")
        print(f"  Volume: ${market['volume']:,.0f}")
        print(f"  Liquidity: ${market['liquidity']:,.0f}")
        print(f"  Status: {'Active' if market['active'] else 'Closed'}")
        print(f"  Ends: {market['endDate']}")
        
        print(f"\nOutcomes:")
        for outcome in market['outcomes']:
            print(f"  {outcome['title']}: {outcome['price']:.1f}%")
        
        print(f"\nURL: {market['url']}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


def demo_active_markets():
    """Demo: Get trending/active markets"""
    print_separator()
    print("DEMO 3: Active Markets")
    print_separator()
    
    api = PolymarketAPI()
    
    limit = input("\nHow many markets to show? (default 5): ").strip()
    limit = int(limit) if limit.isdigit() else 5
    
    print(f"\nFetching {limit} active markets...")
    
    try:
        markets = api.get_active_markets(limit=limit)
        
        print(f"\n✓ Found {len(markets)} active markets\n")
        
        for i, market in enumerate(markets, 1):
            print(f"{i}. {market['question'][:70]}")
            print(f"   Volume: ${market['volume']:,.0f} | "
                  f"Category: {market['category']}")
            
            if market['outcomes']:
                yes_outcome = market['outcomes'][0]
                print(f"   {yes_outcome['title']}: {yes_outcome['price']:.1f}%")
            print()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


def demo_convert_to_analytics():
    """Demo: Convert to analytics format"""
    print_separator()
    print("DEMO 4: Convert to Analytics Format")
    print_separator()
    
    api = PolymarketAPI()
    
    print("\nFetching a market to convert...")
    
    try:
        results = api.search_markets("election", limit=1)
        
        if not results['markets']:
            print("No markets found")
            return
        
        market = results['markets'][0]
        print(f"\n✓ Converting: {market['question']}\n")
        
        analytics = api.convert_to_analytics_data(market)
        
        print("Analytics Format:")
        print(f"\nEvent:")
        print(f"  Question: {analytics['event']['question']}")
        print(f"  Probability: {analytics['event']['currentProbability']:.1f}%")
        print(f"  Volume: ${analytics['event']['volume']:,.0f}")
        
        print(f"\nSummary:")
        print(f"  Headline: {analytics['summary']['headline']}")
        print(f"  Snapshot: {analytics['summary']['marketSnapshot']}")
        print(f"  Confidence: {analytics['summary']['confidence']}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


def interactive_menu():
    """Interactive menu for demos"""
    api = PolymarketAPI()
    last_market = None
    
    while True:
        print("\n")
        print_separator("=")
        print("POLYMARKET API - INTERACTIVE DEMO")
        print_separator("=")
        print("\nChoose a demo:")
        print("  1. Search for markets")
        print("  2. Get market details")
        print("  3. View active markets")
        print("  4. Convert to analytics format")
        print("  5. Run all demos")
        print("  0. Exit")
        print()
        
        choice = input("Enter your choice (0-5): ").strip()
        
        if choice == "0":
            print("\nGoodbye! 👋")
            break
        elif choice == "1":
            last_market = demo_search()
        elif choice == "2":
            slug = last_market['slug'] if last_market else None
            demo_get_market(slug)
        elif choice == "3":
            demo_active_markets()
        elif choice == "4":
            demo_convert_to_analytics()
        elif choice == "5":
            demo_search()
            print("\n")
            demo_get_market()
            print("\n")
            demo_active_markets()
            print("\n")
            demo_convert_to_analytics()
        else:
            print("\n✗ Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        interactive_menu()
    except KeyboardInterrupt:
        print("\n\nInterrupted. Goodbye! 👋")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
