/**
 * Example: Using Twitter Background Service
 *
 * This demonstrates how to search for a user and get their tweets
 * from the last 2 weeks without exposing API keys.
 */

import {
  searchUserAndFetchTweets,
  fetchUserRecentTweets,
  getCachedUserTweets,
} from "@/lib/twitterService";

// Example 1: Search for a user and fetch their recent tweets
async function searchUser(username: string) {
  try {
    console.log(`Searching for @${username}...`);

    const data = await searchUserAndFetchTweets(username);

    console.log(`✓ Found ${data.count} tweets from @${data.username}`);
    console.log(`Cached at: ${data.cached_at}`);

    // Display tweets
    data.tweets.forEach((tweet, index) => {
      console.log(`\n${index + 1}. ${tweet.text}`);
      console.log(`   Posted: ${tweet.created_at}`);
    });

    return data;
  } catch (error) {
    console.error(`Error fetching tweets:`, error);
    throw error;
  }
}

// Example 2: Get cached tweets (no API call)
async function getCachedTweets(username: string) {
  try {
    const data = await getCachedUserTweets(username);
    console.log(`Cached tweets for @${username}: ${data.count} tweets`);
    return data;
  } catch (error) {
    console.error(`Error getting cached tweets:`, error);
    throw error;
  }
}

// Example 3: Monitor multiple users
async function monitorUsers(usernames: string[]) {
  const results: any[] = [];
  
  for (const username of usernames) {
    const data = await fetchUserRecentTweets(username);
    results.push(data);
    console.log(`✓ @${username}: ${data.count} tweets`);
  }
  
  return results;
}// Usage examples:

// Search for Elon Musk's recent tweets
// searchUser('elonmusk');

// Get cached tweets (fast, no API call)
// getCachedTweets('elonmusk');

// Monitor multiple users
// monitorUsers(['elonmusk', 'sama', 'VitalikButerin']);

export { searchUser, getCachedTweets, monitorUsers };
