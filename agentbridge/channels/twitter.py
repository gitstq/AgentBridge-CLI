"""
Twitter/X Channel - Fetch tweets and trends (via Nitter/alternative)
Twitter/X渠道 - 获取推文和趋势
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class TwitterChannel(BaseChannel):
    """
    Fetch Twitter/X content.

    Note: Twitter API requires authentication. This channel uses
    alternative public endpoints when available.
    """

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(timeout=20)
        self.bearer_token = None
        if config:
            ch_config = config.get_channel_config("twitter")
            if ch_config:
                self.bearer_token = ch_config.get("bearer_token")

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="twitter",
            name="Twitter/X",
            description="Fetch tweets, user timelines, and trends from Twitter/X",
            category="social",
            platform="api",
            requires_auth=True,
            tags=["social", "microblog", "trends", "news"],
        )

    def health_check(self) -> Dict[str, Any]:
        if not self.bearer_token:
            return {
                "available": False,
                "message": "Twitter/X requires Bearer Token authentication",
                "error": "Set twitter.bearer_token in config",
            }
        result = self.http.get(
            "https://api.twitter.com/2/users/me",
            headers={"Authorization": f"Bearer {self.bearer_token}"},
        )
        if result.get("success"):
            return {"available": True, "message": "Twitter API connected"}
        return {"available": False, "error": result.get("error", "Auth failed")}

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """Fetch tweets. query: username, hashtag, or search term."""
        if not self.bearer_token:
            return self._make_error_result(
                "twitter",
                "Twitter/X requires Bearer Token. "
                "Set it with: agentbridge config set twitter.bearer_token YOUR_TOKEN",
            )

        fetch_type = kwargs.get("type", "search")
        limit = kwargs.get("limit", 10)
        headers = {"Authorization": f"Bearer {self.bearer_token}"}

        if fetch_type == "user":
            url = f"https://api.twitter.com/2/users/by/username/{query}"
            result = self.http.get(url, headers=headers)
            if not result.get("success"):
                return self._make_error_result("twitter", result.get("error", "User lookup failed"))
            user_data = result.get("json", {}).get("data", {})
            user_id = user_data.get("id")
            tweets_url = f"https://api.twitter.com/2/users/{user_id}/tweets"
            params = {"max_results": min(limit, 100), "tweet.fields": "created_at,public_metrics"}
            result = self.http.get(tweets_url, params=params, headers=headers)
        else:
            url = "https://api.twitter.com/2/tweets/search/recent"
            params = {
                "query": query,
                "max_results": min(limit, 100),
                "tweet.fields": "created_at,public_metrics,author_id",
            }
            result = self.http.get(url, params=params, headers=headers)

        if not result.get("success"):
            return self._make_error_result("twitter", result.get("error", "Search failed"))

        data = result.get("json", {})
        tweets = data.get("data", [])

        items = []
        for tweet in tweets:
            metrics = tweet.get("public_metrics", {})
            items.append({
                "title": tweet.get("text", "")[:100],
                "url": f"https://twitter.com/i/web/status/{tweet.get('id', '')}",
                "description": tweet.get("text", ""),
                "likes": metrics.get("like_count", 0),
                "retweets": metrics.get("retweet_count", 0),
                "replies": metrics.get("reply_count", 0),
                "created": tweet.get("created_at", ""),
            })

        content = self._build_content(items, query, fetch_type)

        return self._make_success_result(
            channel_id="twitter",
            content=content,
            title=f"Twitter/X - {query}",
            items=items,
            metadata={"query": query, "type": fetch_type},
        )

    def _build_content(self, items: List[Dict], query: str, fetch_type: str) -> str:
        lines = [f"## Twitter/X Results: {query}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. {item['title']}")
            lines.append(f"   {item['url']}")
            lines.append(
                f"   ❤ {item['likes']} | 🔁 {item['retweets']} | 💬 {item['replies']}"
            )
            lines.append("")
        return "\n".join(lines)
