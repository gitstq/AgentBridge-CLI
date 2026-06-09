"""
Xiaohongshu Channel - Fetch content from Xiaohongshu (RED)
小红书渠道 - 获取小红书笔记内容
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class XiaohongshuChannel(BaseChannel):
    """
    Fetch content from Xiaohongshu (RED/小红书).

    Note: Xiaohongshu has strict anti-scraping measures.
    This channel provides basic search functionality via public endpoints.
    """

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(
            timeout=20,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        )

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="xiaohongshu",
            name="小红书 (Xiaohongshu/RED)",
            description="Search and fetch notes from Xiaohongshu (RED)",
            category="chinese",
            platform="api",
            requires_auth=False,
            tags=["chinese", "lifestyle", "reviews", "social", "shopping"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get(
            "https://www.xiaohongshu.com",
            headers=self._headers(),
        )
        if result.get("success"):
            return {
                "available": True,
                "message": "Xiaohongshu accessible (limited API)",
            }
        return {"available": False, "error": result.get("error", "Unknown error")}

    def _headers(self) -> Dict[str, str]:
        return {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/json",
            "Referer": "https://www.xiaohongshu.com/",
        }

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch Xiaohongshu content.
        query: search term
        kwargs:
            - type: 'search', 'explore' (default: 'search')
            - limit: number of results (default: 10)
        """
        fetch_type = kwargs.get("type", "search")
        limit = kwargs.get("limit", 10)

        if fetch_type == "explore":
            return self._fetch_explore(limit)
        return self._search(query, limit)

    def _search(self, query: str, limit: int) -> FetchResult:
        """Search Xiaohongshu notes."""
        url = "https://edith.xiaohongshu.com/api/sns/web/v1/search/notes"
        params = {
            "keyword": query,
            "page": 1,
            "page_size": min(limit, 20),
            "note_type": 0,
        }

        result = self.http.get(url, params=params, headers=self._headers())
        if not result.get("success"):
            # Return helpful message with manual search URL
            return self._make_success_result(
                channel_id="xiaohongshu",
                content=(
                    f"## 小红书搜索: {query}\n\n"
                    f"小红书 API 限制较严格，建议通过以下方式获取内容：\n\n"
                    f"1. **网页搜索**: https://www.xiaohongshu.com/search_result?keyword={query}\n"
                    f"2. **API Token**: 如需API访问，请在 config 中设置 xiaohongshu.cookie\n"
                ),
                title=f"小红书搜索: {query}",
                url=f"https://www.xiaohongshu.com/search_result?keyword={query}",
            )

        data = result.get("json", {})
        notes = data.get("data", {}).get("items", [])

        items = []
        for note in notes[:limit]:
            note_data = note.get("note_card", {})
            user = note_data.get("user", {})
            items.append({
                "title": note_data.get("display_title", "Untitled"),
                "url": f"https://www.xiaohongshu.com/explore/{note_data.get('note_id', '')}",
                "description": note_data.get("desc", "")[:200],
                "author": user.get("nickname", ""),
                "likes": note_data.get("interact_info", {}).get("liked_count", "0"),
                "type": note_data.get("type", 0),
            })

        content = self._build_content(items, query)

        return self._make_success_result(
            channel_id="xiaohongshu",
            content=content,
            title=f"小红书搜索: {query}",
            url=f"https://www.xiaohongshu.com/search_result?keyword={query}",
            items=items,
            metadata={"query": query, "count": len(items)},
        )

    def _fetch_explore(self, limit: int) -> FetchResult:
        """Fetch explore/trending content."""
        return self._make_success_result(
            channel_id="xiaohongshu",
            content=(
                f"## 小红书发现\n\n"
                f"访问小红书发现页面获取热门内容：\n"
                f"https://www.xiaohongshu.com/explore\n\n"
                f"提示：设置 cookie 可获取更多 API 访问权限。"
            ),
            title="小红书发现 (Explore)",
            url="https://www.xiaohongshu.com/explore",
        )

    def _build_content(self, items: List[Dict], query: str) -> str:
        lines = [f"## 小红书: {query}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            lines.append(f"   {item['url']}")
            lines.append(f"   ❤ {item.get('likes', 0)} | 👤 {item.get('author', '')}")
            if item.get("description"):
                lines.append(f"   > {item['description'][:150]}")
            lines.append("")
        return "\n".join(lines)
