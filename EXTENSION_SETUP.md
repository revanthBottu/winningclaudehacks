# Polymarket Chrome Extension - Setup Guide

This guide will walk you through setting up and using the Polymarket Chrome extension with your analytics dashboard.

## 🎯 Overview

The extension consists of:
- **Content Script**: Extracts data from Polymarket pages
- **Background Worker**: Handles data processing and communication
- **Popup Interface**: User interface for controlling the extension
- **React Integration**: Seamless data flow into your dashboard

## 📦 Installation Steps

### 1. Generate Extension Icons

First, create the extension icons:

```powershell
cd extension
node generate-icons.js
```

This creates SVG icons. For Chrome, convert them to PNG:

**Option A: Online Converter**
- Visit [CloudConvert](https://cloudconvert.com/svg-to-png)
- Upload `icons/icon16.svg`, `icons/icon48.svg`, `icons/icon128.svg`
- Download PNG versions
- Save to the `extension/icons/` folder

**Option B: Using ImageMagick (if installed)**
```powershell
cd extension/icons
magick convert icon16.svg icon16.png
magick convert icon48.svg icon48.png
magick convert icon128.svg icon128.png
```

### 2. Load Extension in Chrome

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable **Developer mode** (toggle in top-right corner)
3. Click **"Load unpacked"**
4. Navigate to and select the `extension` folder in your project
5. The extension should now appear with a purple "P" icon

### 3. Start Your React App

Make sure your dashboard is running:

```powershell
npm run dev
```

The app should be running at `http://localhost:5173` (or the port shown in terminal)

### 4. Update Dashboard URL (if needed)

If your app runs on a different port, update the URL in `extension/background.js`:

```javascript
const DASHBOARD_URL = 'http://localhost:YOUR_PORT';
```

Then reload the extension in Chrome.

## 🚀 Usage

### Basic Workflow

1. **Open a Polymarket market page**
   - Navigate to any market, e.g., `https://polymarket.com/event/will-trump-win-2024`

2. **Extension auto-detects the page**
   - The extension badge shows a green "1" when data is available
   - Data is automatically extracted and stored

3. **View extracted data**
   - Click the extension icon to open the popup
   - Review the market information

4. **Send to dashboard**
   - Click "Send to Dashboard" in the popup
   - Your dashboard opens (or updates if already open)
   - New market appears with a 📊 emoji in the tabs

### Manual Extraction

If automatic extraction didn't work:

1. Open the extension popup
2. Click "Extract Market Data"
3. Wait for extraction to complete
4. Click "Send to Dashboard"

### View Raw Data

To see the complete extracted JSON:

1. Open extension popup
2. Click "View Raw Data"
3. A new window opens with formatted JSON

## 🔍 Extracted Data

The extension captures:

| Field | Description | Example |
|-------|-------------|---------|
| `question` | Market question | "Will Trump win the 2024 election?" |
| `outcomes` | Probability for each outcome | `[{name: "Yes", probability: 67.5}]` |
| `volume` | Total trading volume | `$2,450,000` |
| `liquidity` | Market liquidity | `$125,000` |
| `category` | Market tags/categories | "Politics, Elections" |
| `endDate` | Resolution date | "2024-11-05T00:00:00Z" |
| `description` | Market details | Full text description |

## 🔧 Troubleshooting

### Extension Not Detecting Page

**Problem**: Popup shows "Not on Polymarket"

**Solutions**:
- Ensure you're on a market page (URL contains `/event/`)
- Refresh the page
- Check browser console for errors (F12)

### No Data Extracted

**Problem**: Extension extracts empty data

**Solutions**:
1. **Wait for page to load**: Polymarket uses dynamic content
2. **Check console**: Open DevTools (F12) → Console tab
3. **Look for errors**: Search for `[Polymarket Extractor]` messages
4. **Update selectors**: Polymarket may have changed their HTML structure

To update selectors, edit `extension/content.js`:

```javascript
// Find these sections and adjust selectors:
const questionSelectors = [
  'h1[class*="title"]',    // Add new selectors here
  'h1[class*="question"]',
  // ... more selectors
];
```

### Data Not Appearing in Dashboard

**Problem**: Data sent but not showing in app

**Solutions**:
1. **Check dashboard is running**: Visit `http://localhost:5173`
2. **Check console**: Look for `[Polymarket Service]` messages
3. **Reload extension**: Go to `chrome://extensions/` and click reload
4. **Check permissions**: Extension needs access to localhost

### CORS Errors

**Problem**: Console shows CORS errors

**Solutions**:
- This is normal - the extension uses alternative communication methods
- Data should still flow through Chrome's message passing API
- Verify data appears in storage: DevTools → Application → Local Storage

## 🎨 Dashboard Integration

### How It Works

```
Polymarket Page
      ↓
Content Script (extracts data)
      ↓
Background Worker (processes & transforms)
      ↓
Chrome Storage + Message Passing
      ↓
React App (usePolymarketExtension hook)
      ↓
Dashboard Display
```

### Extension Status Indicators

In your dashboard header, you'll see badges:

- 🟢 **Extension Connected**: Extension is installed and working
- 🔵 **N Imported**: Number of markets imported from Polymarket
- 🟡 **Demo Mode**: Using mock data

### Imported vs Demo Markets

Tabs show different icons:
- 📊 **Imported from Polymarket** (real data)
- No icon = Demo/mock data

## 📝 Development Tips

### Enable Verbose Logging

1. Open extension popup
2. Right-click → Inspect
3. Check Console for detailed logs

All log messages are prefixed:
- `[Polymarket Extractor]` - Content script
- `[Background]` - Service worker
- `[Polymarket Service]` - React app integration

### Test Data Flow

```powershell
# In browser console (F12) on Polymarket page:
chrome.runtime.sendMessage({type: 'GET_LATEST_DATA'}, console.log)

# In dashboard console:
window.polymarketExtensionService.requestData().then(console.log)
```

### Debugging Content Script

1. Open DevTools on Polymarket page (F12)
2. Go to Console tab
3. Look for extraction logs
4. Try manual extraction:
   ```javascript
   chrome.runtime.sendMessage({type: 'EXTRACT_DATA'}, console.log)
   ```

### Debugging Background Worker

1. Go to `chrome://extensions/`
2. Find your extension
3. Click "service worker" link
4. DevTools opens for background script

## 🔐 Privacy & Permissions

The extension only:
- ✅ Reads data from Polymarket pages you visit
- ✅ Stores data locally in Chrome
- ✅ Sends data to localhost (your dashboard)
- ❌ Never sends data to external servers
- ❌ Never tracks your browsing
- ❌ Never collects personal information

## 🚢 Production Deployment

To use with a deployed dashboard:

1. **Update manifest.json**:
   ```json
   "host_permissions": [
     "https://polymarket.com/*",
     "https://your-dashboard.com/*"
   ]
   ```

2. **Update background.js**:
   ```javascript
   const DASHBOARD_URL = 'https://your-dashboard.com';
   ```

3. **Package extension**:
   ```powershell
   # Create a zip of the extension folder
   Compress-Archive -Path extension\* -DestinationPath polymarket-extension.zip
   ```

4. **Publish to Chrome Web Store** (optional):
   - Visit [Chrome Developer Dashboard](https://chrome.google.com/webstore/devconsole)
   - Upload the zip file
   - Follow publication guidelines

## 📚 Advanced Usage

### Custom Data Processing

Edit `extension/background.js` → `transformPolymarketData()` to customize how data is transformed.

### Multiple Markets

The extension can track multiple markets:
- Each market is stored separately
- Dashboard shows all imported markets in tabs
- Updates replace existing market data (by market ID)

### Export Data

From the popup, click "View Raw Data" then:
1. Copy the JSON
2. Save to a file
3. Use for analysis or backup

## 🐛 Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Extension installed" doesn't show | React app not detecting extension | Reload both extension and page |
| Data extracts but doesn't send | Dashboard URL mismatch | Check `DASHBOARD_URL` in background.js |
| Old data keeps appearing | Cached in storage | Clear extension data in DevTools |
| Extraction returns null values | Polymarket HTML changed | Update selectors in content.js |

## 💡 Tips

1. **Keep extension updated**: Polymarket may change their page structure
2. **Check console regularly**: Errors show in browser console
3. **Use "View Raw Data"**: Helps debug extraction issues
4. **Test with different markets**: Some markets may have different layouts
5. **Reload extension after changes**: Always reload in `chrome://extensions/`

## 📞 Need Help?

1. Check browser console for error messages
2. Review extracted data in "View Raw Data"
3. Test with a simple market first
4. Verify all files are in the extension folder
5. Ensure icons are PNG format (not SVG)

## 🎉 Success Checklist

- [ ] Extension loaded in Chrome
- [ ] Icons generated and converted to PNG
- [ ] Dashboard running on localhost
- [ ] Navigated to Polymarket market page
- [ ] Extension badge shows "1"
- [ ] Popup shows extracted data
- [ ] "Send to Dashboard" works
- [ ] Market appears in dashboard tabs
- [ ] "Extension Connected" badge visible

If all checkboxes are checked, you're ready to go! 🚀
