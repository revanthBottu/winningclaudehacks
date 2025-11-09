/**
 * Market Analysis Prompts Configuration
 * Centralized access to AI prompts for analyzing Polymarket predictions
 *
 * Usage:
 *   import { getTwitterPrompt, getAllPrompts } from '@/lib/marketPrompts';
 *
 *   const prompt = getTwitterPrompt('Will Trump win 2024?');
 *   const allPrompts = getAllPrompts('Will Trump win 2024?');
 */

// Default prompts (used if not configured via API/env)
const DEFAULT_TWITTER_PROMPT = `You are a research assistant with web search capabilities. Given a Polymarket title, search the web and identify real, verified Twitter accounts of the MOST FAMOUS and INFLUENTIAL people relevant to this topic.

Polymarket Title: "{MARKET_TITLE}"

CRITICAL SELECTION CRITERIA - Prioritize in this order:
1. **Major public figures** (Presidents, CEOs, celebrities, top politicians, billionaires)
2. **Blue checkmark verified accounts** with 500K+ followers minimum
3. **Industry leaders and experts** who are household names
4. **Major news organizations** (CNN, Fox News, NBC, etc.) and their top reporters
5. People who actively tweet about this topic and have massive influence

IMPORTANT: You MUST search the web to verify that:
1. These Twitter accounts actually exist and are currently active
2. The usernames are spelled correctly
3. The accounts have massive followings (prefer 1M+ followers)
4. These are THE most famous/influential voices on this topic

Provide a JSON response with this structure:

{
  "market_title": "the original market title",
  "twitter_usernames": ["username1", "username2"],
  "verification": {
    "username1": {
      "verified": true,
      "url": "https://twitter.com/username1",
      "follower_count": "approximate count",
      "expertise": "why they're relevant and why they're influential"
    }
  }
}

Requirements:
- Find 8-12 of the MOST FAMOUS and INFLUENTIAL accounts
- Include usernames WITHOUT @ symbol
- VERIFY each account exists via web search
- ONLY include accounts with 500K+ followers (prefer 1M+)
- Prioritize people who tweet frequently about this topic
- Include a mix: major politicians, CEOs, celebrities, top journalists, organizations

Return ONLY valid JSON, no additional text.`;

const DEFAULT_ARTICLES_PROMPT = `You are a research assistant with web search capabilities. Given a Polymarket title, search the web for the most authoritative and recent articles.

Polymarket Title: "{MARKET_TITLE}"

CRITICAL REQUIREMENTS:
1. Only articles from last 30 days (most recent and relevant)
2. Major news outlets only (NYT, WSJ, CNN, Fox, Bloomberg, Reuters, AP, BBC)
3. Working URLs that actually exist
4. Focus on articles directly about this specific topic

Provide JSON in this exact format (MINIMAL fields only):

{
  "market_title": "{MARKET_TITLE}",
  "articles": [
    {
      "title": "article title",
      "url": "URL",
      "source": "publication",
      "date": "YYYY-MM-DD"
    }
  ]
}

Find 5-10 most relevant articles. NO summaries, NO descriptions - just title/url/source/date.
Return ONLY valid JSON.`;

const DEFAULT_REDDIT_PROMPT = `You are a research assistant with web search capabilities. Given a Polymarket title, search the web for relevant Reddit discussions.

Polymarket Title: "{MARKET_TITLE}"

CRITICAL REQUIREMENTS:
1. Only threads from last 30 days (recent discussions)
2. Minimum 50+ upvotes (quality filter)
3. Active discussions with real engagement
4. Working Reddit URLs

Provide JSON in this exact format (MINIMAL fields only):

{
  "market_title": "{MARKET_TITLE}",
  "threads": [
    {
      "title": "thread title",
      "url": "reddit.com/r/.../...",
      "subreddit": "subreddit",
      "upvotes": number,
      "comments": number
    }
  ]
}

Find 5-8 high-quality threads. NO summaries, NO descriptions - just title/url/subreddit/metrics.
Return ONLY valid JSON.`;

const DEFAULT_STOCKS_PROMPT = `You are a financial research assistant with web search capabilities. Given a Polymarket title, identify publicly traded stocks affected by this prediction.

Polymarket Title: "{MARKET_TITLE}"

CRITICAL REQUIREMENTS:
1. Only publicly traded companies (real tickers)
2. Verify tickers are currently trading
3. Direct impact on stock price (not tangential)
4. Major companies (market cap >$1B preferred)

Provide JSON in this exact format (MINIMAL fields only):

{
  "market_title": "{MARKET_TITLE}",
  "stocks": [
    {
      "ticker": "SYMBOL",
      "company": "Company Name",
      "exchange": "NYSE/NASDAQ",
      "impact": "positive/negative/neutral",
      "relevance": "brief 1-line reason"
    }
  ]
}

Find 5-10 most impacted stocks. NO detailed analysis, NO market caps - just ticker/company/impact/brief relevance.
Return ONLY valid JSON.`;

/**
 * Get Twitter analysis prompt with market title inserted
 */
export function getTwitterPrompt(marketTitle: string): string {
  return DEFAULT_TWITTER_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get articles analysis prompt with market title inserted
 */
export function getArticlesPrompt(marketTitle: string): string {
  return DEFAULT_ARTICLES_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get Reddit analysis prompt with market title inserted
 */
export function getRedditPrompt(marketTitle: string): string {
  return DEFAULT_REDDIT_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get stocks analysis prompt with market title inserted
 */
export function getStocksPrompt(marketTitle: string): string {
  return DEFAULT_STOCKS_PROMPT.replace(/\{MARKET_TITLE\}/g, marketTitle);
}

/**
 * Get all analysis prompts for a market title
 */
export function getAllPrompts(marketTitle: string): {
  twitter: string;
  articles: string;
  reddit: string;
  stocks: string;
} {
  return {
    twitter: getTwitterPrompt(marketTitle),
    articles: getArticlesPrompt(marketTitle),
    reddit: getRedditPrompt(marketTitle),
    stocks: getStocksPrompt(marketTitle),
  };
}

/**
 * Market prompts class for OOP usage
 */
export class MarketPrompts {
  static getTwitterPrompt(marketTitle: string): string {
    return getTwitterPrompt(marketTitle);
  }

  static getArticlesPrompt(marketTitle: string): string {
    return getArticlesPrompt(marketTitle);
  }

  static getRedditPrompt(marketTitle: string): string {
    return getRedditPrompt(marketTitle);
  }

  static getStocksPrompt(marketTitle: string): string {
    return getStocksPrompt(marketTitle);
  }

  static getAllPrompts(marketTitle: string) {
    return getAllPrompts(marketTitle);
  }
}

// Example usage:
// import { getTwitterPrompt, getAllPrompts } from '@/lib/marketPrompts';
//
// const market = "Will Trump win the 2024 election?";
// const twitterPrompt = getTwitterPrompt(market);
// const allPrompts = getAllPrompts(market);
