# 🎯 Polymarket AI Analysis - Chrome Extension# 🎯 Polymarket AI Analysis - Chrome Extension# 🎯 Polymarket AI Analysis - Chrome Extension



AI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.



## ✨ FeaturesAI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.AI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.



- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores

- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis

- 📅 **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data## ✨ Features## ✨ Features

- 🎨 **Dark Theme**: Seamlessly matches Polymarket's design

- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes

- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance

- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores

## 🚀 Quick Setup (5 minutes)

- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis

### Prerequisites

- Python 3.13+- 📅 **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data- � **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data

- Node.js 18+ (only if developing the React dashboard)

- Chrome browser- 🎨 **Dark Theme**: Seamlessly matches Polymarket's design- � **Dark Theme**: Seamlessly matches Polymarket's design

- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))

- Anthropic API key ([get one here](https://console.anthropic.com/))- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes



### Step 1: Clone Repository- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance



```bash

git clone https://github.com/revanthBottu/winningclaudehacks.git

cd winningclaudehacks## 🚀 Quick Setup (5 minutes)## � Quick Setup (5 minutes)

```



### Step 2: Configure API Keys

### Prerequisites### Prerequisites

Create `backend/secret.py`:

```python- Python 3.13+- Python 3.13+

RAPIDAPI_KEY = "your_rapidapi_key_here"

ANTHROPIC_API_KEY = "your_claude_api_key_here"- Node.js 18+- Node.js 18+

```

- Chrome browser- Chrome browser

### Step 3: Install Python Dependencies

- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))

```bash

cd backend- Anthropic API key ([get one here](https://console.anthropic.com/))

pip install -r requirements.txt

```### Step 1: Clone & Install



### Step 4: Start Flask Server### Step 1: Clone & Install



```bash- A clean, minimal Spark environment

python server.py

``````bash- Pre-configured for local development



Server runs on `http://localhost:5001`git clone https://github.com/revanthBottu/winningclaudehacks.git- Ready to scale with your ideas



### Step 5: Load Chrome Extensioncd winningclaudehacks- **MCP Server Integration**: PolyMarket and Twitter MCP servers for enhanced AI capabilities



**The extension is pre-built and ready to use!**npm install<<<<<<< HEAD



1. Open Chrome and go to `chrome://extensions/````- **🆕 Chrome Extension**: Extract real Polymarket data directly into your dashboard!

2. Enable "Developer mode" (top right)

3. Click "Load unpacked"

4. Select the `extension` folder from your project

5. Done! 🎉### Step 2: Configure API Keys## Features



> **Note for developers**: If you're modifying the React dashboard, run `npm install` and `npm run build:extension` to rebuild.



## 📖 How to UseCreate `backend/secret.py`:### Prediction Market Analytics Dashboard



1. **Start the Flask server** (if not running):```pythonA comprehensive analytics platform for monitoring prediction markets with:

   ```bash

   cd backendRAPIDAPI_KEY = "your_rapidapi_key_here"- 📊 Market probability tracking with historical trends

   python server.py

   ```ANTHROPIC_API_KEY = "your_claude_api_key_here"- 👥 Entity monitoring with sentiment analysis



2. **Visit any Polymarket market page**```- 📰 Narrative timeline of significant events

   - Example: https://polymarket.com/event/will-trump-win-2024

- 🤖 AI-generated market summaries

3. **Click the blue "Summarize" button** (bottom-right corner)

### Step 3: Install Python Dependencies- 💬 Interactive analytics chatbot

4. **Wait ~2 minutes** while the AI analyzes:

   - Twitter feeds from influential accounts

   - Recent news articles

   - Reddit discussions```bash### 🆕 Polymarket Chrome Extension

   - Stock market data

   - Generates Claude AI summarycd backendExtract market data directly from Polymarket pages:



5. **View results** displayed below the market content:pip install -r requirements.txt- Auto-detects when you visit Polymarket markets

   - **Key Entities**: Companies, influencers with sentiment scores

   - **Timeline**: Chronological events from all sources```- Extracts question, probabilities, volume, and more

   - **AI Summary**: Confidence level, key factors, and caveats

- Seamlessly integrates with the dashboard

## 🛠️ Architecture

### Step 4: Start Flask Server- Privacy-first (all data stays local)

```

