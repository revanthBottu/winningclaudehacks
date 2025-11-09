"""
Web Search Service
Uses Selenium to scrape DuckDuckGo search results for real article URLs
(DuckDuckGo is bot-friendly and doesn't require CAPTCHA solving)
"""

import os
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from dotenv import load_dotenv

load_dotenv()


class WebSearchService:
    """
    Search for news articles by scraping Google search results with Selenium
    """
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
    
    def _init_driver(self):
        """Initialize Chrome WebDriver"""
        if self.driver:
            return
        
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_page_load_timeout(30)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Chrome driver: {str(e)}")
    
    def _close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def search_news_articles(
        self, 
        query: str, 
        max_results: int = 10,
        days_back: int = 30,
        news_sites: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Search for news articles by scraping Google search results
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            days_back: Only articles from last N days (used in search query)
            news_sites: Optional list of news sites to restrict search to
            
        Returns:
            List of article dicts with title, url, source, snippet
        """
        self._init_driver()
        
        # Build Google search URL with news sites filter
        search_query = query
        if news_sites:
            # Add site: filter for news sites
            sites_filter = " OR ".join([f"site:{site}" for site in news_sites])
            search_query = f"{query} ({sites_filter})"
        
        # Add time filter to search query (DuckDuckGo format)
        search_query += " " + (datetime.now() - timedelta(days=days_back)).strftime('%Y')
        
        # URL encode and create DuckDuckGo search URL
        from urllib.parse import quote_plus
        ddg_url = f"https://duckduckgo.com/html/?q={quote_plus(search_query)}"
        
        articles = []
        
        try:
            print(f"  Searching DuckDuckGo: {query}")
            self.driver.get(ddg_url)
            
            # Wait for search results to load
            time.sleep(2)
            
            # Find all search result links
            try:
                # DuckDuckGo HTML results are in <div> with class 'result'
                search_results = self.driver.find_elements(By.CSS_SELECTOR, 'div.result')
                
                for result in search_results[:max_results]:
                    try:
                        # Extract URL
                        link_element = result.find_element(By.CSS_SELECTOR, 'a.result__a')
                        ddg_url_raw = link_element.get_attribute('href')
                        
                        # DuckDuckGo wraps URLs in redirect, extract actual URL
                        if ddg_url_raw and 'uddg=' in ddg_url_raw:
                            from urllib.parse import unquote, parse_qs, urlparse
                            parsed = urlparse(ddg_url_raw)
                            params = parse_qs(parsed.query)
                            url = unquote(params.get('uddg', [''])[0])
                        else:
                            url = ddg_url_raw
                        
                        # Skip non-article URLs
                        if not url or 'duckduckgo.com' in url:
                            continue
                        
                        # Extract title
                        title = link_element.text if link_element.text else 'Untitled'
                        
                        # Extract snippet/description
                        try:
                            snippet_element = result.find_element(By.CSS_SELECTOR, 'a.result__snippet')
                            snippet = snippet_element.text[:200]
                        except:
                            snippet = ''
                        
                        # Extract source from URL
                        source = self._extract_source(url)
                        
                        articles.append({
                            'title': title,
                            'url': url,
                            'source': source,
                            'snippet': snippet
                        })
                        
                        if len(articles) >= max_results:
                            break
                    
                    except NoSuchElementException:
                        continue
                    except Exception as e:
                        print(f"  Warning: Error parsing result: {str(e)[:50]}")
                        continue
            
            except Exception as e:
                print(f"  Error finding search results: {str(e)}")
        
        except TimeoutException:
            print(f"  Timeout loading search results")
        except Exception as e:
            print(f"  Error during search: {str(e)}")
        finally:
            self._close_driver()
        
        print(f"  Found {len(articles)} articles")
        return articles
    
    def _extract_source(self, url: str) -> str:
        """Extract source name from URL"""
        if 'nytimes.com' in url:
            return 'New York Times'
        elif 'wsj.com' in url:
            return 'Wall Street Journal'
        elif 'reuters.com' in url:
            return 'Reuters'
        elif 'apnews.com' in url:
            return 'Associated Press'
        elif 'cnn.com' in url:
            return 'CNN'
        elif 'bbc.com' in url or 'bbc.co.uk' in url:
            return 'BBC'
        elif 'foxnews.com' in url:
            return 'Fox News'
        elif 'bloomberg.com' in url:
            return 'Bloomberg'
        elif 'theguardian.com' in url:
            return 'The Guardian'
        elif 'washingtonpost.com' in url:
            return 'Washington Post'
        else:
            # Extract domain
            try:
                from urllib.parse import urlparse
                domain = urlparse(url).netloc
                return domain.replace('www.', '').replace('.com', '').title()
            except:
                return 'Unknown'


def search_articles(query: str, max_results: int = 10, headless: bool = True) -> List[Dict]:
    """
    Convenience function to search for articles using Selenium
    
    Args:
        query: Search query
        max_results: Maximum number of results
        headless: Run browser in headless mode
        
    Returns:
        List of articles
    """
    # Major news outlets to filter by
    news_sites = [
        'nytimes.com', 'wsj.com', 'reuters.com', 'apnews.com',
        'cnn.com', 'bbc.com', 'foxnews.com', 'bloomberg.com',
        'washingtonpost.com', 'theguardian.com', 'nbcnews.com',
        'abcnews.go.com', 'cbsnews.com', 'usatoday.com'
    ]
    
    service = WebSearchService(headless=headless)
    return service.search_news_articles(
        query=query,
        max_results=max_results,
        days_back=30,
        news_sites=news_sites
    )


# Context manager support
class SearchSession:
    """Context manager for web search sessions"""
    
    def __init__(self, headless: bool = True):
        self.service = WebSearchService(headless=headless)
    
    def search(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search for articles"""
        news_sites = [
            'nytimes.com', 'wsj.com', 'reuters.com', 'apnews.com',
            'cnn.com', 'bbc.com', 'foxnews.com', 'bloomberg.com'
        ]
        return self.service.search_news_articles(
            query=query,
            max_results=max_results,
            news_sites=news_sites
        )
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.service._close_driver()
