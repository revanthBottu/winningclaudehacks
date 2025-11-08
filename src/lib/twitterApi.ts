// Twitter API Backend URL
const API_BASE =
  import.meta.env.VITE_TWITTER_API_URL || "http://localhost:5000/api";

export interface TwitterSearchParams {
  query?: string;
  count?: number;
  community_id?: string;
}

export async function searchTwitter(params: TwitterSearchParams) {
  const queryParams = new URLSearchParams({
    query: params.query || "",
    count: String(params.count || 10),
  });

  const response = await fetch(`${API_BASE}/twitter/search?${queryParams}`, {
    method: "GET",
  });

  if (!response.ok) {
    throw new Error(`Twitter API error: ${response.statusText}`);
  }

  return await response.json();
}

export async function getCommunityMembers(communityId: string) {
  const response = await fetch(`${API_BASE}/twitter/community/${communityId}`, {
    method: "GET",
  });

  if (!response.ok) {
    throw new Error(`Twitter API error: ${response.statusText}`);
  }

  return await response.json();
}

export async function getUserProfile(username: string) {
  const response = await fetch(
    `${API_BASE}/twitter/user/${username}`,
    {
      method: "GET",
    }
  );

  if (!response.ok) {
    throw new Error(`Twitter API error: ${response.statusText}`);
  }

  return await response.json();
}

export async function getTweets(userId: string, count: number = 10) {
  const response = await fetch(
    `${API_BASE}/twitter/timeline/${userId}?count=${count}`,
    {
      method: "GET",
    }
  );

  if (!response.ok) {
    throw new Error(`Twitter API error: ${response.statusText}`);
  }

  return await response.json();
}
