// Example usage of the Polymarket API service
// Run this file to test the API functionality

import { polymarketApi, convertToAnalyticsData, type PolymarketMarket } from './polymarketApi';

/**
 * Example 1: Search for markets by keyword
 */
async function searchExample() {
  console.log('\n=== Searching for "Trump" markets ===');
  
  try {
    const results = await polymarketApi.searchMarkets('Trump', 3);
    
    console.log(`Found ${results.total} markets`);
    
    results.markets.forEach((market, index) => {
      console.log(`\n${index + 1}. ${market.question}`);
      console.log(`   ID: ${market.id}`);
      console.log(`   Volume: $${market.volume.toLocaleString()}`);
      console.log(`   Category: ${market.category}`);
      console.log(`   URL: ${market.url}`);
      
      if (market.outcomes.length > 0) {
        console.log(`   Outcomes:`);
        market.outcomes.forEach(outcome => {
          console.log(`     - ${outcome.title}: ${outcome.price.toFixed(1)}¢`);
        });
      }
    });
  } catch (error) {
    console.error('Search failed:', error);
  }
}

/**
 * Example 2: Get market by direct ID
 */
async function getByIdExample() {
  console.log('\n=== Getting market by ID ===');
  
  try {
    // Replace with an actual condition ID
    const conditionId = '0x...'; // You'll get this from search results
    const market = await polymarketApi.getMarketById(conditionId);
    
    console.log(`Question: ${market.question}`);
    console.log(`Description: ${market.description}`);
    console.log(`Volume: $${market.volume.toLocaleString()}`);
    console.log(`Liquidity: $${market.liquidity.toLocaleString()}`);
    console.log(`Active: ${market.active}`);
    console.log(`End Date: ${new Date(market.endDate).toLocaleDateString()}`);
  } catch (error) {
    console.error('Get by ID failed:', error);
  }
}

/**
 * Example 3: Get market by URL
 */
async function getByUrlExample() {
  console.log('\n=== Getting market by URL ===');
  
  try {
    const url = 'https://polymarket.com/event/will-donald-trump-win-the-2024-us-presidential-election';
    const market = await polymarketApi.getMarket(url);
    
    console.log(`Question: ${market.question}`);
    console.log(`Category: ${market.category}`);
    console.log(`Volume: $${market.volume.toLocaleString()}`);
    
    console.log('\nOutcomes:');
    market.outcomes.forEach(outcome => {
      console.log(`  ${outcome.title}: ${outcome.price.toFixed(1)}%`);
    });
  } catch (error) {
    console.error('Get by URL failed:', error);
  }
}

/**
 * Example 4: Get market by slug
 */
async function getBySlugExample() {
  console.log('\n=== Getting market by slug ===');
  
  try {
    const slug = 'will-donald-trump-win-the-2024-us-presidential-election';
    const market = await polymarketApi.getMarket(slug);
    
    console.log(`Question: ${market.question}`);
    console.log(`URL: ${market.url}`);
  } catch (error) {
    console.error('Get by slug failed:', error);
  }
}

/**
 * Example 5: Get active markets
 */
async function getActiveMarketsExample() {
  console.log('\n=== Getting active markets ===');
  
  try {
    const markets = await polymarketApi.getActiveMarkets(5);
    
    console.log(`Found ${markets.length} active markets:\n`);
    
    markets.forEach((market, index) => {
      console.log(`${index + 1}. ${market.question}`);
      console.log(`   Volume: $${market.volume.toLocaleString()}`);
      console.log(`   Category: ${market.category}`);
      console.log(`   Ends: ${new Date(market.endDate).toLocaleDateString()}\n`);
    });
  } catch (error) {
    console.error('Get active markets failed:', error);
  }
}

/**
 * Example 6: Get markets by category
 */
async function getByCategoryExample() {
  console.log('\n=== Getting markets by category ===');
  
  try {
    const category = 'Politics';
    const markets = await polymarketApi.getMarketsByCategory(category, 5);
    
    console.log(`Found ${markets.length} markets in ${category}:\n`);
    
    markets.forEach((market, index) => {
      console.log(`${index + 1}. ${market.question}`);
      console.log(`   Volume: $${market.volume.toLocaleString()}\n`);
    });
  } catch (error) {
    console.error('Get by category failed:', error);
  }
}

/**
 * Example 7: Convert to Analytics Data format
 */
async function convertToAnalyticsExample() {
  console.log('\n=== Converting to Analytics Data format ===');
  
  try {
    const results = await polymarketApi.searchMarkets('election', 1);
    
    if (results.markets.length > 0) {
      const market = results.markets[0];
      const analyticsData = convertToAnalyticsData(market);
      
      console.log('Original Polymarket data:');
      console.log(JSON.stringify(market, null, 2));
      
      console.log('\n\nConverted Analytics data:');
      console.log(JSON.stringify(analyticsData, null, 2));
    }
  } catch (error) {
    console.error('Conversion failed:', error);
  }
}

/**
 * Example 8: Universal getter (works with any identifier)
 */
async function universalGetterExample() {
  console.log('\n=== Universal Getter Examples ===');
  
  const identifiers = [
    'https://polymarket.com/event/will-trump-win-2024',
    'will-trump-win-2024',
    'Trump 2024',
  ];
  
  for (const identifier of identifiers) {
    try {
      console.log(`\nTrying: "${identifier}"`);
      const market = await polymarketApi.getMarket(identifier);
      console.log(`✓ Found: ${market.question}`);
    } catch (error) {
      console.log(`✗ Failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }
}

// Run all examples
async function runAllExamples() {
  console.log('='.repeat(60));
  console.log('POLYMARKET API EXAMPLES');
  console.log('='.repeat(60));
  
  await searchExample();
  await getActiveMarketsExample();
  // await getByUrlExample(); // Uncomment with a real URL
  // await getByCategoryExample();
  // await convertToAnalyticsExample();
  // await universalGetterExample();
  
  console.log('\n' + '='.repeat(60));
  console.log('Examples completed!');
  console.log('='.repeat(60));
}

// Export for use in other files
export {
  searchExample,
  getByIdExample,
  getByUrlExample,
  getBySlugExample,
  getActiveMarketsExample,
  getByCategoryExample,
  convertToAnalyticsExample,
  universalGetterExample,
  runAllExamples,
};

// Run if executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  runAllExamples().catch(console.error);
}
