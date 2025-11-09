"""
Test script for stock analysis pipeline
Tests the complete flow: Claude AI -> Finnhub API

Uses Claude to identify relevant stocks, then fetches real-time data from Finnhub
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
import anthropic

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from market_prompts import get_stocks_prompt
from stock_data_service import StockDataService

# Load environment variables
load_dotenv()

def test_stock_analysis():
    """
    Test the complete stock analysis pipeline
    """
    # Test market
    market_title = "# of views of next MrBeast video on day 1?"
    
    print("=" * 80)
    print(f"TESTING STOCK ANALYSIS PIPELINE")
    print(f"Market: {market_title}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 80)
    print()
    
    # Step 1: Generate stocks prompt
    print("STEP 1: Generating Stocks Analysis Prompt")
    print("-" * 80)
    stocks_prompt = get_stocks_prompt(market_title)
    print(f"Prompt generated ({len(stocks_prompt)} characters)")
    print()
    
    # Step 2: Send prompt to Claude
    print("STEP 2: Sending Prompt to Claude AI")
    print("-" * 80)
    
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY not found in .env file")
        return
    
    stocks = []
    
    try:
        client = anthropic.Anthropic(api_key=api_key)
        
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=8192,
            messages=[{
                "role": "user",
                "content": stocks_prompt
            }]
        )
        
        claude_response = message.content[0].text
        print(f"Claude response received ({len(claude_response)} characters)")
        print()
        
        # Parse JSON response
        try:
            claude_data = json.loads(claude_response)
            stocks = claude_data.get('stocks', [])
            print(f"Found {len(stocks)} stocks:")
            for stock in stocks:
                ticker = stock.get('ticker', 'N/A')
                company = stock.get('company', 'Unknown')
                impact = stock.get('impact', 'N/A')
                print(f"  - {ticker} ({company}) - Impact: {impact}")
            print()
        except json.JSONDecodeError:
            print("WARNING: Could not parse Claude response as JSON")
            stocks = []
            claude_data = {"error": "Invalid JSON response"}
    
    except Exception as e:
        print(f"ERROR calling Claude API: {str(e)}")
        claude_response = f"ERROR: {str(e)}"
        claude_data = {"error": str(e)}
        stocks = []
    
    # Step 3: Fetch stock data from Finnhub
    print("STEP 3: Fetching Stock Data from Finnhub API")
    print("-" * 80)
    
    stock_results = []
    
    if stocks:
        try:
            stock_service = StockDataService()
            
            # Test with all stocks identified
            print(f"Fetching data for {len(stocks)} stocks...")
            print()
            
            for stock in stocks:
                ticker = stock.get('ticker', '')
                
                if not ticker:
                    print(f"  ✗ No ticker provided")
                    stock_results.append({
                        "stock_info": stock,
                        "success": False,
                        "error": "No ticker provided"
                    })
                    continue
                
                try:
                    result = stock_service.get_stock_data_full(ticker)
                    
                    # Combine Claude info with Finnhub data
                    combined_result = {
                        "stock_info": stock,
                        "finnhub_data": result,
                        "success": result['success']
                    }
                    
                    stock_results.append(combined_result)
                    print()
                    
                except Exception as e:
                    print(f"  ✗ Error: {str(e)}")
                    stock_results.append({
                        "stock_info": stock,
                        "success": False,
                        "error": str(e)
                    })
                    print()
        
        except Exception as e:
            print(f"ERROR initializing Stock Data Service: {str(e)}")
            print()
    else:
        print("No stocks to fetch (Claude did not return stocks)")
        print()
    
    # Step 4: Save results
    print("STEP 4: Saving Results")
    print("-" * 80)
    
    output = {
        "test_info": {
            "market_title": market_title,
            "timestamp": datetime.now().isoformat(),
            "test_purpose": "Test complete pipeline: Claude -> Finnhub API"
        },
        "step_1_prompt": {
            "prompt": stocks_prompt,
            "length": len(stocks_prompt)
        },
        "step_2_claude": {
            "raw_response": claude_response,
            "parsed_data": claude_data,
            "stocks_found": stocks
        },
        "step_3_finnhub": {
            "results": stock_results,
            "total_stocks_tested": len(stock_results)
        }
    }
    
    # Save to JSON file
    output_dir = "test_stocks_output"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "test_results.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Results saved to: {output_file}")
    
    # Save to readable text file
    text_file = os.path.join(output_dir, "test_results.txt")
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("STOCK ANALYSIS PIPELINE TEST RESULTS\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Market Title: {market_title}\n")
        f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 1: STOCKS ANALYSIS PROMPT\n")
        f.write("-" * 80 + "\n")
        f.write(stocks_prompt)
        f.write("\n\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 2: CLAUDE AI RESPONSE\n")
        f.write("-" * 80 + "\n")
        f.write(claude_response)
        f.write("\n\n" + "=" * 80 + "\n\n")
        
        f.write("STEP 3: FINNHUB API RESULTS\n")
        f.write("-" * 80 + "\n")
        if stock_results:
            for i, result in enumerate(stock_results, 1):
                stock_info = result['stock_info']
                f.write(f"\n{i}. {stock_info.get('ticker', 'N/A')} - {stock_info.get('company', 'Unknown')}\n")
                f.write(f"   Impact: {stock_info.get('impact', 'N/A')}\n")
                f.write(f"   Relevance: {stock_info.get('relevance', 'N/A')}\n")
                
                if result['success']:
                    finnhub = result['finnhub_data']
                    quote = finnhub.get('quote', {})
                    profile = finnhub.get('profile', {})
                    
                    if quote:
                        f.write(f"\n   PRICE & TRADING:\n")
                        f.write(f"   • Current Price: ${quote.get('current_price', 0):.2f}\n")
                        f.write(f"   • Change: {quote.get('change', 0):+.2f} ({quote.get('percent_change', 0):+.2f}%)\n")
                        f.write(f"   • Day Range: ${quote.get('low', 0):.2f} - ${quote.get('high', 0):.2f}\n")
                        f.write(f"   • Volume: {quote.get('volume', 0):,} (Avg: {quote.get('avg_volume', 0):,})\n")
                        f.write(f"   • 52-Week Range: ${quote.get('fifty_two_week_low', 0):.2f} - ${quote.get('fifty_two_week_high', 0):.2f}\n")
                        f.write(f"   • 52-Week Change: {quote.get('fifty_two_week_change_percent', 0):+.2f}%\n")
                    
                    if profile:
                        f.write(f"\n   COMPANY INFO:\n")
                        f.write(f"   • Name: {profile.get('name', 'N/A')}\n")
                        f.write(f"   • Industry: {profile.get('industry', 'N/A')}\n")
                        f.write(f"   • Sector: {profile.get('sector', 'N/A')}\n")
                        f.write(f"   • Country: {profile.get('country', 'N/A')}\n")
                        f.write(f"   • Employees: {profile.get('employees', 0):,}\n")
                        
                        f.write(f"\n   VALUATION:\n")
                        f.write(f"   • Market Cap: {profile.get('market_cap_formatted', 'N/A')}\n")
                        f.write(f"   • Enterprise Value: {profile.get('enterprise_value_formatted', 'N/A')}\n")
                        f.write(f"   • P/E Ratio: {profile.get('pe_ratio', 'N/A')}\n")
                        f.write(f"   • Forward P/E: {profile.get('forward_pe', 'N/A')}\n")
                        f.write(f"   • Price to Book: {profile.get('price_to_book', 'N/A')}\n")
                        f.write(f"   • Price to Sales: {profile.get('price_to_sales', 'N/A')}\n")
                        
                        f.write(f"\n   FINANCIAL HEALTH:\n")
                        f.write(f"   • Revenue: {profile.get('revenue_formatted', 'N/A')}\n")
                        
                        profit_margin = profile.get('profit_margin')
                        if profit_margin is not None:
                            f.write(f"   • Profit Margin: {profit_margin}%\n")
                        else:
                            f.write(f"   • Profit Margin: N/A\n")
                        
                        operating_margin = profile.get('operating_margin')
                        if operating_margin is not None:
                            f.write(f"   • Operating Margin: {operating_margin}%\n")
                        else:
                            f.write(f"   • Operating Margin: N/A\n")
                        
                        roe = profile.get('roe')
                        if roe is not None:
                            f.write(f"   • Return on Equity: {roe}%\n")
                        else:
                            f.write(f"   • Return on Equity: N/A\n")
                        
                        debt_to_equity = profile.get('debt_to_equity')
                        if debt_to_equity is not None:
                            f.write(f"   • Debt to Equity: {debt_to_equity}\n")
                        else:
                            f.write(f"   • Debt to Equity: N/A\n")
                        
                        current_ratio = profile.get('current_ratio')
                        if current_ratio is not None:
                            f.write(f"   • Current Ratio: {current_ratio}\n")
                        else:
                            f.write(f"   • Current Ratio: N/A\n")
                        
                        f.write(f"\n   GROWTH & PERFORMANCE:\n")
                        
                        revenue_growth = profile.get('revenue_growth')
                        if revenue_growth is not None:
                            f.write(f"   • Revenue Growth: {revenue_growth}%\n")
                        else:
                            f.write(f"   • Revenue Growth: N/A\n")
                        
                        earnings_growth = profile.get('earnings_growth')
                        if earnings_growth is not None:
                            f.write(f"   • Earnings Growth: {earnings_growth}%\n")
                        else:
                            f.write(f"   • Earnings Growth: N/A\n")
                        
                        beta = profile.get('beta')
                        if beta is not None:
                            f.write(f"   • Beta: {beta}\n")
                        else:
                            f.write(f"   • Beta: N/A\n")
                        
                        f.write(f"\n   ANALYST OUTLOOK:\n")
                        f.write(f"   • Rating: {profile.get('analyst_rating', 'N/A')}\n")
                        f.write(f"   • Recommendation: {profile.get('recommendation', 'N/A')}\n")
                        
                        target_price = profile.get('target_price')
                        if target_price:
                            f.write(f"   • Target Price: ${target_price:.2f}\n")
                        else:
                            f.write(f"   • Target Price: N/A\n")
                else:
                    f.write(f"   ✗ Error: {result.get('error', 'Unknown error')}\n")
        else:
            f.write("No stock results (no stocks provided by Claude)\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("END OF TEST RESULTS\n")
        f.write("=" * 80 + "\n")
    
    print(f"Readable results saved to: {text_file}")
    print()
    
    # Print summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"✓ Prompt generated: {len(stocks_prompt)} characters")
    print(f"✓ Claude API called: {len(claude_response)} characters response")
    print(f"✓ Stocks identified: {len(stocks)}")
    print(f"✓ Stocks tested: {len(stock_results)}")
    successful_fetches = sum(1 for r in stock_results if r.get('success'))
    print(f"✓ Successful data fetches: {successful_fetches}/{len(stock_results)}")
    print()
    print(f"Results saved to:")
    print(f"  - {output_file} (JSON format)")
    print(f"  - {text_file} (Human-readable)")
    print()


if __name__ == "__main__":
    test_stock_analysis()
