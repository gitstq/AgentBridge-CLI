"""
Bridge Engine - Core channel registry, discovery, and dispatch engine
核心引擎 - 渠道注册、发现与调度
"""

from typing import Any, Dict, List, Optional, Type
from dataclasses import dataclass, field

from .config import ConfigManager


@dataclass
class ChannelInfo:
    """Metadata about a registered channel."""
    channel_id: str
    name: str
    description: str
    category: str  # "social", "dev", "news", "video", "chinese", "utility"
    platform: str  # "web", "api", "cli_tool"
    requires_auth: bool = False
    requires_tool: Optional[str] = None
    enabled: bool = False
    available: bool = False
    tags: List[str] = field(default_factory=list)


@dataclass
class FetchResult:
    """Result from a channel fetch operation."""
    channel_id: str
    success: bool
    content: str
    title: Optional[str] = None
    url: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    items: List[Dict[str, Any]] = field(default_factory=list)
    content_type: str = "text"  # "text", "json", "html", "markdown"


class BridgeEngine:
    """
    Core engine for AgentBridge - manages channel lifecycle.

    The engine handles:
    - Channel registration and discovery
    - Channel health checks
    - Content fetching dispatch
    - Result aggregation and formatting
    """

    def __init__(self, config: Optional[ConfigManager] = None):
        self.config = config or ConfigManager()
        self._channels: Dict[str, ChannelInfo] = {}
        self._channel_instances: Dict[str, Any] = {}
        self._discover_channels()

    def _discover_channels(self) -> None:
        """Auto-discover all available channel modules."""
        from agentbridge.channels import (
            GitHubChannel,
            TwitterChannel,
            RedditChannel,
            YouTubeChannel,
            HackerNewsChannel,
            BilibiliChannel,
            ZhihuChannel,
            WeiboChannel,
            XiaohongshuChannel,
            RSSChannel,
            WebChannel,
        )

        channel_classes = [
            GitHubChannel,
            TwitterChannel,
            RedditChannel,
            YouTubeChannel,
            HackerNewsChannel,
            BilibiliChannel,
            ZhihuChannel,
            WeiboChannel,
            XiaohongshuChannel,
            RSSChannel,
            WebChannel,
        ]

        for cls in channel_classes:
            instance = cls(self.config)
            info = instance.get_info()
            self._channels[info.channel_id] = info
            self._channel_instances[info.channel_id] = instance

    def register_channel(self, channel_id: str, info: ChannelInfo, instance: Any) -> None:
        """Manually register a channel."""
        self._channels[channel_id] = info
        self._channel_instances[channel_id] = instance

    def list_channels(
        self,
        category: Optional[str] = None,
        enabled_only: bool = False,
        available_only: bool = False,
    ) -> List[ChannelInfo]:
        """List channels with optional filtering."""
        channels = list(self._channels.values())
        if category:
            channels = [c for c in channels if c.category == category]
        if enabled_only:
            channels = [c for c in channels if c.enabled]
        if available_only:
            channels = [c for c in channels if c.available]
        return channels

    def get_channel(self, channel_id: str) -> Optional[ChannelInfo]:
        """Get channel info by ID."""
        return self._channels.get(channel_id)

    def enable_channel(self, channel_id: str) -> bool:
        """Enable a channel."""
        if channel_id not in self._channels:
            return False
        self._channels[channel_id].enabled = True
        self.config.enable_channel(channel_id)
        return True

    def disable_channel(self, channel_id: str) -> bool:
        """Disable a channel."""
        if channel_id not in self._channels:
            return False
        self._channels[channel_id].enabled = False
        self.config.disable_channel(channel_id)
        return True

    def check_channel_health(self, channel_id: str) -> Dict[str, Any]:
        """Check health of a specific channel."""
        if channel_id not in self._channel_instances:
            return {"available": False, "error": "Channel not found"}
        instance = self._channel_instances[channel_id]
        try:
            result = instance.health_check()
            self._channels[channel_id].available = result.get("available", False)
            return result
        except Exception as e:
            return {"available": False, "error": str(e)}

    def check_all_health(self) -> Dict[str, Dict[str, Any]]:
        """Check health of all channels."""
        results = {}
        for channel_id in self._channels:
            results[channel_id] = self.check_channel_health(channel_id)
        return results

    def fetch(
        self,
        channel_id: str,
        query: str,
        **kwargs,
    ) -> FetchResult:
        """Fetch content from a specific channel."""
        if channel_id not in self._channel_instances:
            return FetchResult(
                channel_id=channel_id,
                success=False,
                content="",
                error=f"Channel '{channel_id}' not found",
            )

        instance = self._channel_instances[channel_id]
        try:
            result = instance.fetch(query, **kwargs)
            return result
        except Exception as e:
            return FetchResult(
                channel_id=channel_id,
                success=False,
                content="",
                error=f"Fetch error: {e}",
            )

    def fetch_multi(
        self,
        channel_ids: List[str],
        query: str,
        **kwargs,
    ) -> List[FetchResult]:
        """Fetch content from multiple channels in parallel."""
        results = []
        for cid in channel_ids:
            results.append(self.fetch(cid, query, **kwargs))
        return results

    def search_all(
        self,
        query: str,
        categories: Optional[List[str]] = None,
        limit_per_channel: int = 5,
    ) -> List[FetchResult]:
        """Search across all enabled channels."""
        channels = self.list_channels(enabled_only=True)
        if categories:
            channels = [c for c in channels if c.category in categories]

        results = []
        for channel in channels:
            result = self.fetch(
                channel.channel_id,
                query,
                limit=limit_per_channel,
            )
            if result.success:
                results.append(result)
        return results

    def get_categories(self) -> List[str]:
        """Get all unique channel categories."""
        return sorted(set(c.category for c in self._channels.values()))

    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics."""
        total = len(self._channels)
        enabled = sum(1 for c in self._channels.values() if c.enabled)
        available = sum(1 for c in self._channels.values() if c.available)
        return {
            "total_channels": total,
            "enabled_channels": enabled,
            "available_channels": available,
            "categories": self.get_categories(),
        }
