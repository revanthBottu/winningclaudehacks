# 🎯 Polymarket API Integration - Complete Guide

## What You Have Now

A complete, production-ready Polymarket API client that can:

✅ Fetch market data by **URL**, **ID**, **slug**, or **search query**  
✅ Search for markets by keywords  
✅ Get active/trending markets  
✅ Access market details (volume, liquidity, odds, etc.)  
✅ Convert to your dashboard's data format  
✅ Works in both **Python** (backend) and **TypeScript** (frontend)

## 🚀 Quick Start (2 minutes)

### Option 1: Python (Recommended for Testing)

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run interactive demo
python demo_polymarket.py
```

### Option 2: Run Tests

```bash
cd backend
python test_polymarket_api.py
```

## 📖 Basic Usage

### Python

```python
from backend.polymarket_api import PolymarketAPI

api = PolymarketAPI()

# Get market by any identifier
market = api.get_market("will-trump-win-2024")

print(market['question'])
print(f"Volume: ${market['volume']:,.0f}")

for outcome in market['outcomes']:
    print(f"{outcome['title']}: {outcome['price']}%")
```

### TypeScript

```typescript
import { polymarketApi } from '@/lib/polymarketApi';

const market = await polymarketApi.getMarket('will-trump-win-2024');

console.log(market.question);
console.log(`Volume: $${market.volume.toLocaleString()}`);

market.outcomes.forEach(outcome => {
  console.log(`${outcome.title}: ${outcome.price}%`);
});
```

## 🎮 Interactive Demo

The best way to explore the API:

```bash
cd backend
python demo_polymarket.py
```

This gives you an interactive menu to:
1. Search for markets
2. Get market details
3. View active markets
4. Convert data to analytics format

## 📊 Common Examples

### Example 1: Search and Display

```python
api = PolymarketAPI()

results = api.search_markets("Trump", limit=5)

for market in results['markets']:
    print(f"{market['question']}")
    print(f"  Volume: ${market['volume']:,.0f}")
    print(f"  {market['outcomes'][0]['title']}: {market['outcomes'][0]['price']}%")
```

### Example 2: Get Market by URL

```python
url = "https://polymarket.com/event/will-donald-trump-win-the-2024-us-presidential-election"
market = api.get_market(url)

print(f"Question: {market['question']}")
print(f"Volume: ${market['volume']:,.0f}")
print(f"Status: {'Active' if market['active'] else 'Closed'}")
```

### Example 3: Monitor Market Changes

```python
import time

def monitor_market(identifier):
    api = PolymarketAPI()
    
    while True:
        market = api.get_market(identifier)
        yes_price = market['outcomes'][0]['price']
        
        print(f"{market['question']}: {yes_price:.1f}%")
        
        time.sleep(60)  # Check every minute

monitor_market("trump-2024")
```

### Example 4: Find High Volume Markets

```python
api = PolymarketAPI()

markets = api.get_active_markets(limit=50)

high_volume = sorted(
    [m for m in markets if m['volume'] > 1000000],
    key=lambda x: x['volume'],
    reverse=True
)

for market in high_volume[:10]:
    print(f"${market['volume']:,.0f} - {market['question']}")
```

## 🔧 API Methods

### Universal Getter (Recommended)

```python
# Works with ANY of these:
api.get_market("https://polymarket.com/event/some-market")  # URL
api.get_market("some-market-slug")                          # Slug
api.get_market("0x1234...")                                 # ID
api.get_market("Trump 2024")                                # Search
```

### Specific Methods

```python
# Search
api.search_markets("election", limit=10)

# By ID
api.get_market_by_id("0x...")

# By slug
api.get_market_by_slug("trump-2024")

# Active markets
api.get_active_markets(limit=20)

# By category
api.get_markets_by_category("Politics", limit=10)

# Price history
api.get_market_price_history("0x...", interval="1d")
```

## 📦 Market Data Structure

```python
{
  'id': '0x...',                          # Condition ID
  'question': 'Will Trump win 2024?',     # Market question
  'description': '...',                   # Full description
  'outcomes': [                           # Possible outcomes
    {
      'id': '0',
      'title': 'Yes',
      'price': 67.5,                      # Current price (0-100)
      'liquidity': 125000
    },
    # ... more outcomes
  ],
  'volume': 2450000,                      # Total volume in USD
  'liquidity': 125000,                    # Current liquidity
  'category': 'Politics',                 # Market category
  'endDate': '2024-11-05T00:00:00Z',     # Resolution date
  'active': True,                         # Is market active?
  'url': 'https://polymarket.com/...',   # Direct URL
  # ... more fields
}
```

## 🔄 Convert to Dashboard Format

```python
# Get Polymarket data
market = api.get_market("some-market")