┌─────────────────┐

│  Polymarket.com │

│   + Extension   │ ──┐```bash**Quick Setup:**

└─────────────────┘   │

                      │ POST /api/analyzepython server.py```powershell

                      ▼

┌─────────────────────────────────┐```# See extension/QUICKSTART.md for full instructions

│      Flask Server (5001)        │

│  ┌───────────────────────────┐  │cd extension

│  │  run_full_analysis.py     │  │

│  │  - Twitter API            │  │Server runs on `http://localhost:5001`# Convert SVG icons to PNG (use online tool)

│  │  - DuckDuckGo Search      │  │

│  │  - Reddit Search          │  │# Load unpacked extension in Chrome

│  │  - Yahoo Finance          │  │

│  │  - Claude AI (filtering)  │  │### Step 5: Build & Load Chrome Extension```

│  └───────────────────────────┘  │

└─────────────────────────────────┘

                      │

                      │ GET /api/data```bash📖 **Full guide**: [EXTENSION_SETUP.md](./EXTENSION_SETUP.md)

                      ▼

┌─────────────────────────────────┐# From project root=======

│   frontend_data.json            │

│   - entities                    │npm run build:extension>>>>>>> de7684db8983d6e9af3782211653b3d0ad7a5f9f

│   - timeline                    │

│   - summary                     │```

└─────────────────────────────────┘

```## MCP Servers



## 🔑 API Keys Required**Load in Chrome:**



| Service | Purpose | Get Key |1. Open Chrome and go to `chrome://extensions/`This project includes integration with two powerful MCP (Model Context Protocol) servers:

|---------|---------|---------|

