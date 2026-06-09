"""
Reddit Channel - Fetch content from Reddit (subreddit posts, search)
Reddit渠道 - 获取Subreddit帖子和搜索内容
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class RedditChannel(BaseChannel):
    """Fetch content from Reddit via public JSON API."""

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(
            timeout=20,
            user_agent="AgentBridge-CLI/1.0 (by /u/agentbridge)",
        )

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="reddit",
            name="Reddit",
            description="Fetch posts from subreddits and search Reddit content",
            category="social",
            platform="api",
            requires_auth=False,
            tags=["social", "forum", "discussion", "community"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get(
            "https://www.reddit.com/r/programming/hot.json?limit=1",
            headers={"User-Agent": "AgentBridge-CLI/1.0"},
        )
        if result.get("success"):
            return {"available": True, "message": "Reddit API accessible"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch Reddit content.
        query: subreddit name (e.g. 'programming') or search query
        kwargs:
            - type: 'hot', 'new', 'top', 'search' (default: 'hot')
            - limit: number of posts (default: 15)
            - time: 'hour', 'day', 'week', 'month', 'year', 'all' (for top/search)
        """
        fetch_type = kwargs.get("type", "hot")
        limit = kwargs.get("limit", 15)
        time_filter = kwargs.get("time", "week")

        # Determine if query is a subreddit name or search term
        is_subreddit = all(c.isalnum() or c in "_-" for c in query) and len(query) < 30

        if is_subreddit and fetch_type != "search":
            url = f"https://www.reddit.com/r/{query}/{fetch_type}.json"
            params = {"limit": min(limit, 100)}
            if fetch_type == "top":
                params["t"] = time_filter
            subreddit_name = query
        else:
            url = "https://www.reddit.com/search.json"
            params = {
                "q": query,
                "sort": "relevance",
                "limit": min(limit, 100),
                "t": time_filter,
            }
            subreddit_name = "search"

        result = self.http.get(
            url,
            params=params,
            headers={"User-Agent": "AgentBridge-CLI/1.0"},
        )

        if not result.get("success"):
            return self._make_error_result("reddit", result.get("error", "API failed"))

        data = result.get("json", {})
        posts = data.get("data", {}).get("children", [])

        items = []
        for post in posts:
            d = post.get("data", {})
            items.append({
                "title": d.get("title", "Untitled"),
                "url": d.get("url", ""),
                "description": d.get("selftext", "")[:200] or d.get("link_flair_text", ""),
                "score": d.get("score", 0),
                "comments": d.get("num_comments", 0),
                "author": d.get("author", "[deleted]"),
                "subreddit": d.get("subreddit", ""),
                "created": d.get("created_utc", 0),
            })

        content = self._build_content(items, subreddit_name, fetch_type)

        return self._make_success_result(
            channel_id="reddit",
            content=content,
            title=f"Reddit r/{subreddit_name} - {fetch_type.title()}",
            url=f"https://www.reddit.com/r/{subreddit_name}/" if is_subreddit else f"https://www.reddit.com/search/?q={query}",
            items=items,
            metadata={"subreddit": subreddit_name, "type": fetch_type},
        )

    def _build_content(self, items: List[Dict], subreddit: str, fetch_type: str) -> str:
        lines = [
            f"## Reddit r/{subreddit} - {fetch_type.title()}",
            "",
        ]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            lines.append(f"   {item['url']}")
            lines.append(
                f"   ⬆ {item['score']} | 💬 {item['comments']} | "
                f"r/{item.get('subreddit', '')} | u/{item['author']}"
            )
            if item.get("description"):
                desc = item["description"][:150]
                lines.append(f"   > {desc}")
            lines.append("")

        return "\n".join(lines)
