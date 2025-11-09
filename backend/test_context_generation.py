"""
Test script for context generation system
Quick test using existing cached data
"""

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from context_generator import generate_full_analysis

# Test with MrBeast market
market_title = "# of views of next MrBeast video on day 1?"

print("Starting comprehensive context generation...")
print(f"Market: {market_title}")
print()

result = generate_full_analysis(market_title)

print()
print("=" * 80)
print("GENERATION COMPLETE!")
print("=" * 80)
print(f"✓ Entities identified: {len(result['frontend_data'].get('entities', []))}")
print(f"✓ Timeline events: {len(result['frontend_data'].get('timeline', []))}")
print(f"✓ Summary confidence: {result['frontend_data'].get('summary', {}).get('confidence', 'N/A')}")
print()
print("Output files saved to: context_generation_output/")
print("  - raw_context.json (all pipeline data)")
print("  - frontend_data.json (structured for frontend)")
print("  - summary.txt (human readable)")
