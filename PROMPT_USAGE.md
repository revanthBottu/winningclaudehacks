# Using Market Analysis Prompts in Your Code

The prompts are now available throughout your codebase in both **Python (backend)** and **TypeScript (frontend)**.

## Backend Usage (Python)

### Basic Usage

```python
from backend.market_prompts import (
    get_twitter_prompt,
    get_articles_prompt,
    get_reddit_prompt,
    get_stocks_prompt,
    get_all_prompts
)

# Get individual prompts
market = "Will Trump win the 2024 election?"

twitter_prompt = get_twitter_prompt(market)
articles_prompt = get_articles_prompt(market)
reddit_prompt = get_reddit_prompt(market)
stocks_prompt = get_stocks_prompt(market)

# Or get all at once
all_prompts = get_all_prompts(market)
print(all_prompts['twitter'])
```

### Class-based Usage

```python
from backend.market_prompts import MarketPrompts

market = "Will Bitcoin reach $100k in 2024?"

# Get individual prompts
twitter = MarketPrompts.get_twitter_prompt(market)
articles = MarketPrompts.get_articles_prompt(market)

# Get all prompts
all_prompts = MarketPrompts.get_all_prompts(market)
```

### In Flask Endpoints

```python
from flask import Flask, request, jsonify
from backend.market_prompts import get_twitter_prompt, get_all_prompts

app = Flask(__name__)

@app.route('/api/prompts/twitter', methods=['POST'])
def get_twitter_analysis_prompt():
    data = request.json
    market_title = data.get('market_title')

    if not market_title:
        return jsonify({'error': 'market_title required'}), 400

    prompt = get_twitter_prompt(market_title)
    return jsonify({'prompt': prompt})

@app.route('/api/prompts/all', methods=['POST'])
def get_all_analysis_prompts():
    data = request.json
    market_title = data.get('market_title')

    if not market_title:
        return jsonify({'error': 'market_title required'}), 400

    prompts = get_all_prompts(market_title)
    return jsonify(prompts)
```

## Frontend Usage (TypeScript/React)

### Basic Usage

```typescript
import {
  getTwitterPrompt,
  getArticlesPrompt,
  getRedditPrompt,
  getStocksPrompt,
  getAllPrompts,
} from "@/lib/marketPrompts";

// Get individual prompts
const market = "Will Trump win the 2024 election?";

const twitterPrompt = getTwitterPrompt(market);
const articlesPrompt = getArticlesPrompt(market);
const redditPrompt = getRedditPrompt(market);
const stocksPrompt = getStocksPrompt(market);

// Or get all at once
const allPrompts = getAllPrompts(market);
console.log(allPrompts.twitter);
```

### In React Components

```typescript
import { useState } from "react";
import { getTwitterPrompt, getAllPrompts } from "@/lib/marketPrompts";

export function MarketAnalyzer() {
  const [market, setMarket] = useState("");
  const [prompt, setPrompt] = useState("");

  const handleAnalyze = () => {
    // Get specific prompt
    const twitterPrompt = getTwitterPrompt(market);
    setPrompt(twitterPrompt);

    // Send to AI service
    sendToAI(twitterPrompt);
  };

  const handleAnalyzeAll = () => {
    // Get all prompts
    const allPrompts = getAllPrompts(market);

    // Send each to AI service
    Object.entries(allPrompts).forEach(([type, prompt]) => {
      sendToAI(prompt, type);
    });
  };

  return (
    <div>
      <input
        value={market}
        onChange={(e) => setMarket(e.target.value)}
        placeholder="Enter market title"
      />
      <button onClick={handleAnalyze}>Analyze Twitter</button>
      <button onClick={handleAnalyzeAll}>Analyze All</button>
    </div>
  );
}
```

### With AI Service Integration