# Convert to your dashboard's AnalyticsData format
analytics_data = api.convert_to_analytics_data(market)

# Now it has:
# - analytics_data['event']
# - analytics_data['entities']
# - analytics_data['timeline']
# - analytics_data['summary']
```

## 📁 Files Created

### Python (Backend)
- `backend/polymarket_api.py` - Main API client
- `backend/test_polymarket_api.py` - Automated tests
- `backend/demo_polymarket.py` - Interactive demo

### TypeScript (Frontend)
- `src/lib/polymarketApi.ts` - Main API client
- `src/lib/polymarketApiExample.ts` - Usage examples

### Documentation
- `POLYMARKET_API.md` - Complete API documentation
- `POLYMARKET_QUICKREF.md` - Quick reference guide
- `README_POLYMARKET.md` - This file

## 🎯 Next Steps

### 1. Test the API
```bash
cd backend
python demo_polymarket.py
```

### 2. Try Different Identifiers

```python
api = PolymarketAPI()

# URL
market = api.get_market("https://polymarket.com/event/...")

# Slug
market = api.get_market("will-trump-win-2024")

# Search
market = api.get_market("Trump election")
```

### 3. Explore Active Markets

```python
markets = api.get_active_markets(limit=10)

for market in markets:
    print(f"{market['question']}")
    print(f"  Volume: ${market['volume']:,.0f}")
```

### 4. Monitor a Market

```python
import time

market_slug = "your-market-here"

while True:
    market = api.get_market(market_slug)
    price = market['outcomes'][0]['price']
    print(f"Current: {price}%")
    time.sleep(60)
```

## 🐛 Troubleshooting

### Import Error
```bash
# Make sure you're in the backend directory
cd backend
pip install -r requirements.txt
```

### No Markets Found
- Check your search query
- Try a more general term
- Verify internet connection

### API Errors
- Check the market exists on Polymarket.com
- Try a different identifier
- Check logs for detailed errors

## 💡 Tips

1. **Use the universal getter** (`get_market()`) - it works with everything
2. **Start with search** to find the right market
3. **Cache results** in production to avoid repeated API calls
4. **Check market.active** before displaying
5. **Handle errors** gracefully - markets can be removed/archived

## 📞 Getting Help

1. **Run the demo**: `python demo_polymarket.py`
2. **Check examples**: Look at `test_polymarket_api.py`
3. **Read full docs**: See `POLYMARKET_API.md`
4. **Try interactive mode**: The demo has an interactive menu

## 🎉 Success Checklist

- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Demo runs successfully (`python demo_polymarket.py`)
- [ ] Can search for markets
- [ ] Can get market by URL/slug/search
- [ ] Can view active markets
- [ ] Data converts to analytics format

## 🚀 Production Tips

### Caching
```python
import time

cache = {}
CACHE_DURATION = 300  # 5 minutes

def get_cached_market(identifier):
    now = time.time()
    
    if identifier in cache:
        data, timestamp = cache[identifier]
        if now - timestamp < CACHE_DURATION:
            return data
    
    api = PolymarketAPI()
    data = api.get_market(identifier)
    cache[identifier] = (data, now)
    
    return data
```

### Error Handling
```python
def safe_get_market(identifier):
    api = PolymarketAPI()
    
    try:
        return api.get_market(identifier)
    except ValueError as e:
        print(f"Market not found: {e}")
        return None
    except Exception as e:
        print(f"API error: {e}")
        return None
```

### Rate Limiting
```python
import time

class RateLimitedAPI:
    def __init__(self):
        self.api = PolymarketAPI()
        self.last_call = 0
        self.min_interval = 1  # seconds
    
    def get_market(self, identifier):
        now = time.time()
        wait = self.min_interval - (now - self.last_call)
        
        if wait > 0:
            time.sleep(wait)
        
        self.last_call = time.time()
        return self.api.get_market(identifier)
```

---

**Ready to get started?** Run the interactive demo:

```bash
cd backend
python demo_polymarket.py
```

Enjoy! 🎉
