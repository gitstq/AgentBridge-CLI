"""
RSS Channel - Fetch and parse RSS/Atom feeds
RSS渠道 - 获取和解析RSS/Atom订阅源
"""

from typing import Any, Dict, List, Optional
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class RSSChannel(BaseChannel):
    """Fetch and parse RSS/Atom feeds using only standard library."""

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(timeout=20)

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="rss",
            name="RSS/Atom",
            description="Fetch and parse RSS/Atom feeds from any URL",
            category="utility",
            platform="web",
            requires_auth=False,
            tags=["rss", "atom", "feed", "news", "blog"],
        )

    def health_check(self) -> Dict[str, Any]:
        # Test with a well-known feed
        result = self.http.get("https://hnrss.org/frontpage")
        if result.get("success"):
            return {"available": True, "message": "RSS parsing available"}
        return {"available": False, "error": result.get("error", "Unknown error")}

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch RSS feed content.
        query: RSS feed URL
        kwargs:
            - limit: number of entries (default: 15)
        """
        limit = kwargs.get("limit", 15)

        result = self.http.get(query)
        if not result.get("success"):
            return self._make_error_result("rss", result.get("error", "Failed to fetch feed"))

        body = result.get("body", "")
        items = self._parse_rss(body)

        if not items:
            # Try Atom format
            items = self._parse_atom(body)

        items = items[:limit]

        content = self._build_content(items, query)

        return self._make_success_result(
            channel_id="rss",
            content=content,
            title=f"RSS Feed: {query}",
            url=query,
            items=items,
            metadata={"feed_url": query, "count": len(items)},
        )

    def _parse_rss(self, xml_text: str) -> List[Dict[str, Any]]:
        """Parse RSS 2.0 format."""
        import xml.etree.ElementTree as ET

        items = []
        try:
            root = ET.fromstring(xml_text)
            # Handle namespace
            ns = ""
            if root.tag.startswith("{"):
                ns = root.tag.split("}")[0] + "}"

            for item in root.findall(f"{ns}channel/{ns}item"):
                entry = {}
                title_el = item.find(f"{ns}title")
                link_el = item.find(f"{ns}link")
                desc_el = item.find(f"{ns}description")
                pub_el = item.find(f"{ns}pubDate")

                entry["title"] = title_el.text if title_el is not None and title_el.text else "Untitled"
                entry["url"] = link_el.text if link_el is not None and link_el.text else ""
                entry["description"] = self._strip_html(desc_el.text) if desc_el is not None and desc_el.text else ""
                entry["published"] = pub_el.text if pub_el is not None and pub_el.text else ""
                items.append(entry)
        except ET.ParseError:
            pass
        return items

    def _parse_atom(self, xml_text: str) -> List[Dict[str, Any]]:
        """Parse Atom format."""
        import xml.etree.ElementTree as ET

        items = []
        try:
            root = ET.fromstring(xml_text)
            ns = ""
            if root.tag.startswith("{"):
                ns = root.tag.split("}")[0] + "}"

            for entry in root.findall(f"{ns}entry"):
                item = {}
                title_el = entry.find(f"{ns}title")
                link_el = entry.find(f"{ns}link")
                summary_el = entry.find(f"{ns}summary")
                updated_el = entry.find(f"{ns}updated")

                item["title"] = title_el.text if title_el is not None and title_el.text else "Untitled"
                item["url"] = link_el.get("href", "") if link_el is not None else ""
                item["description"] = self._strip_html(summary_el.text) if summary_el is not None and summary_el.text else ""
                item["published"] = updated_el.text if updated_el is not None and updated_el.text else ""
                items.append(item)
        except ET.ParseError:
            pass
        return items

    @staticmethod
    def _strip_html(text: str) -> str:
        """Remove HTML tags from text."""
        import re
        return re.sub(r"<[^>]+>", "", text).strip()

    def _build_content(self, items: List[Dict], feed_url: str) -> str:
        lines = [f"## RSS Feed: {feed_url}", ""]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. **{item['title']}**")
            if item.get("url"):
                lines.append(f"   {item['url']}")
            if item.get("description"):
                lines.append(f"   > {item['description'][:150]}")
            if item.get("published"):
                lines.append(f"   📅 {item['published']}")
            lines.append("")
        return "\n".join(lines)
