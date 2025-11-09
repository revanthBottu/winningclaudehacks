# Polymarket Chrome Extension

This Chrome extension extracts market data from Polymarket pages and sends it to your analytics dashboard.

## Features

- 📊 Automatically detects when you're on a Polymarket market page
- 🔄 Extracts comprehensive market data (question, probabilities, volume, etc.)
- 📤 Sends data directly to your analytics dashboard
- 💾 Stores data locally for offline access
- 🎨 Clean, modern popup interface

## Installation

### Load as Unpacked Extension (Development)

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top right)
3. Click "Load unpacked"
4. Select the `extension` folder from this project
5. The extension should now appear in your extensions list

### Generate Icons

Before loading the extension, you should generate proper icons:

```bash
cd extension
node generate-icons.js
```

Then convert the SVG files to PNG using an online tool or ImageMagick:

```bash
# If you have ImageMagick installed
convert icons/icon16.svg icons/icon16.png
convert icons/icon48.svg icons/icon48.png
convert icons/icon128.svg icons/icon128.png
```

Or use an online converter like [CloudConvert](https://cloudconvert.com/svg-to-png)

## Usage

### 1. Navigate to a Polymarket Market

Go to any market on Polymarket, for example:
- https://polymarket.com/event/will-trump-be-president-on-january-20-2025

### 2. Open the Extension Popup

Click the extension icon in your Chrome toolbar to open the popup.

### 3. Extract Data

- The extension automatically detects if you're on a market page
- Click "Extract Market Data" to capture the current market information
- View the extracted data in the popup

### 4. Send to Dashboard

- Click "Send to Dashboard" to send the data to your analytics app
- The dashboard will open automatically if not already open
- Data appears as a new event in your dashboard

## Integration with React App

The extension integrates with your React app through the `polymarketExtensionService`:

```typescript
import { polymarketExtensionService } from '@/lib/polymarketExtension';

// Subscribe to extension data updates
useEffect(() => {
  const unsubscribe = polymarketExtensionService.subscribe((data) => {
    console.log('Received Polymarket data:', data);
    // Handle the data in your app
  });

  return unsubscribe;
}, []);
```

## Data Structure

The extension extracts the following data:

```typescript
{
  marketId: string;           // Unique market identifier
  question: string;           // Market question
  description: string;        // Market description
  category: string;           // Market category/tags
  endDate: string;           // Resolution date
  outcomes: Array<{          // Outcome probabilities
    name: string;
    probability: number;
    price: number;
  }>;
  volume: number;            // Trading volume
  liquidity: number;         // Market liquidity
  url: string;              // Source URL
}
```

This data is automatically transformed to match your app's `AnalyticsData` format.

## Configuration

### Update Dashboard URL

In `extension/background.js`, update the dashboard URL if needed:

```javascript
const DASHBOARD_URL = 'http://localhost:5173'; // Change to your app's URL
```

### Customize Data Extraction

The `content.js` file contains the data extraction logic. You can customize the selectors and extraction methods to match Polymarket's current DOM structure.

## Troubleshooting

### Extension Not Working

1. Check if you're on a Polymarket market page (URL contains `/event/`)
2. Open the browser console (F12) and check for errors
3. Look for `[Polymarket Extractor]` log messages

### Data Not Appearing in Dashboard

1. Make sure your React app is running on the configured URL
2. Check browser console for CORS errors
3. Verify the extension has permission to access your dashboard URL

### No Data Extracted

1. Polymarket may have updated their page structure
2. Check the browser console for extraction errors
3. You may need to update the selectors in `content.js`

## Development

### File Structure

```
extension/
├── manifest.json          # Extension configuration
├── background.js          # Service worker (message handling)
├── content.js            # Page scraper (runs on Polymarket)
├── popup.html            # Extension popup UI
├── popup.js              # Popup logic
├── generate-icons.js     # Icon generator script
└── icons/               # Extension icons
    ├── icon16.png
    ├── icon48.png
    └── icon128.png
```

### Testing

1. Load the extension in Chrome
2. Navigate to a Polymarket market
3. Open the popup and click "Extract Market Data"
4. Check browser console for log messages
5. Verify data appears in the popup
6. Click "Send to Dashboard" and verify data appears in your app

## Future Enhancements

- [ ] Historical data tracking
- [ ] Automatic periodic updates
- [ ] Support for multiple markets at once
- [ ] Advanced filtering and analysis
- [ ] Export data to CSV/JSON
- [ ] Integration with other prediction market platforms

## License

MIT