```typescript
import { getAllPrompts } from "@/lib/marketPrompts";

async function analyzeMarket(marketTitle: string) {
  const prompts = getAllPrompts(marketTitle);

  // Send to Claude/GPT-4/Perplexity
  const results = await Promise.all([
    sendToAI(prompts.twitter, "twitter"),
    sendToAI(prompts.articles, "articles"),
    sendToAI(prompts.reddit, "reddit"),
    sendToAI(prompts.stocks, "stocks"),
  ]);

  return {
    twitter: JSON.parse(results[0]),
    articles: JSON.parse(results[1]),
    reddit: JSON.parse(results[2]),
    stocks: JSON.parse(results[3]),
  };
}

async function sendToAI(prompt: string, type: string) {
  // Example: Anthropic Claude
  const response = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-api-key": process.env.ANTHROPIC_API_KEY!,
      "anthropic-version": "2023-06-01",
    },
    body: JSON.stringify({
      model: "claude-3-sonnet-20240229",
      max_tokens: 4096,
      messages: [
        {
          role: "user",
          content: prompt,
        },
      ],
    }),
  });

  const data = await response.json();
  return data.content[0].text;
}
```

### Class-based Usage (TypeScript)

```typescript
import { MarketPrompts } from "@/lib/marketPrompts";

const market = "Will Bitcoin reach $100k in 2024?";

// Get individual prompts
const twitter = MarketPrompts.getTwitterPrompt(market);
const articles = MarketPrompts.getArticlesPrompt(market);

// Get all prompts
const all = MarketPrompts.getAllPrompts(market);
```

## Customization via Environment Variables

The Python version can read custom prompts from `.env`:

```env
# .env file
PROMPT_TWITTER=Your custom Twitter prompt here with {MARKET_TITLE} placeholder
PROMPT_ARTICLES=Your custom articles prompt here with {MARKET_TITLE} placeholder
PROMPT_REDDIT=Your custom Reddit prompt here with {MARKET_TITLE} placeholder
PROMPT_STOCKS=Your custom stocks prompt here with {MARKET_TITLE} placeholder
```

If not set, it uses the defaults from `PROMPTS.md`.

## Complete Example: Market Analysis Pipeline

```python
# backend/analyze_market.py
from backend.market_prompts import get_all_prompts
import anthropic
import json

def analyze_market(market_title: str):
    """
    Complete market analysis using all prompts
    """
    prompts = get_all_prompts(market_title)
    client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

    results = {}

    for prompt_type, prompt_text in prompts.items():
        message = client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt_text}]
        )

        # Parse JSON response
        results[prompt_type] = json.loads(message.content[0].text)

    return results

# Usage
if __name__ == "__main__":
    analysis = analyze_market("Will Trump win the 2024 election?")
    print("Twitter accounts:", analysis['twitter']['twitter_usernames'])
    print("Top articles:", len(analysis['articles']['top_articles']))
    print("Reddit threads:", len(analysis['reddit']['reddit_threads']))
    print("Relevant stocks:", len(analysis['stocks']['relevant_stocks']))
```

```typescript
// src/lib/marketAnalysis.ts
import { getAllPrompts } from "@/lib/marketPrompts";

export async function analyzeMarketComplete(marketTitle: string) {
  const prompts = getAllPrompts(marketTitle);

  // Call your AI service
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      market_title: marketTitle,
      prompts,
    }),
  });

  return response.json();
}

// Usage in component
import { analyzeMarketComplete } from "@/lib/marketAnalysis";

const results = await analyzeMarketComplete("Will Trump win 2024?");
console.log(results.twitter.twitter_usernames);
console.log(results.articles.top_articles);
```

## Key Features

✅ **Centralized**: All prompts in one place, easy to maintain
✅ **Type-safe**: TypeScript definitions for all functions
✅ **Flexible**: Works in both frontend and backend
✅ **Customizable**: Override via environment variables (Python) or direct editing
✅ **Easy imports**: Simple function calls throughout your code
✅ **Web verification**: All prompts require AI to verify data is real

## Files Created

- `backend/market_prompts.py` - Python module for backend
- `src/lib/marketPrompts.ts` - TypeScript module for frontend
- `PROMPT_USAGE.md` - This usage guide
