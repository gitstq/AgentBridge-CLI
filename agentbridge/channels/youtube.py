"""
YouTube Channel - Fetch video info and transcripts
YouTube渠道 - 获取视频信息和字幕
"""

from typing import Any, Dict, List
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class YouTubeChannel(BaseChannel):
    """
    Fetch YouTube video information.

    Supports fetching video metadata via public endpoints.
    For full functionality, yt-dlp CLI tool is recommended.
    """

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(timeout=20)

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="youtube",
            name="YouTube",
            description="Fetch video metadata, transcripts, and channel info from YouTube",
            category="video",
            platform="api",
            requires_auth=False,
            requires_tool="yt-dlp",
            tags=["video", "transcript", "tutorial", "education"],
        )

    def health_check(self) -> Dict[str, Any]:
        import shutil
        yt_dlp = shutil.which("yt-dlp")
        if yt_dlp:
            return {"available": True, "message": f"yt-dlp found at {yt_dlp}"}
        return {
            "available": True,
            "message": "Basic mode available (metadata only). Install yt-dlp for full features.",
        }

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch YouTube content.
        query: video URL, video ID, or search term
        kwargs:
            - type: 'video', 'search', 'channel' (default: 'video')
            - limit: number of results (default: 10)
        """
        fetch_type = kwargs.get("type", "video")
        limit = kwargs.get("limit", 10)

        # Detect if query is a video URL/ID
        video_id = self._extract_video_id(query)

        if video_id and fetch_type == "video":
            return self._fetch_video_info(video_id)
        elif fetch_type == "search":
            return self._search_videos(query, limit)
        else:
            return self._fetch_video_info(query) if video_id else self._search_videos(query, limit)

    def _extract_video_id(self, query: str) -> str:
        """Extract video ID from URL or return as-is if it looks like an ID."""
        import re
        patterns = [
            r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
            r"^([a-zA-Z0-9_-]{11})$",
        ]
        for pattern in patterns:
            match = re.search(pattern, query)
            if match:
                return match.group(1)
        return ""

    def _fetch_video_info(self, video_id: str) -> FetchResult:
        """Fetch video metadata using yt-dlp if available, otherwise use public API."""
        import shutil
        import subprocess
        import json

        yt_dlp = shutil.which("yt-dlp")
        if yt_dlp:
            try:
                result = subprocess.run(
                    [
                        "yt-dlp", "--dump-json", "--no-download",
                        f"https://www.youtube.com/watch?v={video_id}"
                    ],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if result.returncode == 0:
                    data = json.loads(result.stdout)
                    return self._make_success_result(
                        channel_id="youtube",
                        content=self._format_video_data(data),
                        title=data.get("title", "Unknown"),
                        url=data.get("webpage_url", ""),
                        items=[{
                            "title": data.get("title", ""),
                            "url": data.get("webpage_url", ""),
                            "description": data.get("description", "")[:300],
                            "duration": data.get("duration", 0),
                            "views": data.get("view_count", 0),
                            "uploader": data.get("uploader", ""),
                        }],
                        metadata=data,
                    )
            except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
                pass

        # Fallback: use public page
        return self._make_success_result(
            channel_id="youtube",
            content=f"YouTube Video: https://www.youtube.com/watch?v={video_id}\n\n"
                    f"Install yt-dlp for full metadata extraction:\n"
                    f"  pip install yt-dlp  or  brew install yt-dlp",
            title=f"YouTube Video ({video_id})",
            url=f"https://www.youtube.com/watch?v={video_id}",
        )

    def _search_videos(self, query: str, limit: int) -> FetchResult:
        """Search YouTube videos via public API."""
        url = "https://www.youtube.com/results"
        params = {"search_query": query}

        result = self.http.get(url, params=params)
        if not result.get("success"):
            return self._make_error_result("youtube", result.get("error", "Search failed"))

        # Parse video IDs from page (basic extraction)
        import re
        body = result.get("body", "")
        video_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', body)

        items = []
        for vid in video_ids[:limit]:
            items.append({
                "title": f"Video {vid}",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "description": "",
            })

        content = self._build_search_content(items, query)

        return self._make_success_result(
            channel_id="youtube",
            content=content,
            title=f"YouTube Search: {query}",
            url=f"https://www.youtube.com/results?search_query={query}",
            items=items,
            metadata={"query": query, "count": len(items)},
        )

    def _format_video_data(self, data: Dict) -> str:
        """Format yt-dlp video data as readable text."""
        lines = [
            f"## {data.get('title', 'Unknown')}",
            f"**Uploader:** {data.get('uploader', 'Unknown')}",
            f"**Duration:** {self._format_duration(data.get('duration', 0))}",
            f"**Views:** {data.get('view_count', 0):,}",
            f"**Likes:** {data.get('like_count', 0):,}",
            f"**URL:** {data.get('webpage_url', '')}",
            "",
            "### Description",
            data.get("description", "No description")[:500],
        ]
        return "\n".join(lines)

    @staticmethod
    def _format_duration(seconds: int) -> str:
        h, remainder = divmod(seconds, 3600)
        m, s = divmod(remainder, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"

    def _build_search_content(self, items: List[Dict], query: str) -> str:
        lines = [f"## YouTube Search: {query}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. {item['title']}")
            lines.append(f"   {item['url']}")
            lines.append("")
        return "\n".join(lines)
