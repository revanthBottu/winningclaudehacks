/**
 * Twitter Background Service API
 * Fetches tweets from the backend service (no direct API calls from frontend)
 */

const API_BASE =
  import.meta.env.VITE_TWITTER_API_URL || "http://localhost:5000/api";

export interface Tweet {
  id: string;
  text: string;
  created_at: string;
  user?: {
    screen_name: string;
    name: string;
  };
  [key: string]: any;
}

export interface UserTweetsResponse {
  username: string;
  tweets: Tweet[];
  count: number;
  cached_at: string | null;
  from_cache: boolean;
}

/**
 * Fetch recent tweets for a user (last 2 weeks)
 * This runs in the background and uses caching
 */
export async function fetchUserRecentTweets(
  username: string,
  forceRefresh: boolean = false
): Promise<UserTweetsResponse> {
  const url = `${API_BASE}/twitter/user/${username}/tweets/recent${
    forceRefresh ? "?refresh=true" : ""
  }`;

  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(`Failed to fetch tweets: ${response.statusText}`);
  }

  return await response.json();
}

/**
 * Get cached tweets for a user without making API calls
 */
export async function getCachedUserTweets(
  username: string
): Promise<UserTweetsResponse> {
  const response = await fetch(`${API_BASE}/twitter/cache/${username}`);

  if (!response.ok) {
    throw new Error(`Failed to get cached tweets: ${response.statusText}`);
  }

  return await response.json();
}

/**
 * Search for a user and start fetching their tweets in the background
 */
export async function searchUserAndFetchTweets(
  username: string
): Promise<UserTweetsResponse> {
  // Remove @ if present
  const cleanUsername = username.replace(/^@/, "");

  // Fetch tweets (will cache in background)
  return await fetchUserRecentTweets(cleanUsername, true);
}
