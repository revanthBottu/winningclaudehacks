# Polymarket API - Quick Reference

## Installation

### Python
```bash
cd backend
pip install -r requirements.txt
```

### Test the API
```bash
cd backend
python test_polymarket_api.py
```

## Quick Examples

### Python (Backend)

```python
from backend.polymarket_api import PolymarketAPI

api = PolymarketAPI()

# 1. Search for markets
results = api.search_markets("Trump", limit=5)
for market in results['markets']:
    print(f"{market['question']} - ${market['volume']:,.0f}")

# 2. Get market by any identifier
market = api.get_market("https://polymarket.com/event/some-market")
# OR
market = api.get_market("some-market-slug")
# OR
market = api.get_market("Trump election")

# 3. Get active markets
markets = api.get_active_markets(limit=10)

# 4. Get market details
print(market['question'])
print(market['volume'])
for outcome in market['outcomes']:
    print(f"{outcome['title']}: {outcome['price']}%")
```

### TypeScript (Frontend)

```typescript
import { polymarketApi } from '@/lib/polymarketApi';

// 1. Search for markets
const results = await polymarketApi.searchMarkets('Trump', 5);

// 2. Get market by any identifier
const market = await polymarketApi.getMarket('some-market-slug');

// 3. Get active markets
const markets = await polymarketApi.getActiveMarkets(10);

// 4. Display market info
console.log(market.question);
console.log(`Volume: $${market.volume.toLocaleString()}`);
market.outcomes.forEach(o => {
  console.log(`${o.title}: ${o.price}%`);
});
```

## Common Use Cases

### 1. Get Market by URL
```python
url = "https://polymarket.com/event/will-trump-win-2024"
market = api.get_market(url)
```

### 2. Search and Filter
```python
results = api.search_markets("election", limit=20)
high_volume = [m for m in results['markets'] if m['volume'] > 1000000]
```

### 3. Monitor Market Changes
```python
market = api.get_market("some-market")
yes_price = market['outcomes'][0]['price']
print(f"Current odds: {yes_price}%")
```

### 4. Convert to Dashboard Format
```python
market = api.get_market("some-market")
dashboard_data = api.convert_to_analytics_data(market)
# Now compatible with your analytics dashboard
```

## API Reference

### Main Methods

| Method | Description | Example |
|--------|-------------|---------|
| `get_market(identifier)` | Universal getter | `api.get_market("trump")` |
| `search_markets(query, limit)` | Search markets | `api.search_markets("election", 10)` |
| `get_active_markets(limit, category)` | Get active markets | `api.get_active_markets(20)` |
| `get_market_by_id(id)` | Get by condition ID | `api.get_market_by_id("0x...")` |
| `get_market_by_slug(slug)` | Get by URL slug | `api.get_market_by_slug("trump-2024")` |

### Market Object

```python
{
  'id': str,                    # Condition ID
  'question': str,              # Market question
  'description': str,           # Description
  'outcomes': [                 # Outcomes
    {
      'id': str,
      'title': str,             # "Yes", "No", etc.
      'price': float,           # Current price (0-100)
      'liquidity': float
    }
  ],
  'volume': float,              # Trading volume
  'liquidity': float,           # Market liquidity
  'category': str,              # Category
  'endDate': str,               # Resolution date
  'active': bool,               # Is active?
  'url': str,                   # Polymarket URL
  # ... more fields
}
```

## Error Handling

```python
try:
    market = api.get_market("some-identifier")
except ValueError as e:
    print(f"Market not found: {e}")
except Exception as e:
    print(f"API error: {e}")
```

## Documentation

- Full docs: `POLYMARKET_API.md`
- Examples: `src/lib/polymarketApiExample.ts`
- Tests: `backend/test_polymarket_api.py`
