# 🎯 Polymarket AI Analysis - Chrome Extension# 🎯 Polymarket AI Analysis - Chrome Extension# 🎯 Polymarket AI Analysis - Chrome Extension# 🎯 Polymarket AI Analysis - Chrome Extension

AI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.

## ✨ FeaturesAI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.

- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores

- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis

- 📅 **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data## ✨ FeaturesAI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.AI-powered market analysis for Polymarket prediction markets. Get instant insights with entity tracking, timeline events, and Claude AI summaries - all injected directly into Polymarket pages.

- 🎨 **Dark Theme**: Seamlessly matches Polymarket's design

- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes

- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance

- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores

## 🚀 Quick Setup (5 minutes)

- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis

### Prerequisites

- Python 3.13+- 📅 **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data## ✨ Features## ✨ Features

- Chrome browser

- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))- 🎨 **Dark Theme**: Seamlessly matches Polymarket's design

- Anthropic API key ([get one here](https://console.anthropic.com/))

- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes

> **Note**: Node.js is only needed if you're modifying the React dashboard

- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance

### Step 1: Clone Repository

- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores- 🤖 **AI-Powered Analysis**: Claude AI generates market summaries with confidence scores

````bash

git clone https://github.com/revanthBottu/winningclaudehacks.git## 🚀 Quick Setup (5 minutes)

cd winningclaudehacks

```- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis- 📊 **Entity Tracking**: Monitor key players (stocks, influencers) with sentiment analysis



### Step 2: Configure API Keys### Prerequisites



**Create `backend/secret.py` from the template:**- Python 3.13+- 📅 **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data- � **Timeline View**: Chronological events from Twitter, news articles, Reddit, and stock data



```bash- Node.js 18+ (only if developing the React dashboard)

cd backend

cp secret.example.py secret.py- Chrome browser- 🎨 **Dark Theme**: Seamlessly matches Polymarket's design- � **Dark Theme**: Seamlessly matches Polymarket's design

````

- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))

**Then edit `secret.py` with your API keys:**

