"""
Base Channel - Abstract base class for all channels
渠道基类 - 所有渠道的抽象基类
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from agentbridge.core.engine import ChannelInfo, FetchResult


class BaseChannel(ABC):
    """
    Abstract base class for all AgentBridge channels.

    Every channel must implement:
    - get_info(): Return channel metadata
    - fetch(query, **kwargs): Fetch content from the platform
    - health_check(): Check if the channel is available

    Optional overrides:
    - validate_config(): Validate channel-specific config
    - format_output(): Format fetch results for output
    """

    def __init__(self, config=None):
        self.config = config

    @abstractmethod
    def get_info(self) -> ChannelInfo:
        """Return channel metadata."""
        pass

    @abstractmethod
    def fetch(self, query: str, **kwargs) -> FetchResult:
        """
        Fetch content from the platform.

        Args:
            query: Search query or URL
            **kwargs: Additional options (limit, sort, date_range, etc.)

        Returns:
            FetchResult with content and metadata
        """
        pass

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """
        Check if the channel is available and properly configured.

        Returns:
            Dict with 'available' (bool) and optional 'message', 'error' keys
        """
        pass

    def validate_config(self) -> Dict[str, Any]:
        """Validate channel-specific configuration."""
        return {"valid": True, "message": "No configuration required"}

    def format_output(self, result: FetchResult) -> str:
        """Format fetch result for display."""
        if not result.success:
            return f"Error: {result.error}"

        parts = []
        if result.title:
            parts.append(f"# {result.title}\n")
        if result.url:
            parts.append(f"Source: {result.url}\n")
        parts.append(result.content)

        if result.items:
            parts.append("\n---\n### Items\n")
            for i, item in enumerate(result.items, 1):
                parts.append(f"{i}. {item.get('title', 'Untitled')}")
                if item.get("url"):
                    parts.append(f"   {item['url']}")
                if item.get("description"):
                    desc = item["description"][:200]
                    parts.append(f"   {desc}...")

        return "\n".join(parts)

    def _make_error_result(self, channel_id: str, error: str) -> FetchResult:
        """Helper to create an error FetchResult."""
        return FetchResult(
            channel_id=channel_id,
            success=False,
            content="",
            error=error,
        )

    def _make_success_result(
        self,
        channel_id: str,
        content: str,
        title: Optional[str] = None,
        url: Optional[str] = None,
        items: Optional[List[Dict]] = None,
        metadata: Optional[Dict] = None,
        content_type: str = "text",
    ) -> FetchResult:
        """Helper to create a success FetchResult."""
        return FetchResult(
            channel_id=channel_id,
            success=True,
            content=content,
            title=title,
            url=url,
            items=items or [],
            metadata=metadata or {},
            content_type=content_type,
        )
