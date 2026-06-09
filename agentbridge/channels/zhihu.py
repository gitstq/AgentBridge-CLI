"""
Zhihu Channel - Fetch content from Zhihu (questions, answers, topics)
知乎渠道 - 获取知乎问题和回答内容
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class ZhihuChannel(BaseChannel):
    """Fetch content from Zhihu via public API."""

    API_BASE = "https://www.zhihu.com/api/v4"

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(
            timeout=20,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        )

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="zhihu",
            name="知乎 (Zhihu)",
            description="Search questions and fetch answers from Zhihu",
            category="chinese",
            platform="api",
            requires_auth=False,
            tags=["chinese", "qa", "knowledge", "discussion"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get(
            f"{self.API_BASE}/search_v3?t=general&q=test&correction=1&limit=1",
            headers=self._headers(),
        )
        if result.get("success"):
            return {"available": True, "message": "Zhihu API accessible"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def _headers(self) -> Dict[str, str]:
        return {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
        }

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch Zhihu content.
        query: search term or question URL
        kwargs:
            - type: 'search', 'hot', 'question' (default: 'search')
            - limit: number of results (default: 10)
        """
        fetch_type = kwargs.get("type", "search")
        limit = kwargs.get("limit", 10)

        if fetch_type == "hot":
            return self._fetch_hot(limit)
        else:
            return self._search(query, limit)

    def _search(self, query: str, limit: int) -> FetchResult:
        """Search Zhihu questions."""
        url = f"{self.API_BASE}/search_v3"
        params = {
            "t": "general",
            "q": query,
            "correction": 1,
            "limit": min(limit, 20),
            "offset": 0,
        }

        result = self.http.get(url, params=params, headers=self._headers())
        if not result.get("success"):
            return self._make_error_result("zhihu", result.get("error", "Search failed"))

        data = result.get("json", {})
        items_data = data.get("data", [])

        items = []
        for item in items_data[:limit]:
            obj = item.get("object", {}) or item
            item_type = item.get("type", "")
            highlight = item.get("highlight", "")

            if item_type == "search_result":
                items.append({
                    "title": obj.get("title", highlight or "Untitled"),
                    "url": obj.get("url", ""),
                    "description": obj.get("excerpt", highlight or "")[:200],
                    "type": item_type,
                    "votes": obj.get("voteup_count", 0),
                })

        content = self._build_content(items, query)

        return self._make_success_result(
            channel_id="zhihu",
            content=content,
            title=f"知乎 Search: {query}",
            url=f"https://www.zhihu.com/search?type=content&q={query}",
            items=items,
            metadata={"query": query, "count": len(items)},
        )

    def _fetch_hot(self, limit: int) -> FetchResult:
        """Fetch Zhihu hot list."""
        url = f"{self.API_BASE}/topstory/hot-lists/total"
        params = {"limit": min(limit, 50)}

        result = self.http.get(url, params=params, headers=self._headers())
        if not result.get("success"):
            return self._make_error_result("zhihu", result.get("error", "API failed"))

        data = result.get("json", {})
        hot_items = data.get("data", [])

        items = []
        for item in hot_items[:limit]:
            target = item.get("target", {})
            items.append({
                "title": target.get("title", "Untitled"),
                "url": target.get("url", ""),
                "description": target.get("excerpt", "")[:200],
                "heat": item.get("detail_text", ""),
            })

        content = self._build_content(items, "Hot List (热榜)")

        return self._make_success_result(
            channel_id="zhihu",
            content=content,
            title="知乎热榜 (Zhihu Hot List)",
            url="https://www.zhihu.com/hot",
            items=items,
            metadata={"type": "hot", "count": len(items)},
        )

    def _build_content(self, items: List[Dict], query: str) -> str:
        lines = [f"## 知乎: {query}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            if item.get("url"):
                lines.append(f"   {item['url']}")
            if item.get("description"):
                lines.append(f"   > {item['description'][:150]}")
            if item.get("heat"):
                lines.append(f"   🔥 {item['heat']}")
            lines.append("")
        return "\n".join(lines)
