"""
Hacker News Channel - Fetch stories from Hacker News API
Hacker News渠道 - 通过API获取HN热门内容
"""

from typing import Any, Dict, List, Optional
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class HackerNewsChannel(BaseChannel):
    """Fetch stories from Hacker News via public API."""

    API_BASE = "https://hacker-news.firebaseio.com/v0"

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(timeout=20)

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="hackernews",
            name="Hacker News",
            description="Fetch top, new, best, and ask stories from Hacker News",
            category="news",
            platform="api",
            requires_auth=False,
            tags=["tech", "news", "startups", "programming"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get(f"{self.API_BASE}/topstories.json")
        if result.get("success"):
            return {"available": True, "message": "HN API accessible"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """Fetch HN stories. query can be: top, new, best, ask, show, job"""
        story_type = kwargs.get("type", query.lower().strip())
        limit = kwargs.get("limit", 15)

        # Map query to endpoint
        type_map = {
            "top": "topstories",
            "new": "newstories",
            "best": "beststories",
            "ask": "askstories",
            "show": "showstories",
            "job": "jobstories",
        }

        endpoint = type_map.get(story_type, "topstories")

        # Get story IDs
        result = self.http.get(f"{self.API_BASE}/{endpoint}.json")
        if not result.get("success"):
            return self._make_error_result("hackernews", result.get("error", "API failed"))

        story_ids = result.get("json", [])[:limit]

        # Fetch individual stories
        items = []
        for sid in story_ids:
            story_result = self.http.get(f"{self.API_BASE}/item/{sid}.json")
            if story_result.get("success") and story_result.get("json"):
                item = story_result["json"]
                items.append({
                    "title": item.get("title", "Untitled"),
                    "url": item.get("url", f"https://news.ycombinator.com/item?id={sid}"),
                    "description": f"Score: {item.get('score', 0)} | "
                                    f"Comments: {item.get('descendants', 0)} | "
                                    f"By: {item.get('by', 'anonymous')}",
                    "score": item.get("score", 0),
                    "comments": item.get("descendants", 0),
                    "author": item.get("by", "anonymous"),
                    "time": item.get("time", 0),
                })

        content = self._build_content(items, story_type)

        return self._make_success_result(
            channel_id="hackernews",
            content=content,
            title=f"Hacker News - {story_type.title()} Stories",
            url="https://news.ycombinator.com/",
            items=items,
            metadata={"story_type": story_type, "count": len(items)},
        )

    def _build_content(self, items: List[Dict], story_type: str) -> str:
        lines = [
            f"## Hacker News - {story_type.title()} Stories",
            f"**Source:** https://news.ycombinator.com/",
            "",
        ]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            lines.append(f"   {item['url']}")
            lines.append(f"   ⬆ {item['score']} | 💬 {item['comments']} | 👤 {item['author']}")
            lines.append("")

        return "\n".join(lines)
