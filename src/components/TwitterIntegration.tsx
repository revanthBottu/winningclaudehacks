import { useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "./ui/card";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import {
  searchTwitter,
  getCommunityMembers,
  getUserProfile,
  getTweets,
} from "../lib/twitterApi";

export function TwitterIntegration() {
  const [searchQuery, setSearchQuery] = useState("");
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const data = await searchTwitter({ query: searchQuery, count: 20 });
      setResults(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to search Twitter");
    } finally {
      setLoading(false);
    }
  };

  const handleGetCommunity = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getCommunityMembers("1506779564160258059");
      setResults(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to get community members"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle>Twitter/X Integration</CardTitle>
        <CardDescription>
          Search tweets, get user profiles, and explore communities
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex gap-2">
          <Input
            placeholder="Search Twitter..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
          />
          <Button onClick={handleSearch} disabled={loading}>
            {loading ? "Searching..." : "Search"}
          </Button>
        </div>

        <Button
          onClick={handleGetCommunity}
          disabled={loading}
          variant="outline"
          className="w-full"
        >
          Get Community Members
        </Button>

        {error && (
          <div className="p-4 bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 rounded-md">
            {error}
          </div>
        )}

        {results && (
          <div className="mt-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-md max-h-96 overflow-y-auto">
            <pre className="text-xs whitespace-pre-wrap">
              {JSON.stringify(results, null, 2)}
            </pre>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
