# Polymarket API Integration

This project includes a complete Polymarket API client for fetching real market data.

## 📚 Available Implementations

### TypeScript/JavaScript (Frontend)
- **File**: `src/lib/polymarketApi.ts`
- **Usage**: Browser and Node.js
- **Features**: Full API access with TypeScript types

### Python (Backend)
- **File**: `backend/polymarket_api.py`
- **Usage**: Backend services
- **Features**: Full API access with type hints

## 🚀 Quick Start

### TypeScript

```typescript
import { polymarketApi } from '@/lib/polymarketApi';

// Get market by any identifier (URL, ID, slug, or search)
const market = await polymarketApi.getMarket('will-trump-win-2024');

console.log(market.question);
console.log(market.outcomes);
console.log(market.volume);
```

### Python

```python
from backend.polymarket_api import PolymarketAPI

api = PolymarketAPI()

# Get market by any identifier
market = api.get_market('will-trump-win-2024')

print(market['question'])
print(market['outcomes'])
print(market['volume'])
```

## 📖 API Methods

### Get Market (Universal)

Works with **any** identifier type:

```typescript
// By URL
await polymarketApi.getMarket('https://polymarket.com/event/some-market');

// By slug
await polymarketApi.getMarket('some-market-slug');

// By condition ID
await polymarketApi.getMarket('0x1234567890abcdef...');

// By search query
await polymarketApi.getMarket('Trump election');
```

### Search Markets

```typescript
const results = await polymarketApi.searchMarkets('Trump', 10);

console.log(results.total);
results.markets.forEach(market => {
  console.log(market.question);
});
```

### Get Active Markets

```typescript
const markets = await polymarketApi.getActiveMarkets(20);

markets.forEach(market => {
  console.log(`${market.question} - $${market.volume}`);
});
```

### Get Markets by Category

```typescript
const markets = await polymarketApi.getMarketsByCategory('Politics', 10);
```

### Get Market by ID

```typescript
const market = await polymarketApi.getMarketById('0x...');
```

### Get Market by Slug

```typescript
const market = await polymarketApi.getMarketBySlug('will-trump-win-2024');
```

### Parse Polymarket URL

```typescript
const parsed = polymarketApi.parsePolymarketUrl(
  'https://polymarket.com/event/some-market'
);

console.log(parsed); // { type: 'slug', value: 'some-market' }
```

### Get Price History

```typescript
const history = await polymarketApi.getMarketPriceHistory('0x...', 0);
```

## 📊 Data Structure

### PolymarketMarket

```typescript
{
  id: string;                    // Condition ID
  question: string;              // Market question
  description: string;           // Full description
  outcomes: [                    // Possible outcomes
    {
      id: string;
      title: string;             // "Yes", "No", etc.
      index: number;
      price: number;             // Current price (0-100)
      liquidity?: number;
    }
  ],
  endDate: string;               // Resolution date
  startDate: string;             // Market creation date
  category: string;              // "Politics", "Sports", etc.
  tags: string[];                // Additional tags
  volume: number;                // Total trading volume ($)
  liquidity: number;             // Current liquidity ($)
  active: boolean;               // Is market active?
  closed: boolean;               // Is market closed?
  archived: boolean;             // Is market archived?
  resolvedOutcome?: string;      // Winning outcome if resolved
  url: string;                   // Polymarket URL
  image?: string;                // Market image
  slug: string;                  // URL-friendly identifier
  createdAt: string;             // Creation timestamp
  updatedAt: string;             // Last update timestamp
}
```

## 🔄 Convert to Analytics Format

Convert Polymarket data to your app's AnalyticsData format:

```typescript
import { convertToAnalyticsData } from '@/lib/polymarketApi';

const market = await polymarketApi.getMarket('some-market');
const analyticsData = convertToAnalyticsData(market);

// Now compatible with your dashboard components
```

## 📝 Examples

See `src/lib/polymarketApiExample.ts` for comprehensive examples:

```bash
# Run examples (if using Node.js)
npx tsx src/lib/polymarketApiExample.ts
```

### Example 1: Search and Display

```typescript
const results = await polymarketApi.searchMarkets('election', 5);

for (const market of results.markets) {
  console.log(`\n${market.question}`);
  console.log(`Volume: $${market.volume.toLocaleString()}`);
  console.log(`Category: ${market.category}`);
  
  for (const outcome of market.outcomes) {
    console.log(`  ${outcome.title}: ${outcome.price}%`);
  }
}
```

### Example 2: Get Market Details

```typescript
const url = 'https://polymarket.com/event/will-trump-win-2024';
const market = await polymarketApi.getMarket(url);

console.log('Market Details:');
console.log('==============');
console.log(`Question: ${market.question}`);
console.log(`Description: ${market.description}`);
console.log(`Volume: $${market.volume.toLocaleString()}`);
console.log(`Liquidity: $${market.liquidity.toLocaleString()}`);
console.log(`Ends: ${new Date(market.endDate).toLocaleDateString()}`);
console.log(`Status: ${market.active ? 'Active' : 'Closed'}`);

console.log('\nCurrent Odds:');
market.outcomes.forEach(outcome => {
  console.log(`  ${outcome.title}: ${outcome.price.toFixed(1)}%`);
});
```

