# Polymarket Chrome Extension - Technical Overview

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Polymarket.com                          │
│                    (User visits market)                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                   Content Script (content.js)                │
│  • Scrapes DOM for market data                              │
│  • Extracts: question, probabilities, volume, etc.          │
│  • Monitors for page changes (SPA navigation)               │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│              Background Worker (background.js)               │
│  • Receives raw data from content script                    │
│  • Transforms to AnalyticsData format                       │
│  • Stores in Chrome local storage                           │
│  • Manages communication with dashboard                     │
└────────────────────────┬────────────────────────────────────┘
                         │
                    ┌────┴────┐
                    ↓         ↓
         ┌──────────────┐  ┌──────────────────┐
         │    Popup     │  │   Dashboard App  │
         │ (popup.html) │  │   (React/Vite)   │
         │              │  │                  │
         │ • View data  │  │ • Receives via   │
         │ • Send to    │  │   message API    │
         │   dashboard  │  │ • Displays in    │
         │ • Raw JSON   │  │   new tab        │
         └──────────────┘  └──────────────────┘
```

## File Structure

```
extension/
├── manifest.json              # Chrome extension config
│   ├── Permissions: activeTab, storage, scripting
│   ├── Host permissions: polymarket.com
│   └── Content script injection rules
│
├── content.js                 # Runs on Polymarket pages
│   ├── extractPolymarketData() - Main scraping function
│   ├── sendMarketData() - Send to background
│   └── MutationObserver - Detect SPA navigation
│
├── background.js              # Service worker
│   ├── Message listener
│   ├── transformPolymarketData() - Data transformation
│   ├── sendToDashboard() - Dashboard communication
│   └── Chrome storage management
│
├── popup.html/js              # Extension popup UI
│   ├── Display current page status
│   ├── Show extracted data
│   ├── Manual extraction trigger
│   └── Send to dashboard button
│
└── icons/                     # Extension icons
    ├── icon16.png (toolbar)
    ├── icon48.png (management)
    └── icon128.png (store)

src/
├── lib/
│   └── polymarketExtension.ts # React integration service
│       ├── PolymarketExtensionService class
│       ├── Message listeners
│       ├── Chrome storage interface
│       └── Data subscription system
│
└── hooks/
    └── usePolymarketExtension.ts # React hook
        ├── Extension availability check
        ├── Data subscription
        ├── State management
        └── Data transformation
```

## Data Flow

### 1. Extraction Phase

**Trigger**: User visits Polymarket market page

```javascript
// content.js
function extractPolymarketData() {
  return {
    marketId: extractFromURL(),
    question: querySelector('h1[class*="title"]'),
    outcomes: querySelectorAll('[class*="outcome"]'),
    volume: extractVolume(),
    // ... more fields
  }
}
```

### 2. Message Passing

```javascript
// content.js → background.js
chrome.runtime.sendMessage({
  type: 'POLYMARKET_DATA_EXTRACTED',
  data: marketData
});

// background.js receives and processes
chrome.runtime.onMessage.addListener((request) => {
  if (request.type === 'POLYMARKET_DATA_EXTRACTED') {
    processAndStore(request.data);
  }
});
```

### 3. Transformation

```javascript
// background.js
function transformPolymarketData(raw) {
  return {
    event: {
      id: raw.marketId,
      question: raw.question,
      currentProbability: raw.outcomes[0].probability,
      // ... transform to app format
    },
    entities: [],
    timeline: [...],
    summary: {...}
  };
}
```

### 4. Storage

```javascript
// background.js
await chrome.storage.local.set({
  latestMarketData: rawData,
  dashboardData: transformedData,
  lastUpdate: new Date().toISOString()
});
```

### 5. Dashboard Integration

```javascript
// React App
const { latestData, hasNewData } = usePolymarketExtension();

useEffect(() => {
  if (hasNewData && latestData) {
    setImportedEvents(prev => [...prev, latestData]);
  }
}, [hasNewData, latestData]);
```

## Key Components

### Content Script Features

- **Multiple Selector Strategies**: Tries various CSS selectors to handle different Polymarket layouts
- **Dynamic Content Handling**: Waits for page load before extraction
- **SPA Navigation Detection**: Monitors URL changes with MutationObserver
- **Robust Error Handling**: Continues extraction even if some fields fail

### Background Worker Features

- **Data Transformation**: Converts Polymarket format to app's AnalyticsData format
- **Storage Management**: Persists data across browser sessions
- **Dashboard Communication**: Opens dashboard automatically if not open
- **Badge Notifications**: Shows visual indicator when new data available

### React Integration Features

- **Auto-subscription**: Automatically listens for extension messages
- **State Management**: Manages imported events separately from demo data
- **Type Safety**: Full TypeScript support with proper interfaces
- **Visual Indicators**: Shows extension status and import count

## Security & Privacy

### Permissions Required

```json
{
  "permissions": [
    "activeTab",      // Access current tab content
    "storage",        // Store data locally
    "scripting"       // Inject content scripts
  ],
  "host_permissions": [
    "https://polymarket.com/*"  // Only Polymarket
  ]
}
```

### Data Privacy

- ✅ Data stored locally in browser only
- ✅ No external server communication
- ✅ No tracking or analytics
- ✅ No personal data collection
- ✅ Only extracts public market information
- ✅ User controls when data is sent to dashboard

## Customization Points

### 1. Extraction Selectors

Edit `content.js` to update DOM selectors if Polymarket changes layout:

```javascript
const questionSelectors = [
  'h1[class*="title"]',
  'h1[class*="question"]',
  // Add new selectors here
];
```

### 2. Data Transformation

Modify `background.js` → `transformPolymarketData()` to change output format:

```javascript
function transformPolymarketData(data) {
  // Customize transformation logic
  return {
    event: { /* ... */ },
    entities: [ /* ... */ ],
    // ...
  };
}
```

### 3. Dashboard URL

Change target dashboard in `background.js`:

```javascript
const DASHBOARD_URL = 'http://localhost:5173'; // Update this
```

### 4. UI Styling

Customize popup appearance in `popup.html`:

```html
<style>
  /* Modify colors, fonts, layout */
  body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }
</style>
```

## Testing

### Unit Testing Content Script

```javascript
// In browser console on Polymarket page
chrome.runtime.sendMessage({type: 'EXTRACT_DATA'}, console.log);
```

### Check Storage

```javascript
// In extension popup console
chrome.storage.local.get(null, console.log);
```

### Verify Message Passing

```javascript
// In dashboard console
window.polymarketExtensionService.isExtensionAvailable();
window.polymarketExtensionService.requestData().then(console.log);
```

### Monitor Background Worker

1. Go to `chrome://extensions/`
2. Find extension
3. Click "service worker" link
4. Console opens with background logs

## Performance Considerations

- **Lazy Loading**: Content script waits 2s for dynamic content
- **Efficient Selectors**: Uses specific CSS selectors to minimize DOM traversal
- **Message Batching**: Sends single message per page load
- **Storage Optimization**: Only stores latest data, no history (configurable)
- **Mutation Observer**: Debounced to prevent excessive re-extraction

## Error Handling

### Content Script
```javascript
try {
  const data = extractPolymarketData();
} catch (error) {
  console.error('[Polymarket Extractor] Error:', error);
  data.error = error.message; // Include error in payload
}
```

### Background Worker
```javascript
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  try {
    // Handle message
    sendResponse({ success: true });
  } catch (error) {
    sendResponse({ success: false, error: error.message });
  }
  return true; // Keep channel open
});
```

### React Integration
```javascript
try {
  callback(data);
} catch (error) {
  console.error('[Polymarket Service] Error in listener:', error);
  // Continue to other listeners
}
```

## Future Enhancements

1. **Historical Tracking**
   - Store probability changes over time
   - Build trend charts
   - Calculate volatility metrics

2. **Multi-Market Support**
   - Track multiple markets simultaneously
   - Compare related markets
   - Portfolio view

3. **Advanced Filtering**
   - Filter by category
   - Filter by volume
   - Filter by date range

4. **Export Capabilities**
   - CSV export
   - JSON export
   - Share via URL

5. **Notifications**
   - Price alerts
   - Volume spikes
   - Resolution announcements

6. **API Integration**
   - Use Polymarket API when available
   - Combine scraped + API data
   - Real-time updates via WebSocket

## Troubleshooting Guide

| Symptom | Likely Cause | Solution |
|---------|-------------|----------|
| No data extracted | Wrong page type | Must be on `/event/` page |
| Null values | Selectors outdated | Update selectors in content.js |
| Extension not loading | Icon format | Convert SVG to PNG |
| Badge not showing | Message not sent | Check content script console |
| Dashboard not updating | URL mismatch | Verify DASHBOARD_URL |
| CORS errors | Normal behavior | Use message passing instead |
| Old data persists | Cache issue | Clear chrome.storage |

## Development Workflow

1. **Make Changes**
   - Edit extension files
   - Edit React integration

2. **Reload Extension**
   - Go to `chrome://extensions/`
   - Click reload icon on extension

3. **Test**
   - Navigate to Polymarket market
   - Check console for logs
   - Verify data in popup

4. **Verify Dashboard**
   - Ensure React app is running
   - Check for extension connected badge
   - Test data import

5. **Debug**
   - Check all console logs
   - Verify storage contents
   - Test message passing

## Best Practices

1. **Always prefix console logs** with component name
2. **Use try-catch** around all extraction logic
3. **Validate data** before sending to dashboard
4. **Keep selectors flexible** with multiple fallbacks
5. **Test on multiple markets** to ensure robustness
6. **Document selector changes** when updating
7. **Version control** manifest.json changes
8. **Test privacy** - verify no external requests

## Resources

- [Chrome Extension Documentation](https://developer.chrome.com/docs/extensions/)
- [Manifest V3 Migration](https://developer.chrome.com/docs/extensions/mv3/intro/)
- [Content Scripts](https://developer.chrome.com/docs/extensions/mv3/content_scripts/)
- [Message Passing](https://developer.chrome.com/docs/extensions/mv3/messaging/)
- [Storage API](https://developer.chrome.com/docs/extensions/reference/storage/)
