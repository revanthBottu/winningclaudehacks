"""
Test script to debug Polymarket scraping
Usage: 
    python test_scrape.py <url>              # Full data
    python test_scrape.py <url> --minimal    # Minimal data for web extension
"""
import sys
import json
import os
from datetime import datetime
from polymarket_scraper import PolymarketScraper

if len(sys.argv) < 2:
    print("Usage: python test_scrape.py <polymarket_url> [--minimal]")
    sys.exit(1)

url = sys.argv[1]
minimal = '--minimal' in sys.argv

print(f"\n{'='*60}")
print(f"Testing scrape for: {url}")
print(f"Mode: {'MINIMAL (web extension)' if minimal else 'FULL'}")
print('='*60)

scraper = PolymarketScraper()

try:
    data = scraper.scrape_market(url, minimal=minimal)
    
    # Create output directory if it doesn't exist
    output_dir = "scraper_output"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate filename from URL slug or timestamp
    slug = url.split('/')[-1].split('?')[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = "_minimal" if minimal else "_full"
    filename = f"{output_dir}/{slug}_{timestamp}{suffix}.json"
    
    # Save to JSON file
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Data saved to: {filename}")
    
    print("\n" + "="*60)
    print("SCRAPED DATA:")
    print("="*60)
    print(json.dumps(data, indent=2, default=str))
    
    print("\n" + "="*60)
    print("KEY FIELDS:")
    print("="*60)
    print(f"Question: {data.get('question')}")
    print(f"Description: {data.get('description', '')[:100]}..." if data.get('description') else "Description: N/A")
    
    # Check if we're in minimal mode to use correct field names
    if minimal:
        print(f"Volume: Not included in minimal mode")
        print(f"Liquidity: Not included in minimal mode")
    else:
        print(f"Volume: ${data.get('volume', 'N/A')}")
        print(f"Liquidity: ${data.get('liquidity', 'N/A')}")
    
    print(f"End Date: {data.get('end_date', 'N/A')}")
    print(f"Status: {data.get('status', 'Active')}")
    print(f"Category: {data.get('category', 'N/A')}")
    print(f"\nOutcomes:")
    
    for i, outcome in enumerate(data.get('outcomes', []), 1):
        title = outcome.get('title', 'Unknown')
        # In minimal mode, use 'probability', in full mode use 'price'
        prob = outcome.get('probability') if minimal else outcome.get('price', 0)
        change = outcome.get('price_change_24h', 'N/A')
        print(f"  {i}. {title}: {prob}% (24h change: {change})")
    
    print(f"\n✅ Full data saved to: {filename}")
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