### Example 3: Monitor Multiple Markets

```typescript
const watchlist = [
  'will-trump-win-2024',
  'will-biden-run-2024',
  'recession-2024'
];

async function checkMarkets() {
  for (const slug of watchlist) {
    try {
      const market = await polymarketApi.getMarket(slug);
      const yesPrice = market.outcomes[0]?.price || 0;
      
      console.log(`${market.question}: ${yesPrice.toFixed(1)}%`);
    } catch (error) {
      console.log(`Failed to fetch: ${slug}`);
    }
  }
}

// Check every 5 minutes
setInterval(checkMarkets, 5 * 60 * 1000);
```

### Example 4: Find High Volume Markets

```typescript
const markets = await polymarketApi.getActiveMarkets(50);

const highVolume = markets
  .filter(m => m.volume > 1000000) // $1M+ volume
  .sort((a, b) => b.volume - a.volume)
  .slice(0, 10);

console.log('Top 10 High Volume Markets:');
highVolume.forEach((market, i) => {
  console.log(`${i + 1}. ${market.question}`);
  console.log(`   Volume: $${market.volume.toLocaleString()}`);
});
```

## 🔧 Python Examples

### Basic Usage

```python
from backend.polymarket_api import PolymarketAPI

api = PolymarketAPI()

# Search for markets
results = api.search_markets("Trump", limit=5)
for market in results['markets']:
    print(f"{market['question']}")
    print(f"  Volume: ${market['volume']:,.0f}")

# Get market by URL
market = api.get_market("https://polymarket.com/event/some-market")
print(market['question'])

# Get active markets
active = api.get_active_markets(limit=10)
for market in active:
    print(f"{market['question']} - ${market['volume']:,.0f}")
```

### Convert to Analytics Format

```python
market = api.get_market("will-trump-win-2024")
analytics_data = api.convert_to_analytics_data(market)

print(analytics_data['event']['question'])
print(analytics_data['summary']['marketSnapshot'])
```

### Run Tests

```bash
cd backend
python polymarket_api.py
```

## 🌐 API Endpoints Used

The service uses Polymarket's public APIs:

- **Gamma API**: `https://gamma-api.polymarket.com`
  - Market data and details
  - Price history
  
- **CLOB API**: `https://clob.polymarket.com`
  - Order book data
  
- **Strapi API**: `https://strapi-matic.poly.market`
  - Market search
  - Category browsing

## ⚠️ Important Notes

### Rate Limiting
- No official rate limits documented
- Be respectful with request frequency
- Implement caching for production use

### Data Freshness
- Market data updates in real-time
- Price history updated periodically
- Cache aggressively to avoid redundant requests

### Error Handling
- All methods include try-catch error handling
- Failed requests throw descriptive errors
- Check logs for detailed error messages

### CORS (Browser)
- Public APIs should work from browser
- If CORS issues occur, use backend proxy
- Or run requests from Node.js/backend

## 🎯 Use Cases

### 1. Live Dashboard
```typescript
async function updateDashboard() {
  const markets = await polymarketApi.getActiveMarkets(10);
  // Update UI with market data
}

setInterval(updateDashboard, 30000); // Every 30 seconds
```

### 2. Market Analysis
```typescript
const market = await polymarketApi.getMarket('some-market');
const history = await polymarketApi.getMarketPriceHistory(market.id);

// Analyze price trends
const volatility = calculateVolatility(history);
const momentum = calculateMomentum(history);
```

### 3. Alert System
```typescript
async function checkAlerts() {
  const market = await polymarketApi.getMarket('watched-market');
  const yesPrice = market.outcomes[0].price;
  
  if (yesPrice > 75) {
    sendAlert(`Market hit 75%: ${market.question}`);
  }
}
```

### 4. Data Collection
```python
# Collect data for analysis
api = PolymarketAPI()
markets = api.get_active_markets(limit=100)

# Save to database
for market in markets:
    save_to_db(market)
```

## 🔐 Privacy & Security

- ✅ Uses public APIs only
- ✅ No authentication required
- ✅ No personal data collected
- ✅ Read-only access
- ❌ Cannot place trades (by design)

## 🚧 Future Enhancements

- [ ] WebSocket support for real-time updates
- [ ] Historical data caching
- [ ] Advanced filtering and sorting
- [ ] Market comparison tools
- [ ] Price alerts and notifications
- [ ] Integration with trading APIs

## 📞 Support

For issues or questions:
- Check the example files
- Review error logs
- Test with known working markets
- Verify network connectivity

## 📄 License

This API client is provided as-is for educational and development purposes. Polymarket's data and APIs are subject to their own terms of service.