- Anthropic API key ([get one here](https://console.anthropic.com/))- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes- ⚡ **One-Click Analysis**: "Summarize" button generates fresh insights in ~2 minutes

````python

RAPIDAPI_KEY = "your_rapidapi_key_here"

ANTHROPIC_API_KEY = "your_anthropic_api_key_here"

```### Step 1: Clone Repository- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance- 🔄 **Real-Time Data**: Pulls from Twitter API, DuckDuckGo, Reddit, and Yahoo Finance



### Step 3: Install Python Dependencies



```bash```bash

# Make sure you're in the backend folder

pip install -r requirements.txtgit clone https://github.com/revanthBottu/winningclaudehacks.git

````

cd winningclaudehacks## 🚀 Quick Setup (5 minutes)## � Quick Setup (5 minutes)

### Step 4: Start Flask Server

````

```bash

python server.py

````

### Step 2: Configure API Keys

Server runs on `http://localhost:5001`

### Prerequisites### Prerequisites

✅ You should see:

```Create `backend/secret.py`:

============================================================

Twitter Background Service API```python- Python 3.13+- Python 3.13+

============================================================

Server running on: http://localhost:5001RAPIDAPI_KEY = "your_rapidapi_key_here"

```

ANTHROPIC_API_KEY = "your_claude_api_key_here"- Node.js 18+- Node.js 18+

### Step 5: Load Chrome Extension

```

**The extension is pre-built and ready to use!**

- Chrome browser- Chrome browser

1. Open Chrome and go to `chrome://extensions/`

2. Enable "Developer mode" (top right toggle)### Step 3: Install Python Dependencies

3. Click "Load unpacked"

4. Navigate to and select the `extension` folder from your cloned project- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))- RapidAPI key for Twitter ([get one here](https://rapidapi.com/))

5. Done! 🎉

````bash

You should see "Polymarket Analysis" appear in your extensions.

cd backend- Anthropic API key ([get one here](https://console.anthropic.com/))

## 📖 How to Use

pip install -r requirements.txt

1. **Make sure Flask server is running**:

   ```bash```### Step 1: Clone & Install

   cd backend

   python server.py

````

### Step 4: Start Flask Server### Step 1: Clone & Install

2. **Visit any Polymarket market page**

   - Example: https://polymarket.com/event/will-trump-win-2024

3. **Click the blue "Summarize" button** (bottom-right corner)```bash- A clean, minimal Spark environment

4. **Wait ~2 minutes** while the AI analyzes:python server.py

   - Twitter feeds from influential accounts

   - Recent news articles``````bash- Pre-configured for local development

   - Reddit discussions

   - Stock market data

   - Generates Claude AI summary

Server runs on `http://localhost:5001`git clone https://github.com/revanthBottu/winningclaudehacks.git- Ready to scale with your ideas

5. **View results** displayed below the market content:

   - **Key Entities**: Companies, influencers with sentiment scores

   - **Timeline**: Chronological events from all sources

   - **AI Summary**: Confidence level, key factors, and caveats### Step 5: Load Chrome Extensioncd winningclaudehacks- **MCP Server Integration**: PolyMarket and Twitter MCP servers for enhanced AI capabilities

## 🛠️ Architecture

`````**The extension is pre-built and ready to use!**npm install<<<<<<< HEAD

┌─────────────────┐

│  Polymarket.com │

│   + Extension   │ ──┐

└─────────────────┘   │1. Open Chrome and go to `chrome://extensions/````- **🆕 Chrome Extension**: Extract real Polymarket data directly into your dashboard!

                      │ POST /api/analyze

                      ▼2. Enable "Developer mode" (top right)

┌─────────────────────────────────┐

│      Flask Server (5001)        │3. Click "Load unpacked"

│  ┌───────────────────────────┐  │

│  │  run_full_analysis.py     │  │4. Select the `extension` folder from your project

│  │  - Twitter API            │  │

│  │  - DuckDuckGo Search      │  │5. Done! 🎉### Step 2: Configure API Keys## Features

│  │  - Reddit Search          │  │

│  │  - Yahoo Finance          │  │

│  │  - Claude AI (filtering)  │  │

│  └───────────────────────────┘  │> **Note for developers**: If you're modifying the React dashboard, run `npm install` and `npm run build:extension` to rebuild.

└─────────────────────────────────┘

                      │

                      │ GET /api/data

                      ▼## 📖 How to UseCreate `backend/secret.py`:### Prediction Market Analytics Dashboard

┌─────────────────────────────────┐

│   frontend_data.json            │

│   - entities                    │

│   - timeline                    │1. **Start the Flask server** (if not running):```pythonA comprehensive analytics platform for monitoring prediction markets with:

│   - summary                     │

└─────────────────────────────────┘   ```bash

`````

cd backendRAPIDAPI_KEY = "your_rapidapi_key_here"- 📊 Market probability tracking with historical trends

## 🔑 API Keys Required

python server.py

| Service | Purpose | Get Key |

|---------|---------|---------| ```ANTHROPIC_API_KEY = "your_claude_api_key_here"- 👥 Entity monitoring with sentiment analysis

| RapidAPI (Twitter) | Fetch recent tweets | [rapidapi.com](https://rapidapi.com/) - Search for "Twitter API v2" |

| Anthropic Claude | AI analysis & filtering | [console.anthropic.com](https://console.anthropic.com/) |

## 📁 Project Structure2. **Visit any Polymarket market page**```- 📰 Narrative timeline of significant events

````- Example: https://polymarket.com/event/will-trump-win-2024

winningclaudehacks/

├── backend/- 🤖 AI-generated market summaries

│   ├── server.py                 # Flask API server

│   ├── run_full_analysis.py      # Main analysis pipeline3. **Click the blue "Summarize" button** (bottom-right corner)

│   ├── secret.example.py         # API keys template

│   ├── secret.py                 # Your API keys (create this!)### Step 3: Install Python Dependencies- 💬 Interactive analytics chatbot

│   ├── twitter_service.py        # Twitter integration

│   ├── web_search_service.py     # Article scraping4. **Wait ~2 minutes** while the AI analyzes:

│   ├── stock_data_service.py     # Stock data

│   └── requirements.txt          # Python deps   - Twitter feeds from influential accounts

├── extension/

│   ├── manifest.json             # Chrome extension config   - Recent news articles

│   ├── contentScript.js          # Injects analysis into page

│   ├── background.js             # Service worker   - Reddit discussions```bash### 🆕 Polymarket Chrome Extension

│   └── app/                      # React app (pre-built)

├── src/                          # React dashboard source   - Stock market data

└── README.md

```   - Generates Claude AI summarycd backendExtract market data directly from Polymarket pages:



## 🎨 Features in Detail



### Entity Tracking5. **View results** displayed below the market content:pip install -r requirements.txt- Auto-detects when you visit Polymarket markets

- Automatically identifies key players (companies, politicians, influencers)

- Sentiment analysis (positive/negative/neutral)   - **Key Entities**: Companies, influencers with sentiment scores

- Mention counts and trends

- Source tracking (Twitter, articles, stocks)   - **Timeline**: Chronological events from all sources```- Extracts question, probabilities, volume, and more



### Timeline View   - **AI Summary**: Confidence level, key factors, and caveats

- Chronological event ordering

- Multiple source types (Twitter, news, Reddit, stocks)- Seamlessly integrates with the dashboard

- Engagement metrics

- Date formatting## 🛠️ Architecture



### AI Summary### Step 4: Start Flask Server- Privacy-first (all data stays local)

- Claude-generated market analysis

- Confidence scoring (low/medium/high)```

- Key factors and caveats

- Real-time inference┌─────────────────┐



## 🐛 Troubleshooting│  Polymarket.com │



**"No module named 'secret'" error?**│   + Extension   │ ──┐```bash**Quick Setup:**

- Make sure you created `backend/secret.py` from the template

- Run: `cp backend/secret.example.py backend/secret.py`└─────────────────┘   │

- Add your actual API keys to the file

                      │ POST /api/analyzepython server.py```powershell

**Extension button not visible?**

- Refresh the Polymarket page after loading extension                      ▼

- Check console for errors (F12)

- Make sure Flask server is running on port 5001┌─────────────────────────────────┐```# See extension/QUICKSTART.md for full instructions



**Analysis fails or returns errors?**│      Flask Server (5001)        │

- Verify Flask server is running on port 5001

- Check API keys in `backend/secret.py` are correct│  ┌───────────────────────────┐  │cd extension

- Review terminal logs for detailed error messages

- Make sure you have credits on your RapidAPI account│  │  run_full_analysis.py     │  │



**"Connection refused" error?**│  │  - Twitter API            │  │Server runs on `http://localhost:5001`# Convert SVG icons to PNG (use online tool)

- Flask server is not running

- Start it with: `cd backend && python server.py`│  │  - DuckDuckGo Search      │  │



**No data appears after clicking Summarize?**│  │  - Reddit Search          │  │# Load unpacked extension in Chrome

- Open browser console (F12) and check for errors

- Verify Flask server logs show the request│  │  - Yahoo Finance          │  │

- Check that analysis pipeline completed successfully

│  │  - Claude AI (filtering)  │  │### Step 5: Build & Load Chrome Extension```

**Need to rebuild extension?**

- Only required if you're modifying the React dashboard source code│  └───────────────────────────┘  │

- Run: `npm install && npm run build:extension`

- Extension files are pre-built in the repo by default└─────────────────────────────────┘



## 📄 License                      │



MIT License - see LICENSE file for details                      │ GET /api/data```bash📖 **Full guide**: [EXTENSION_SETUP.md](./EXTENSION_SETUP.md)



## 🤝 Contributing                      ▼



Pull requests welcome! Please follow existing code style.┌─────────────────────────────────┐# From project root=======



## 🔒 Security Note│   frontend_data.json            │



Never commit `backend/secret.py` to git - it's already in `.gitignore`. The template file `secret.example.py` is safe to commit.│   - entities                    │npm run build:extension>>>>>>> de7684db8983d6e9af3782211653b3d0ad7a5f9f



---│   - timeline                    │



Built with ❤️ using Claude AI, Flask, React, and Chrome Extensions API│   - summary                     │```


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

````

winningclaudehacks/5. Done! 🎉

├── backend/

│ ├── server.py # Flask API serverSee [MCP_SETUP.md](./MCP_SETUP.md) for detailed setup instructions.

│ ├── run_full_analysis.py # Main analysis pipeline

│ ├── twitter_service.py # Twitter integration## 📖 How to Use

│ ├── web_search_service.py # Article scraping

│ ├── stock_data_service.py # Stock data🧠 What Can You Do?

│ └── requirements.txt # Python deps

├── extension/1. **Start the Flask server** (if not running):

│ ├── manifest.json # Chrome extension config

│ ├── contentScript.js # Injects analysis into page ```bashRight now, this is just a starting point — the perfect place to begin building and testing your Spark applications.

│ ├── background.js # Service worker

│ └── app/ # React app (pre-built) cd backend

├── src/ # React dashboard source

└── README.md python server.py🧹 Just Exploring?

`````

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
`````

## 🔑 API Keys Required

| Service            | Purpose                 | Get Key                                                 |
| ------------------ | ----------------------- | ------------------------------------------------------- |
| RapidAPI (Twitter) | Fetch recent tweets     | [rapidapi.com](https://rapidapi.com/)                   |
| Anthropic Claude   | AI analysis & filtering | [console.anthropic.com](https://console.anthropic.com/) |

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
