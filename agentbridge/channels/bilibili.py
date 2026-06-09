"""
Bilibili Channel - Fetch content from Bilibili (videos, articles, search)
B站渠道 - 获取B站视频、专栏和搜索内容
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class BilibiliChannel(BaseChannel):
    """Fetch content from Bilibili via public API."""

    API_BASE = "https://api.bilibili.com"

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(
            timeout=20,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )
        self._search_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.bilibili.com/",
            "Accept": "application/json, text/plain, */*",
        }

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="bilibili",
            name="Bilibili (B站)",
            description="Search and fetch video/article content from Bilibili",
            category="chinese",
            platform="api",
            requires_auth=False,
            tags=["video", "chinese", "anime", "tech", "education", "bilibili"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get(f"{self.API_BASE}/x/web-interface/popular?ps=1&pn=1")
        if result.get("success"):
            return {"available": True, "message": "Bilibili API accessible"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch Bilibili content.
        query: search term or video BV/AV ID
        kwargs:
            - type: 'search', 'video', 'popular', 'hot' (default: 'search')
            - limit: number of results (default: 10)
        """
        fetch_type = kwargs.get("type", "search")
        limit = kwargs.get("limit", 10)

        if fetch_type == "popular" or fetch_type == "hot":
            return self._fetch_popular(limit)
        elif fetch_type == "video":
            return self._fetch_video_info(query)
        else:
            return self._search(query, limit)

    def _search(self, query: str, limit: int) -> FetchResult:
        """Search Bilibili videos via web page parsing."""
        # B站搜索API需要Cookie，使用web搜索页面替代
        search_url = f"https://search.bilibili.com/all?keyword={query}"
        result = self.http.get(
            search_url,
            headers=self._search_headers,
        )
        if not result.get("success"):
            return self._make_error_result("bilibili", result.get("error", "Search failed"))

        body = result.get("body", "")
        import re
        # Extract video info from page
        video_ids = re.findall(r'"bvid":"([a-zA-Z0-9]+)"', body)
        titles = re.findall(r'"title":"(.*?)"', body)

        items = []
        for i, vid in enumerate(video_ids[:limit]):
            title = titles[i] if i < len(titles) else f"Video {vid}"
            # Unescape unicode
            title = title.encode().decode("unicode_escape")
            items.append({
                "title": title,
                "url": f"https://www.bilibili.com/video/{vid}",
                "description": "",
                "author": "",
                "play": 0,
                "favorites": 0,
            })

        if not items:
            return self._make_success_result(
                channel_id="bilibili",
                content=(
                    f"## Bilibili Search: {query}\n\n"
                    f"B站搜索API需要Cookie认证。请通过以下方式获取内容：\n\n"
                    f"1. **网页搜索**: {search_url}\n"
                    f"2. **热门视频**: 使用 `agentbridge fetch bilibili hot`\n"
                    f"3. **Cookie配置**: 设置 bilibili.cookie 后可使用完整搜索功能\n"
                ),
                title=f"Bilibili Search: {query}",
                url=search_url,
            )

        content = self._build_content(items, query)

        return self._make_success_result(
            channel_id="bilibili",
            content=content,
            title=f"Bilibili Search: {query}",
            url=search_url,
            items=items,
            metadata={"query": query, "count": len(items)},
        )

    def _fetch_popular(self, limit: int) -> FetchResult:
        """Fetch popular/trending videos."""
        url = f"{self.API_BASE}/x/web-interface/popular"
        params = {"ps": min(limit, 50), "pn": 1}

        result = self.http.get(url, params=params)
        if not result.get("success"):
            return self._make_error_result("bilibili", result.get("error", "API failed"))

        data = result.get("json", {})
        videos = data.get("data", {}).get("list", [])

        items = []
        for v in videos:
            owner = v.get("owner", {})
            stat = v.get("stat", {})
            items.append({
                "title": v.get("title", "Untitled"),
                "url": f"https://www.bilibili.com/video/{v.get('bvid', '')}",
                "description": v.get("desc", "")[:200],
                "author": owner.get("name", ""),
                "play": stat.get("view", 0),
                "danmaku": stat.get("danmaku", 0),
                "favorites": stat.get("favorite", 0),
                "duration": v.get("duration", 0),
            })

        content = self._build_content(items, "Popular/Trending")

        return self._make_success_result(
            channel_id="bilibili",
            content=content,
            title="Bilibili Popular Videos",
            url="https://www.bilibili.com/v/popular/all",
            items=items,
            metadata={"type": "popular", "count": len(items)},
        )

    def _fetch_video_info(self, video_id: str) -> FetchResult:
        """Fetch single video info."""
        url = f"{self.API_BASE}/x/web-interface/view"
        params = {"bvid": video_id}

        result = self.http.get(url, params=params)
        if not result.get("success"):
            return self._make_error_result("bilibili", result.get("error", "Video not found"))

        data = result.get("json", {}).get("data", {})
        owner = data.get("owner", {})
        stat = data.get("stat", {})

        return self._make_success_result(
            channel_id="bilibili",
            content=f"## {data.get('title', 'Unknown')}\n"
                    f"**UP主:** {owner.get('name', '')}\n"
                    f"**播放:** {stat.get('view', 0)} | "
                    f"**弹幕:** {stat.get('danmaku', 0)} | "
                    f"**收藏:** {stat.get('favorite', 0)}\n\n"
                    f"{data.get('desc', '')[:500]}",
            title=data.get("title", "Unknown"),
            url=f"https://www.bilibili.com/video/{video_id}",
        )

    def _build_content(self, items: List[Dict], query: str) -> str:
        lines = [f"## Bilibili: {query}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            lines.append(f"   {item['url']}")
            lines.append(
                f"   ▶ {item.get('play', 0)} | 💬 {item.get('danmaku', 0)} | "
                f"❤ {item.get('favorites', 0)} | 👤 {item.get('author', '')}"
            )
            if item.get("description"):
                lines.append(f"   > {item['description'][:150]}")
            lines.append("")
        return "\n".join(lines)
