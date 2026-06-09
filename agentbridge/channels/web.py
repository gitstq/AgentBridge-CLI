"""
Web Channel - Fetch and extract content from any web page
通用网页渠道 - 获取和提取任意网页内容
"""

from typing import Any, Dict, List, Optional
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class WebChannel(BaseChannel):
    """Fetch and extract readable content from any web page."""

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(timeout=30)

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="web",
            name="Web Page",
            description="Fetch and extract readable content from any web URL",
            category="utility",
            platform="web",
            requires_auth=False,
            tags=["web", "article", "scraping", "content"],
        )

    def health_check(self) -> Dict[str, Any]:
        result = self.http.get("https://example.com")
        if result.get("success"):
            return {"available": True, "message": "Web fetching available"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch web page content.
        query: URL to fetch
        kwargs:
            - extract: 'text', 'html', 'raw' (default: 'text')
            - max_length: max content length (default: 5000)
        """
        extract_mode = kwargs.get("extract", "text")
        max_length = kwargs.get("max_length", 5000)

        if not query.startswith(("http://", "https://")):
            query = f"https://{query}"

        result = self.http.get(query)
        if not result.get("success"):
            return self._make_error_result("web", result.get("error", "Failed to fetch page"))

        body = result.get("body", "")

        if extract_mode == "raw":
            content = body[:max_length]
        elif extract_mode == "html":
            content = body[:max_length]
        else:
            content = self._extract_text(body, max_length)

        title = self._extract_title(body)

        return self._make_success_result(
            channel_id="web",
            content=content,
            title=title or query,
            url=query,
            metadata={
                "content_length": len(body),
                "extract_mode": extract_mode,
                "status_code": result.get("status_code", 0),
            },
        )

    def _extract_title(self, html: str) -> str:
        """Extract page title from HTML."""
        import re
        match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""

    def _extract_text(self, html: str, max_length: int) -> str:
        """Extract readable text content from HTML."""
        import re

        # Remove script and style blocks
        text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r"<head[^>]*>.*?</head>", "", text, flags=re.IGNORECASE | re.DOTALL)

        # Replace common block elements with newlines
        text = re.sub(r"<(?:br|p|div|h[1-6]|li|tr)[^>]*>", "\n", text, flags=re.IGNORECASE)
        text = re.sub(r"</(?:p|div|h[1-6]|li|tr)>", "\n", text, flags=re.IGNORECASE)

        # Remove all remaining HTML tags
        text = re.sub(r"<[^>]+>", "", text)

        # Clean up whitespace
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n\s*\n", "\n\n", text)
        text = text.strip()

        if len(text) > max_length:
            text = text[:max_length] + "\n\n... (content truncated)"

        return text
