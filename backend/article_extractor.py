"""
Article Extractor Module
Uses Selenium to extract clean article text from URLs
Removes navigation, ads, footers, and other non-content elements
"""

import os
import re
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException


class ArticleExtractor:
    """
    Extract clean article content from URLs using Selenium
    """
    
    def __init__(self, headless: bool = True):
        """
        Initialize the article extractor
        
        Args:
            headless: Run browser in headless mode (no GUI)
        """
        self.headless = headless
        self.driver = None
    
    def _init_driver(self):
        """Initialize the Chrome WebDriver"""
        if self.driver:
            return
        
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_page_load_timeout(60)  # Increased from 30 to 60 seconds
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
    
    def _extract_article_content(self, url: str) -> Optional[str]:
        """
        Extract main article content from a URL
        
        Args:
            url: The article URL
            
        Returns:
            Extracted article text or None if extraction fails
        """
        try:
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Remove common noise elements
            noise_selectors = [
                'header', 'nav', 'footer', '.cookie-banner', '.advertisement', 
                '.ad', '.sidebar', '.related-articles', '.comments', '#comments',
                '.social-share', '.newsletter-signup', 'aside', '.promo'
            ]
            for selector in noise_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        self.driver.execute_script("arguments[0].remove();", element)
                except:
                    continue
            
            article_text = None
            
            # Method 1: Try specific article content selectors
            article_selectors = [
                'article[role="main"]',
                'article .article-body',
                'article .article-content',
                '.article-body',
                '.article-content',
                '.post-content',
                '.entry-content',
                '[itemprop="articleBody"]',
                '.story-body',
                '#article-body',
                'main article',
                'article',
                '[role="article"]',
            ]
            
            for selector in article_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        text = elements[0].text.strip()
                        if text and len(text) > 200:  # Min 200 chars
                            article_text = text
                            break
                except:
                    continue
            
            # Method 2: Find main content area and extract paragraphs
            if not article_text or len(article_text) < 200:
                main_selectors = ['main', 'article', '[role="main"]', '.main-content']
                for selector in main_selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if elements:
                            paragraphs = elements[0].find_elements(By.TAG_NAME, 'p')
                            text = '\n\n'.join([p.text.strip() for p in paragraphs if p.text.strip() and len(p.text.strip()) > 20])
                            if text and len(text) > 200:
                                article_text = text
                                break
                    except:
                        continue
            
            # Method 3: Fallback - get all meaningful paragraphs
            if not article_text or len(article_text) < 200:
                paragraphs = self.driver.find_elements(By.TAG_NAME, 'p')
                # Filter out short paragraphs (likely navigation/ads)
                meaningful_paragraphs = [
                    p.text.strip() for p in paragraphs 
                    if p.text.strip() and len(p.text.strip()) > 30
                ]
                article_text = '\n\n'.join(meaningful_paragraphs)
            
            # Clean up the text
            if article_text:
                # Remove common cookie/privacy notice text
                lines = article_text.split('\n')
                filtered_lines = []
                for line in lines:
                    line = line.strip()
                    # Skip common noise phrases
                    if any(phrase in line.lower() for phrase in [
                        'click "agree"', 'terms of use', 'privacy policy',
                        'cookie', 'subscribe to our newsletter', 'sign up',
                        'follow us on', 'share this article'
                    ]):
                        continue
                    if line:
                        filtered_lines.append(line)
                
                article_text = '\n'.join(filtered_lines)
            
            return article_text.strip() if article_text and len(article_text) > 100 else None
            
        except TimeoutException:
            print(f"  ⚠ Timeout loading {url}")
            return None
        except WebDriverException as e:
            print(f"  ⚠ WebDriver error for {url}: {str(e)[:100]}")
            return None
        except Exception as e:
            print(f"  ⚠ Error extracting {url}: {str(e)[:100]}")
            return None
    
    def extract_article(self, url: str, title: str = "") -> Dict:
        """
        Extract article content from a URL
        
        Args:
            url: The article URL
            title: Optional article title
            
        Returns:
            Dictionary with url, title, content, success status
        """
        self._init_driver()
        
        print(f"Extracting: {url}")
        
        content = self._extract_article_content(url)
        
        if content:
            word_count = len(content.split())
            print(f"  ✓ Extracted {word_count} words")
            return {
                "url": url,
                "title": title or self._sanitize_title(url),
                "content": content,
                "word_count": word_count,
                "success": True
            }
        else:
            print(f"  ✗ Failed to extract content")
            return {
                "url": url,
                "title": title or self._sanitize_title(url),
                "content": "",
                "word_count": 0,
                "success": False,
                "error": "Could not extract article content"
            }
    
    def extract_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        Extract content from multiple articles
        
        Args:
            articles: List of dicts with 'url' and optionally 'title'
            
        Returns:
            List of extraction results
        """
        results = []
        
        try:
            self._init_driver()
            
            for i, article in enumerate(articles, 1):
                url = article.get('url', '')
                title = article.get('title', '')
                
                print(f"\n[{i}/{len(articles)}] {title or url}")
                
                if not url:
                    results.append({
                        "url": "",
                        "title": title,
                        "content": "",
                        "success": False,
                        "error": "No URL provided"
                    })
                    continue
                
                result = self.extract_article(url, title)
                results.append(result)
        
        finally:
            self._close_driver()
        
        return results
    
    def _sanitize_title(self, text: str) -> str:
        """
        Sanitize text to create valid filename
        
        Args:
            text: Text to sanitize
            
        Returns:
            Sanitized string safe for filenames
        """
        # Remove URL scheme and extract domain/path
        text = re.sub(r'https?://', '', text)
        
        # Replace invalid filename characters
        text = re.sub(r'[<>:"/\\|?*]', '_', text)
        
        # Limit length
        if len(text) > 100:
            text = text[:100]
        
        return text.strip('_')
    
    def save_article(self, article_data: Dict, output_dir: str) -> str:
        """
        Save extracted article to a text file
        
        Args:
            article_data: Article data dictionary from extract_article()
            output_dir: Directory to save the file
            
        Returns:
            Path to saved file
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # Create filename from title
        title = article_data.get('title', 'article')
        safe_title = self._sanitize_title(title)
        filename = f"{safe_title}.txt"
        filepath = os.path.join(output_dir, filename)
        
        # Write article content
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(f"ARTICLE: {article_data.get('title', 'Untitled')}\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"URL: {article_data.get('url', 'N/A')}\n")
            f.write(f"Word Count: {article_data.get('word_count', 0)}\n")
            f.write(f"Success: {article_data.get('success', False)}\n")
            f.write("\n" + "=" * 80 + "\n\n")
            
            if article_data.get('success'):
                f.write(article_data.get('content', ''))
            else:
                f.write(f"ERROR: {article_data.get('error', 'Unknown error')}\n")
            
            f.write("\n\n" + "=" * 80 + "\n")
            f.write("END OF ARTICLE\n")
            f.write("=" * 80 + "\n")
        
        return filepath
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self._close_driver()


# Convenience functions
def extract_single_article(url: str, title: str = "", headless: bool = True) -> Dict:
    """
    Extract a single article (convenience function)
    
    Args:
        url: Article URL
        title: Optional title
        headless: Run in headless mode
        
    Returns:
        Article extraction result
    """
    with ArticleExtractor(headless=headless) as extractor:
        return extractor.extract_article(url, title)


def extract_multiple_articles(articles: List[Dict], headless: bool = True) -> List[Dict]:
    """
    Extract multiple articles (convenience function)
    
    Args:
        articles: List of article dicts with 'url' and optionally 'title'
        headless: Run in headless mode
        
    Returns:
        List of extraction results
    """
    with ArticleExtractor(headless=headless) as extractor:
        return extractor.extract_articles(articles)
