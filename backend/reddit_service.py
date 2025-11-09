"""Utility helpers for fetching Reddit thread metadata via the public JSON API."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional
from urllib.parse import urlparse, urlunparse

import requests


DEFAULT_USER_AGENT = (
    "winningclaudehacks/0.1 (+https://github.com/github/spark-mcp-template)"
)


@dataclass
class RedditThread:
    """Simple container for Reddit thread metadata."""

    title: str
    subreddit: str
    url: str
    permalink: str
    author: Optional[str]
    upvotes: int
    comments: int
    created_utc: Optional[float]
    selftext: str
    top_comment: Optional[Dict[str, Any]]

    @property
    def created_at_iso(self) -> Optional[str]:
        """Return the created timestamp in ISO format when available."""
        if self.created_utc is None:
            return None
        try:
            from datetime import datetime, timezone

            return datetime.fromtimestamp(self.created_utc, tz=timezone.utc).isoformat()
        except Exception:  # pragma: no cover - defensive guard
            return None


class RedditService:
    """Fetch Reddit threads using the public JSON endpoints."""

    def __init__(self, *, user_agent: Optional[str] = None, timeout: int = 15) -> None:
        self.timeout = timeout
        agent = user_agent or os.getenv("REDDIT_USER_AGENT") or DEFAULT_USER_AGENT
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": agent})

    def _ensure_json_url(self, url: str) -> str:
        """Return a Reddit JSON endpoint for the given thread URL."""
        parsed = urlparse(url)
        if not parsed.scheme:
            parsed = parsed._replace(scheme="https")
        if not parsed.netloc:
            parsed = parsed._replace(netloc="www.reddit.com")
        path = parsed.path
        if not path.endswith(".json"):
            if path.endswith("/"):
                path = f"{path}index.json"
            else:
                path = f"{path}.json"
        parsed = parsed._replace(path=path)
        query = parsed.query
        if "raw_json=1" not in query:
            query = f"{query}&raw_json=1" if query else "raw_json=1"
        parsed = parsed._replace(query=query)
        return urlunparse(parsed)

    def _normalise_url(self, url: str) -> str:
        parsed = urlparse(url)
        if not parsed.scheme:
            parsed = parsed._replace(scheme="https")
        if not parsed.netloc:
            parsed = parsed._replace(netloc="www.reddit.com")
        return urlunparse(parsed)

    def fetch_thread(self, url: str) -> Optional[RedditThread]:
        """Fetch metadata for a single Reddit thread."""
        if not url:
            return None
        json_url = self._ensure_json_url(url)
        try:
            response = self.session.get(json_url, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException:
            return None
        except ValueError:
            return None

        if not isinstance(payload, list) or not payload:
            return None

        try:
            post_data = payload[0]["data"]["children"][0]["data"]
        except (KeyError, IndexError, TypeError):
            return None

        top_comment: Optional[Dict[str, Any]] = None
        try:
            comments_listing = payload[1]["data"]["children"]
            for item in comments_listing:
                data = item.get("data", {}) if isinstance(item, dict) else {}
                body = data.get("body")
                if body:
                    top_comment = {
                        "author": data.get("author"),
                        "body": body,
                        "ups": data.get("ups", 0),
                        "created_utc": data.get("created_utc"),
                    }
                    break
        except (KeyError, IndexError, TypeError):  # pragma: no cover - optional data
            top_comment = None

        permalink = post_data.get("permalink")
        thread = RedditThread(
            title=post_data.get("title", ""),
            subreddit=post_data.get("subreddit", ""),
            url=self._normalise_url(url),
            permalink=self._normalise_url(
                f"https://www.reddit.com{permalink}" if permalink else self._normalise_url(url)
            ),
            author=post_data.get("author"),
            upvotes=int(post_data.get("score") or 0),
            comments=int(post_data.get("num_comments") or 0),
            created_utc=post_data.get("created_utc"),
            selftext=post_data.get("selftext", ""),
            top_comment=top_comment,
        )
        return thread
