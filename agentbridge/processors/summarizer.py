"""
Content Summarizer - Optional AI-powered content summarization
内容摘要器 - 可选的AI驱动内容摘要
"""

from typing import Any, Dict, List, Optional


class ContentSummarizer:
    """
    Content summarization utility.

    Provides template-based summarization that works without any LLM API.
    For AI-powered summarization, users can integrate their own LLM provider.
    """

    @staticmethod
    def generate_summary(
        channel_id: str,
        items: List[Dict[str, Any]],
        max_items: int = 5,
    ) -> str:
        """Generate a brief summary of fetched items."""
        if not items:
            return f"No content found from {channel_id}."

        top_items = items[:max_items]
        lines = [f"**Summary from {channel_id}:** {len(items)} items found.", ""]

        for i, item in enumerate(top_items, 1):
            title = item.get("title", "Untitled")
            desc = item.get("description", "")[:100]
            lines.append(f"{i}. {title}")
            if desc:
                lines.append(f"   {desc}")

        if len(items) > max_items:
            lines.append(f"\n... and {len(items) - max_items} more items.")

        return "\n".join(lines)

    @staticmethod
    def generate_cross_channel_summary(
        all_results: List[Dict[str, Any]],
    ) -> str:
        """Generate a summary across multiple channels."""
        total_items = 0
        channel_counts = {}

        for r in all_results:
            if r.get("success"):
                count = len(r.get("items", []))
                channel_counts[r.get("channel_id", "unknown")] = count
                total_items += count

        lines = [
            f"**Cross-Channel Summary:**",
            f"Total items: {total_items} from {len(channel_counts)} channels.",
            "",
        ]

        for channel, count in sorted(channel_counts.items(), key=lambda x: -x[1]):
            lines.append(f"- {channel}: {count} items")

        return "\n".join(lines)
