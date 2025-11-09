"""
Polymarket Web Scraper
Extracts market data directly from Polymarket HTML pages
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, List, Optional
from datetime import datetime

class PolymarketScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })

    def scrape_market(self, url: str, minimal: bool = False) -> Dict:
        """
        Scrape a Polymarket market page and extract relevant information
        
        Args:
            url: Polymarket market URL
            minimal: If True, return only essential fields for web extension (default: False)
        """
        try:
            print(f"[Scraper] Fetching URL: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract data from the page
            market_data = {
                'url': url,
                'scraped_at': datetime.now().isoformat(),
                'question': self._extract_question(soup),
                'description': self._extract_description(soup),
                'outcomes': self._extract_outcomes(soup),
                'volume': self._extract_volume(soup),
                'liquidity': self._extract_liquidity(soup),
                'end_date': self._extract_end_date(soup),
                'category': self._extract_category(soup),
                'rules': self._extract_rules(soup),
                'resolution_source': self._extract_resolution_source(soup),
                'status': self._extract_status(soup),
                'trends': self._extract_trends(soup),
                'related_markets': self._extract_related_markets(soup),
            }
            
            # Try to extract data from Next.js __NEXT_DATA__ script tag (contains structured data)
            next_data = self._extract_next_data(soup)
            if next_data:
                market_data['raw_data'] = next_data
                # Merge structured data
                market_data = self._merge_next_data(market_data, next_data)
            
            # Filter to minimal fields if requested (for web extension)
            if minimal:
                market_data = self._filter_minimal_fields(market_data)
            
            print(f"[Scraper] Successfully scraped: {market_data['question'][:50]}...")
            return market_data
            
        except Exception as e:
            print(f"[Scraper] Error scraping market: {str(e)}")
            raise Exception(f"Failed to scrape market: {str(e)}")

    def _extract_next_data(self, soup: BeautifulSoup) -> Optional[Dict]:
        """Extract data from Next.js __NEXT_DATA__ script tag"""
        try:
            script = soup.find('script', {'id': '__NEXT_DATA__'})
            if script:
                data = json.loads(script.string)
                return data
        except Exception as e:
            print(f"[Scraper] Could not extract __NEXT_DATA__: {e}")
        return None

    def _merge_next_data(self, market_data: Dict, next_data: Dict) -> Dict:
        """Merge structured Next.js data into market data"""
        try:
            print(f"[Scraper] Parsing __NEXT_DATA__ structure...")
            # Navigate through Next.js data structure to find market info
            props = next_data.get('props', {}).get('pageProps', {})
            
            # Debug: print the keys we find
            print(f"[Scraper] pageProps keys: {list(props.keys()) if isinstance(props, dict) else 'NOT A DICT'}")

            # Polymarket specific structure - check multiple locations
            market_obj = None
            markets_list = []  # For multi-market events
            
            # Try: props.dehydratedState.queries[].state.data (common in Polymarket)
            dehydrated = props.get('dehydratedState', {})
            if isinstance(dehydrated, dict) and 'queries' in dehydrated:
                print(f"[Scraper] Found dehydratedState with {len(dehydrated.get('queries', []))} queries")
                for query in dehydrated.get('queries', []):
                    query_data = query.get('state', {}).get('data')
                    if isinstance(query_data, dict):
                        # Check for event with markets array (multi-market events)
                        if 'markets' in query_data and isinstance(query_data.get('markets'), list):
                            market_obj = query_data
                            markets_list = query_data['markets']
                            print(f"[Scraper] Found EVENT with {len(markets_list)} markets")
                            break
                        # Check if it looks like single market data
                        elif query_data.get('question') or query_data.get('title'):
                            if not market_obj:  # Use first match as fallback
                                market_obj = query_data
                                print(f"[Scraper] Found market in dehydratedState query: {list(query_data.keys())[:10]}")
            
            # Try: props.market or props.event
            if not market_obj:
                for key in ['market', 'event', 'initialData', 'data']:
                    candidate = props.get(key)
                    if isinstance(candidate, dict):
                        if candidate.get('markets') and isinstance(candidate.get('markets'), list):
                            market_obj = candidate
                            markets_list = candidate['markets']
                            print(f"[Scraper] Found EVENT in props.{key} with {len(markets_list)} markets")
                            break
                        elif candidate.get('question') or candidate.get('title'):
                            market_obj = candidate
                            print(f"[Scraper] Found market in props.{key}")
                            break

            if market_obj:
                print(f"[Scraper] Market object keys: {list(market_obj.keys())[:20]}")
                
                # Extract question/title
                question = market_obj.get('question') or market_obj.get('title') or market_obj.get('questionTitle')
                if question:
                    market_data['question'] = question
                    print(f"[Scraper] Question: {question[:80]}...")
                
                # Extract description
                description = market_obj.get('description') or market_obj.get('questionDescription') or market_obj.get('marketDescription')
                if description:
                    market_data['description'] = description
                    print(f"[Scraper] Description: {description[:80]}...")

                # For multi-market events, extract outcomes from the markets array
                if markets_list:
                    print(f"[Scraper] Processing {len(markets_list)} markets from event")
                    normalized = []
                    for idx, market in enumerate(markets_list):
                        if not isinstance(market, dict):
                            continue
                        
                        # Market title becomes outcome title
                        title = (market.get('question') or market.get('title') or 
                                market.get('groupItemTitle') or f'Market {idx+1}')
                        
                        # Extract price - can be in outcomePrices array or direct field
                        raw_price = None
                        outcome_prices = market.get('outcomePrices')
                        if isinstance(outcome_prices, str):
                            # Parse JSON string like '["0.12", "0.88"]'
                            try:
                                import json
                                prices = json.loads(outcome_prices)
                                if isinstance(prices, list) and prices:
                                    # Use "Yes" probability (first one typically)
                                    raw_price = prices[0]
                            except:
                                pass
                        elif isinstance(outcome_prices, list) and outcome_prices:
                            raw_price = outcome_prices[0]
                        
                        # Fallback to other price fields
                        if raw_price is None:
                            for price_key in ['price', 'lastPrice', 'lastTradePrice', 'probability']:
                                if price_key in market:
                                    raw_price = market[price_key]
                                    break
                        
                        price = self._normalize_price(raw_price)
                        print(f"[Scraper]   Market {idx}: {title[:50]} - {raw_price} -> {price}%")
                        
                        normalized.append({
                            'title': title,
                            'price': price,
                            'price_change_24h': market.get('priceChange') or market.get('price_change')
                        })
                    
                    if normalized:
                        market_data['outcomes'] = normalized
                
                # Single market with outcomes array
                else:
                    outcomes_src = market_obj.get('outcomes') or market_obj.get('positions') or market_obj.get('options')
                    
                    # Sometimes outcomes are nested deeper
                    if not outcomes_src and 'market' in market_obj:
                        outcomes_src = market_obj['market'].get('outcomes') or market_obj['market'].get('markets')
                    
                    if isinstance(outcomes_src, list) and outcomes_src:
                        print(f"[Scraper] Found {len(outcomes_src)} outcomes in single market")
                        normalized = []
                        for idx, outcome in enumerate(outcomes_src):
                            print(f"[Scraper] Outcome {idx} keys: {list(outcome.keys()) if isinstance(outcome, dict) else type(outcome)}")
                            
                            if not isinstance(outcome, dict):
                                continue
                                
                            # Title/name
                            title = (outcome.get('title') or outcome.get('name') or 
                                    outcome.get('outcome') or outcome.get('label') or 
                                    outcome.get('ticker') or f'Outcome {idx+1}')
                            
                            # Price - check multiple fields
                            raw_price = None
                            for price_key in ['outcomePrices', 'price', 'lastPrice', 'lastTradePrice', 'probability', 'clobTokenIds']:
                                if price_key in outcome:
                                    price_val = outcome[price_key]
                                    # Handle array of prices
                                    if isinstance(price_val, list) and price_val:
                                        raw_price = price_val[0]
                                    else:
                                        raw_price = price_val
                                    break
                            
                            # Convert price
                            price = self._normalize_price(raw_price)
                            print(f"[Scraper]   {title}: {raw_price} -> {price}%")
                            
                            normalized.append({
                                'title': title,
                                'price': price,
                                'price_change_24h': outcome.get('priceChange') or outcome.get('price_change')
                            })
                        
                        if normalized:
                            market_data['outcomes'] = normalized

                # Numeric fields - check multiple keys
                volume = (market_obj.get('volume') or market_obj.get('volumeNum') or 
                         market_obj.get('volume24hr') or market_obj.get('totalVolume'))
                if volume is not None:
                    parsed_volume = self._parse_human_number(volume)
                    market_data['volume'] = str(parsed_volume)
                    print(f"[Scraper] Volume: {volume} -> {parsed_volume}")
                
                liquidity = (market_obj.get('liquidity') or market_obj.get('liquidityNum') or 
                            market_obj.get('totalLiquidity'))
                if liquidity is not None:
                    parsed_liquidity = self._parse_human_number(liquidity)
                    market_data['liquidity'] = str(parsed_liquidity)
                    print(f"[Scraper] Liquidity: {liquidity} -> {parsed_liquidity}")
                
                # Dates
                end_date = (market_obj.get('endDate') or market_obj.get('end_date') or 
                           market_obj.get('endDateIso') or market_obj.get('closesAt'))
                if end_date:
                    market_data['end_date'] = end_date
                    print(f"[Scraper] End date: {end_date}")
                
                # Category
                category = (market_obj.get('category') or market_obj.get('groupItemTitle') or 
                           market_obj.get('tags', [None])[0] if isinstance(market_obj.get('tags'), list) else None)
                if category:
                    market_data['category'] = category
                    print(f"[Scraper] Category: {category}")
                
                # Status
                status_fields = ['active', 'closed', 'resolved', 'status']
                for field in status_fields:
                    if field in market_obj:
                        status_val = market_obj[field]
                        if isinstance(status_val, bool):
                            if field == 'active' and status_val:
                                market_data['status'] = 'Active'
                            elif field == 'closed' and status_val:
                                market_data['status'] = 'Closed'
                            elif field == 'resolved' and status_val:
                                market_data['status'] = 'Resolved'
                        elif isinstance(status_val, str):
                            market_data['status'] = status_val
                        break
            else:
                print("[Scraper] WARNING: Could not find market data in __NEXT_DATA__")
        except Exception as e:
            print(f"[Scraper] Error merging Next.js data: {e}")
        
        return market_data

    def _extract_question(self, soup: BeautifulSoup) -> str:
        """Extract market question/title"""
        # Try multiple selectors
        selectors = [
            ('h1', {}),
            ('meta', {'property': 'og:title'}),
            ('title', {}),
        ]
        
        for tag, attrs in selectors:
            element = soup.find(tag, attrs)
            if element:
                if tag == 'meta':
                    return element.get('content', '')
                text = element.get_text(strip=True)
                if text and len(text) > 5:
                    return text
        
        return "Unknown Market"

    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract market description"""
        # Try meta description first
        meta = soup.find('meta', {'name': 'description'})
        if meta:
            return meta.get('content', '')
        
        meta = soup.find('meta', {'property': 'og:description'})
        if meta:
            return meta.get('content', '')
        
        # Try to find description paragraph
        desc_classes = ['description', 'market-description', 'c-market-description']
        for cls in desc_classes:
            element = soup.find(class_=re.compile(cls, re.I))
            if element:
                return element.get_text(strip=True)
        
        return ""

    def _extract_outcomes(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract betting outcomes and their current odds"""
        outcomes = []
        
        # Look for outcome/option elements
        outcome_elements = soup.find_all(class_=re.compile(r'outcome|option|market-option|answer', re.I))

        for element in outcome_elements:
            # Try to extract outcome name and price
            name_elem = element.find(class_=re.compile(r'title|name|label|answer-text|option-text', re.I)) or element.find(['h3','h4','span'])
            price_elem = element.find(class_=re.compile(r'price|odd|probability|percent|percent-value', re.I))

            # Also try data attributes (some pages embed values in data-*)
            if not price_elem and element.attrs:
                for k, v in element.attrs.items():
                    if 'price' in k.lower() or 'prob' in k.lower() or 'percent' in k.lower():
                        price_elem = element
                        break

            if name_elem:
                name = name_elem.get_text(strip=True)
                price_text = price_elem.get_text(strip=True) if price_elem and price_elem.get_text(strip=True) else None

                # If no visible price text, check attributes
                if not price_text and element.attrs:
                    for k, v in element.attrs.items():
                        if isinstance(v, str) and re.search(r'\d', v):
                            price_text = v
                            break

                # Default
                if not price_text:
                    price_text = "50%"

                # Extract numeric value
                price_match = re.search(r'(\d+\.?\d*)', price_text)
                raw_price = float(price_match.group(1)) if price_match else 50.0
                price = self._normalize_price(raw_price)

                outcomes.append({
                    'title': name,
                    'price': price,
                })
        
        # If no outcomes found, provide default Yes/No
        if not outcomes:
            outcomes = [
                {'title': 'Yes', 'price': 50.0},
                {'title': 'No', 'price': 50.0}
            ]
        
        return outcomes

    def _extract_volume(self, soup: BeautifulSoup) -> str:
        """Extract trading volume"""
        # try meta or labeled elements first
        text = soup.get_text()
        volume_patterns = [r'volume[:\s]*\$?([\d,\.]+\s*[KMBkmb]?)', r'\$?([\d,\.]+\s*[KMBkmb]?)\s*volume']
        for pattern in volume_patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return match.group(1)

        # try to find numeric volume inside specific spans or labels
        for sel in ['.volume', '.market-volume', '[data-test="volume"]']:
            elem = soup.select_one(sel)
            if elem and elem.get_text(strip=True):
                return elem.get_text(strip=True)

        return "0"

    def _extract_liquidity(self, soup: BeautifulSoup) -> str:
        """Extract market liquidity"""
        liquidity_patterns = [r'liquidity[:\s]*\$?([\d,\.]+\s*[KMBkmb]?)', r'\$?([\d,\.]+\s*[KMBkmb]?)\s*liquidity']
        text = soup.get_text()
        for pattern in liquidity_patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return match.group(1)

        for sel in ['.liquidity', '.market-liquidity', '[data-test="liquidity"]']:
            elem = soup.select_one(sel)
            if elem and elem.get_text(strip=True):
                return elem.get_text(strip=True)

        return "0"

    def _parse_human_number(self, s: Optional[str]) -> float:
        """Convert human-readable numbers like '1.2K' or '$3.4M' to float"""
        if s is None:
            return 0.0
        if isinstance(s, (int, float)):
            return float(s)
        s = str(s).strip().replace('$', '').replace(',', '').lower()
        try:
            # handle suffixes
            if s.endswith('k'):
                return float(s[:-1]) * 1_000
            if s.endswith('m'):
                return float(s[:-1]) * 1_000_000
            if s.endswith('b'):
                return float(s[:-1]) * 1_000_000_000
            return float(re.search(r'(\d+\.?\d*)', s).group(1))
        except Exception:
            return 0.0

    def _normalize_price(self, raw_price: Optional[float]) -> float:
        """Normalize price to a 0-100 percentage value. Accepts decimals (0-1) or percentages (0-100)."""
        try:
            if raw_price is None:
                return 50.0
            price = float(raw_price)
            if price <= 1.01:  # likely a fractional value like 0.52
                return round(price * 100, 2)
            return round(price, 2)
        except Exception:
            return 50.0

    def _extract_end_date(self, soup: BeautifulSoup) -> str:
        """Extract market end/closing date"""
        date_patterns = [
            r'closes?\s*(?:on)?\s*([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'end(?:s|ing)?\s*(?:on)?\s*([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
            r'([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})\s*(?:at|\@)',
        ]
        
        text = soup.get_text()
        for pattern in date_patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return match.group(1)
        
        return "Not specified"

    def _extract_category(self, soup: BeautifulSoup) -> str:
        """Extract market category"""
        # Try breadcrumbs or category links
        breadcrumbs = soup.find(class_=re.compile(r'breadcrumb|category', re.I))
        if breadcrumbs:
            links = breadcrumbs.find_all('a')
            if links:
                return links[-1].get_text(strip=True)
        
        # Try meta tags
        meta = soup.find('meta', {'property': 'article:section'})
        if meta:
            return meta.get('content', 'Uncategorized')
        
        return "Uncategorized"

    def _extract_rules(self, soup: BeautifulSoup) -> str:
        """Extract market resolution rules"""
        rules_section = soup.find(class_=re.compile(r'rules|resolution|conditions', re.I))
        if rules_section:
            return rules_section.get_text(strip=True)
        
        # Look for specific headings
        for heading in soup.find_all(['h2', 'h3', 'h4']):
            if re.search(r'rules|resolution|how.*resolve', heading.get_text(), re.I):
                # Get the content after this heading
                content = []
                for sibling in heading.find_next_siblings():
                    if sibling.name in ['h2', 'h3', 'h4']:
                        break
                    content.append(sibling.get_text(strip=True))
                if content:
                    return ' '.join(content)
        
        return "Rules not found"

    def _extract_resolution_source(self, soup: BeautifulSoup) -> str:
        """Extract the source that will be used for resolution"""
        source_patterns = [
            r'(?:resolved?\s+(?:by|using|via|according to))\s*([^.]+)',
            r'source[:\s]*([^.]+)',
        ]
        
        text = soup.get_text()
        for pattern in source_patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return match.group(1).strip()
        
        return "Not specified"

    def _extract_status(self, soup: BeautifulSoup) -> str:
        """Extract market status (Active, Closed, Resolved)"""
        status_elem = soup.find(class_=re.compile(r'status|state', re.I))
        if status_elem:
            return status_elem.get_text(strip=True)
        
        # Check for common status indicators
        text = soup.get_text()
        if re.search(r'market\s+closed', text, re.I):
            return "Closed"
        elif re.search(r'resolved', text, re.I):
            return "Resolved"
        else:
            return "Active"

    def _extract_trends(self, soup: BeautifulSoup) -> Dict:
        """Extract trend data (24h change, etc.)"""
        trends = {
            'change_24h': None,
            'peak_price': None,
            'low_price': None,
        }
        
        # Look for percentage changes
        change_pattern = r'([+-]?\d+\.?\d*)%\s*(?:24h|24\s*hours?|day)'
        match = re.search(change_pattern, soup.get_text(), re.I)
        if match:
            trends['change_24h'] = f"{match.group(1)}%"
        
        return trends

    def _extract_related_markets(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract related/similar markets"""
        related = []
        
        # Look for related markets section
        related_section = soup.find(class_=re.compile(r'related|similar|other-markets', re.I))
        if related_section:
            links = related_section.find_all('a', href=re.compile(r'/event/|/market/'))
            for link in links[:5]:  # Limit to 5
                related.append({
                    'title': link.get_text(strip=True),
                    'url': f"https://polymarket.com{link.get('href')}"
                })
        
        return related

    def _filter_minimal_fields(self, market_data: Dict) -> Dict:
        """
        Filter market data to only essential fields for web extension use case
        
        For a web extension analyzing news outlets related to market outcomes,
        we only need:
        - Market identification (question, url)
        - Outcomes with current odds
        - Market metadata (status, end date, category for context)
        - Description for understanding the market
        """
        # Extract slug from URL for unique identification
        slug = market_data['url'].split('/')[-1].split('?')[0]
        
        filtered = {
            'market_id': slug,
            'url': market_data['url'],
            'question': market_data['question'],
            'description': market_data['description'],
            'outcomes': [],
            'status': market_data.get('status', 'Active'),
            'end_date': market_data['end_date'],
            'category': market_data.get('category', {}).get('label') if isinstance(market_data.get('category'), dict) else market_data.get('category'),
            'scraped_at': market_data['scraped_at']
        }
        
        # Simplify outcomes to just what's needed for news correlation
        if market_data.get('outcomes'):
            for outcome in market_data['outcomes']:
                filtered['outcomes'].append({
                    'title': outcome['title'],
                    'probability': outcome['price'],  # Renamed for clarity
                    'price_change_24h': outcome.get('price_change_24h')
                })
        
        return filtered


# Example usage
if __name__ == '__main__':
    scraper = PolymarketScraper()
    
    # Test with a market URL
    test_url = "https://polymarket.com/event/presidential-election-winner-2024"
    
    try:
        data = scraper.scrape_market(test_url)
        print("\n" + "="*60)
        print("SCRAPED MARKET DATA")
        print("="*60)
        print(json.dumps(data, indent=2))
    except Exception as e:
        print(f"Error: {e}")
