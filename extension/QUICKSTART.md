# 🚀 Quick Start: Polymarket Extension

## Installation (2 minutes)

### 1. Convert Icons to PNG
```powershell
cd extension
```

Visit https://cloudconvert.com/svg-to-png and convert:
- `icons/icon16.svg` → `icon16.png`
- `icons/icon48.svg` → `icon48.png`  
- `icons/icon128.svg` → `icon128.png`

Save PNG files back to `extension/icons/`

### 2. Load Extension
1. Open Chrome → `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `extension` folder
5. Extension now active! 🎉

### 3. Start Dashboard
```powershell
npm run dev
```

## Usage (30 seconds)

1. Go to any Polymarket market
   - Example: https://polymarket.com/event/...
   
2. Extension auto-extracts data
   - Badge shows green "1"
   
3. Click extension icon
   - Review data
   - Click "Send to Dashboard"
   
4. View in your dashboard
   - New tab with 📊 emoji
   - Real market data!

## Troubleshooting

### Not working?
- ✅ On a market page? (URL has `/event/`)
- ✅ Dashboard running? (`http://localhost:5173`)
- ✅ Icons are PNG not SVG?
- ✅ Extension reloaded after changes?

### Check logs
Press F12 → Console → Look for:
- `[Polymarket Extractor]` messages
- `[Background]` messages
- `[Polymarket Service]` messages

### Still stuck?
See full guide: [EXTENSION_SETUP.md](./EXTENSION_SETUP.md)

## Features

✨ Auto-detects Polymarket pages  
📊 Extracts market data  
🔄 Real-time updates  
💾 Local storage  
🎨 Beautiful popup UI  
🔒 Privacy-first (no external servers)

## Next Steps

- Try different markets
- Export raw data (View Raw Data button)
- Customize extraction in `content.js`
- Deploy to production

Enjoy! 🚀