| RapidAPI (Twitter) | Fetch recent tweets | [rapidapi.com](https://rapidapi.com/) |2. Enable "Developer mode" (top right)

| Anthropic Claude | AI analysis & filtering | [console.anthropic.com](https://console.anthropic.com/) |

3. Click "Load unpacked"1. **PolyMarket MCP Server** - Access real-time prediction market data

## 📁 Project Structure

4. Select the `extension` folder from your project2. **Twitter MCP Server** - Post tweets and search Twitter content

```

winningclaudehacks/5. Done! 🎉

├── backend/

│   ├── server.py                 # Flask API serverSee [MCP_SETUP.md](./MCP_SETUP.md) for detailed setup instructions.

│   ├── run_full_analysis.py      # Main analysis pipeline

│   ├── twitter_service.py        # Twitter integration## 📖 How to Use

│   ├── web_search_service.py     # Article scraping

│   ├── stock_data_service.py     # Stock data🧠 What Can You Do?

│   └── requirements.txt          # Python deps

├── extension/1. **Start the Flask server** (if not running):

│   ├── manifest.json             # Chrome extension config

│   ├── contentScript.js          # Injects analysis into page   ```bashRight now, this is just a starting point — the perfect place to begin building and testing your Spark applications.

│   ├── background.js             # Service worker

│   └── app/                      # React app (pre-built)   cd backend

├── src/                          # React dashboard source

└── README.md   python server.py🧹 Just Exploring?

```

   ```No problem! If you were just checking things out and don’t need to keep this code:

## 🎨 Features in Detail



### Entity Tracking

- Automatically identifies key players (companies, politicians, influencers)2. **Visit any Polymarket market page**- Simply delete your Spark.

- Sentiment analysis (positive/negative/neutral)

- Mention counts and trends   - Example: https://polymarket.com/event/will-trump-win-2024- Everything will be cleaned up — no traces left behind.

- Source tracking (Twitter, articles, stocks)



### Timeline View

- Chronological event ordering3. **Click the blue "Summarize" button** (bottom-right corner)📄 License For Spark Template Resources

- Multiple source types (Twitter, news, Reddit, stocks)

- Engagement metrics

- Date formatting

4. **Wait ~2 minutes** while the AI analyzes:The Spark Template files and resources from GitHub are licensed under the terms of the MIT license, Copyright GitHub, Inc.

### AI Summary

- Claude-generated market analysis   - Twitter feeds from influential accounts

- Confidence scoring (low/medium/high)   - Recent news articles

- Key factors and caveats   - Reddit discussions

- Real-time inference   - Stock market data

   - Generates Claude AI summary

## 🐛 Troubleshooting

5. **View results** displayed below the market content:

**Extension button not visible?**   - **Key Entities**: Companies, influencers with sentiment scores

- Refresh the Polymarket page after loading extension   - **Timeline**: Chronological events from all sources

- Check console for errors (F12)   - **AI Summary**: Confidence level, key factors, and caveats



**Analysis fails?**## 🛠️ Architecture

- Verify Flask server is running on port 5001

- Check API keys in `backend/secret.py````

- Review terminal logs for error details┌─────────────────┐

│  Polymarket.com │

**No data appears?**│   + Extension   │ ──┐

- Open browser console (F12) and check for CORS errors└─────────────────┘   │

- Ensure Flask CORS is enabled in `server.py`                      │ POST /api/analyze

                      ▼

**Need to rebuild extension?**┌─────────────────────────────────┐

- Only required if modifying the React dashboard│      Flask Server (5001)        │

- Run: `npm install && npm run build:extension`│  ┌───────────────────────────┐  │

│  │  run_full_analysis.py     │  │

## 📄 License│  │  - Twitter API            │  │

│  │  - DuckDuckGo Search      │  │

MIT License - see LICENSE file for details│  │  - Reddit Search          │  │

│  │  - Yahoo Finance          │  │

## 🤝 Contributing│  │  - Claude AI (filtering)  │  │

│  └───────────────────────────┘  │

Pull requests welcome! Please follow existing code style.└─────────────────────────────────┘

                      │

---                      │ GET /api/data

                      ▼

Built with ❤️ using Claude AI, Flask, React, and Chrome Extensions API┌─────────────────────────────────┐

│   frontend_data.json            │
│   - entities                    │
│   - timeline                    │
│   - summary                     │
└─────────────────────────────────┘
```

## 🔑 API Keys Required

| Service | Purpose | Get Key |
|---------|---------|---------|
| RapidAPI (Twitter) | Fetch recent tweets | [rapidapi.com](https://rapidapi.com/) |
| Anthropic Claude | AI analysis & filtering | [console.anthropic.com](https://console.anthropic.com/) |

## 📁 Project Structure

```
winningclaudehacks/
├── backend/
│   ├── server.py                 # Flask API server
│   ├── run_full_analysis.py      # Main analysis pipeline
│   ├── twitter_service.py        # Twitter integration
│   ├── web_search_service.py     # Article scraping
│   ├── stock_data_service.py     # Stock data
│   └── requirements.txt          # Python deps
├── extension/
│   ├── manifest.json             # Chrome extension config
│   ├── contentScript.js          # Injects analysis into page
│   ├── background.js             # Service worker
│   └── app/                      # React app (built)
├── src/                          # React dashboard source
└── README.md
```

## 🎨 Features in Detail

### Entity Tracking
- Automatically identifies key players (companies, politicians, influencers)
- Sentiment analysis (positive/negative/neutral)
- Mention counts and trends
- Source tracking (Twitter, articles, stocks)

### Timeline View
- Chronological event ordering
- Multiple source types (Twitter, news, Reddit, stocks)
- Engagement metrics
- Date formatting

### AI Summary
- Claude-generated market analysis
- Confidence scoring (low/medium/high)
- Key factors and caveats
- Real-time inference

## 🐛 Troubleshooting

**Extension button not visible?**
- Refresh the Polymarket page after loading extension
- Check console for errors (F12)

**Analysis fails?**
- Verify Flask server is running on port 5001
- Check API keys in `backend/secret.py`
- Review terminal logs for error details

**No data appears?**
- Open browser console (F12) and check for CORS errors
- Ensure Flask CORS is enabled in `server.py`

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Pull requests welcome! Please follow existing code style.

---

Built with ❤️ using Claude AI, Flask, React, and Chrome Extensions API
