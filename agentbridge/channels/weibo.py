"""
Weibo Channel - Fetch content from Weibo (posts, hot search)
微博渠道 - 获取微博帖子和热搜
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class WeiboChannel(BaseChannel):
    """Fetch content from Weibo via public API."""

    API_BASE = "https://weibo.com/ajax"

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(
            timeout=20,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        )

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="weibo",
            name="微博 (Weibo)",
            description="Fetch hot search trends and user posts from Weibo",
            category="chinese",
            platform="api",
            requires_auth=False,
            tags=["chinese", "social", "microblog", "trends", "hot"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get(
            f"{self.API_BASE}/side/hotSearch",
            headers=self._headers(),
        )
        if result.get("success"):
            return {"available": True, "message": "Weibo API accessible"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def _headers(self) -> Dict[str, str]:
        return {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
            "Referer": "https://weibo.com/",
        }

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch Weibo content.
        query: search term or 'hot' for hot search list
        kwargs:
            - type: 'search', 'hot', 'user' (default: 'hot')
            - limit: number of results (default: 15)
        """
        fetch_type = kwargs.get("type", "hot")
        limit = kwargs.get("limit", 15)

        if fetch_type == "hot" or query.lower() == "hot":
            return self._fetch_hot(limit)
        else:
            return self._search(query, limit)

    def _fetch_hot(self, limit: int) -> FetchResult:
        """Fetch Weibo hot search list."""
        url = f"{self.API_BASE}/side/hotSearch"

        result = self.http.get(url, headers=self._headers())
        if not result.get("success"):
            return self._make_error_result("weibo", result.get("error", "API failed"))

        data = result.get("json", {})
        hot_items = data.get("data", {}).get("realtime", [])

        items = []
        for item in hot_items[:limit]:
            items.append({
                "title": item.get("note", item.get("word", "Untitled")),
                "url": f"https://s.weibo.com/weibo?q={item.get('word', '')}",
                "description": item.get("label_name", ""),
                "hot_level": item.get("num", 0),
                "category": item.get("category", ""),
            })

        content = self._build_content(items, "热搜榜 (Hot Search)")

        return self._make_success_result(
            channel_id="weibo",
            content=content,
            title="微博热搜榜 (Weibo Hot Search)",
            url="https://s.weibo.com/top/summary",
            items=items,
            metadata={"type": "hot", "count": len(items)},
        )

    def _search(self, query: str, limit: int) -> FetchResult:
        """Search Weibo posts."""
        url = f"{self.API_BASE}/status/search"
        params = {
            "keyword": query,
            "page": 1,
            "page_size": min(limit, 20),
        }

        result = self.http.get(url, params=params, headers=self._headers())
        if not result.get("success"):
            return self._make_error_result("weibo", result.get("error", "Search failed"))

        data = result.get("json", {})
        posts = data.get("data", {}).get("list", [])

        items = []
        for post in posts[:limit]:
            items.append({
                "title": post.get("text_raw", post.get("text", ""))[:100],
                "url": f"https://weibo.com/{post.get('user', {}).get('id', '')}/{post.get('bid', '')}",
                "description": post.get("text_raw", "")[:200],
                "author": post.get("user", {}).get("screen_name", ""),
                "reposts": post.get("reposts_count", 0),
                "comments": post.get("comments_count", 0),
                "likes": post.get("attitudes_count", 0),
            })

        content = self._build_content(items, query)

        return self._make_success_result(
            channel_id="weibo",
            content=content,
            title=f"微博搜索: {query}",
            url=f"https://s.weibo.com/weibo?q={query}",
            items=items,
            metadata={"query": query, "count": len(items)},
        )

    def _build_content(self, items: List[Dict], query: str) -> str:
        lines = [f"## 微博: {query}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            if item.get("url"):
                lines.append(f"   {item['url']}")
            if item.get("description"):
                import re
                clean = re.sub(r"<[^>]+>", "", item["description"])
                lines.append(f"   > {clean[:150]}")
            if item.get("hot_level"):
                lines.append(f"   🔥 Hot: {item['hot_level']}")
            lines.append("")
        return "\n".join(lines)
