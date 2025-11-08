"""
Market Analysis Prompts Configuration
Centralized access to AI prompts for analyzing Polymarket predictions
"""

import os
from typing import Dict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class MarketPrompts:
    """
    Centralized prompt management for market analysis
    Access prompts throughout your codebase
    """
    
    # Default prompts if not in .env
    DEFAULT_TWITTER_PROMPT = """You are a research assistant with web search capabilities. Given a Polymarket title, search the web and identify real, verified Twitter accounts of the MOST FAMOUS and INFLUENTIAL people relevant to this topic.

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

Return ONLY valid JSON, no additional text."""

    DEFAULT_ARTICLES_PROMPT = """You are a research assistant with web search capabilities. Given a Polymarket title, search the web for the most authoritative and recent articles.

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
Return ONLY valid JSON."""

    DEFAULT_REDDIT_PROMPT = """You are a research assistant with web search capabilities. Given a Polymarket title, search the web for relevant Reddit discussions.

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
Return ONLY valid JSON."""

    DEFAULT_STOCKS_PROMPT = """You are a financial research assistant with web search capabilities. Given a Polymarket title, identify publicly traded stocks affected by this prediction.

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
Return ONLY valid JSON."""

    @classmethod
    def get_twitter_prompt(cls, market_title: str) -> str:
        """
        Get Twitter analysis prompt with market title inserted
        
        Args:
            market_title: The Polymarket prediction title
            
        Returns:
            Formatted prompt ready to send to AI
        """
        prompt = os.getenv('PROMPT_TWITTER', '')
        # Use default if empty or is a placeholder
        if not prompt or prompt.startswith('[Put in prompt'):
            prompt = cls.DEFAULT_TWITTER_PROMPT
        return prompt.replace('{MARKET_TITLE}', market_title)
    
    @classmethod
    def get_articles_prompt(cls, market_title: str) -> str:
        """
        Get articles analysis prompt with market title inserted
        
        Args:
            market_title: The Polymarket prediction title
            
        Returns:
            Formatted prompt ready to send to AI
        """
        prompt = os.getenv('PROMPT_ARTICLES', '')
        # Use default if empty or is a placeholder
        if not prompt or prompt.startswith('[Put in prompt'):
            prompt = cls.DEFAULT_ARTICLES_PROMPT
        return prompt.replace('{MARKET_TITLE}', market_title)
    
    @classmethod
    def get_reddit_prompt(cls, market_title: str) -> str:
        """
        Get Reddit analysis prompt with market title inserted
        
        Args:
            market_title: The Polymarket prediction title
            
        Returns:
            Formatted prompt ready to send to AI
        """
        prompt = os.getenv('PROMPT_REDDIT', '')
        # Use default if empty or is a placeholder
        if not prompt or prompt.startswith('[Put in prompt'):
            prompt = cls.DEFAULT_REDDIT_PROMPT
        return prompt.replace('{MARKET_TITLE}', market_title)
    
    @classmethod
    def get_stocks_prompt(cls, market_title: str) -> str:
        """
        Get stocks analysis prompt with market title inserted
        
        Args:
            market_title: The Polymarket prediction title
            
        Returns:
            Formatted prompt ready to send to AI
        """
        prompt = os.getenv('PROMPT_STOCKS', '')
        # Use default if empty or is a placeholder
        if not prompt or prompt.startswith('[Put in prompt'):
            prompt = cls.DEFAULT_STOCKS_PROMPT
        return prompt.replace('{MARKET_TITLE}', market_title)
    
    @classmethod
    def get_all_prompts(cls, market_title: str) -> Dict[str, str]:
        """
        Get all prompts for a market title
        
        Args:
            market_title: The Polymarket prediction title
            
        Returns:
            Dictionary with all formatted prompts
        """
        return {
            'twitter': cls.get_twitter_prompt(market_title),
            'articles': cls.get_articles_prompt(market_title),
            'reddit': cls.get_reddit_prompt(market_title),
            'stocks': cls.get_stocks_prompt(market_title)
        }


# Convenience functions for direct access
def get_twitter_prompt(market_title: str) -> str:
    """Get Twitter analysis prompt"""
    return MarketPrompts.get_twitter_prompt(market_title)


def get_articles_prompt(market_title: str) -> str:
    """Get articles analysis prompt"""
    return MarketPrompts.get_articles_prompt(market_title)


def get_reddit_prompt(market_title: str) -> str:
    """Get Reddit analysis prompt"""
    return MarketPrompts.get_reddit_prompt(market_title)


def get_stocks_prompt(market_title: str) -> str:
    """Get stocks analysis prompt"""
    return MarketPrompts.get_stocks_prompt(market_title)


def get_all_prompts(market_title: str) -> Dict[str, str]:
    """Get all analysis prompts"""
    return MarketPrompts.get_all_prompts(market_title)


# Example usage
if __name__ == "__main__":
    # Example market
    market = "Will Trump win the 2024 election?"
    
    # Get individual prompts
    twitter_prompt = get_twitter_prompt(market)
    print("Twitter Prompt Length:", len(twitter_prompt))
    
    articles_prompt = get_articles_prompt(market)
    print("Articles Prompt Length:", len(articles_prompt))
    
    reddit_prompt = get_reddit_prompt(market)
    print("Reddit Prompt Length:", len(reddit_prompt))
    
    stocks_prompt = get_stocks_prompt(market)
    print("Stocks Prompt Length:", len(stocks_prompt))
    
    # Or get all at once
    all_prompts = get_all_prompts(market)
    print("\nAll prompts available:", list(all_prompts.keys()))
