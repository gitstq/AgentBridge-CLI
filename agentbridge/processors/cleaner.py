"""
Content Cleaner - Clean and normalize fetched content
内容清洗器 - 清洗和标准化获取的内容
"""

import re
from typing import Optional


class ContentCleaner:
    """Clean and normalize content from various sources."""

    @staticmethod
    def strip_html(text: str) -> str:
        """Remove all HTML tags from text."""
        text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r"<[^>]+>", "", text)
        return text.strip()

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Normalize whitespace: collapse multiple spaces, trim lines."""
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
        return text.strip()

    @staticmethod
    def remove_urls(text: str) -> str:
        """Remove URLs from text."""
        return re.sub(r"https?://\S+", "", text)

    @staticmethod
    def extract_urls(text: str) -> list:
        """Extract all URLs from text."""
        return re.findall(r"https?://\S+", text)

    @staticmethod
    def clean_markdown(text: str) -> str:
        """Clean markdown formatting artifacts."""
        # Remove excessive bold/italic markers
        text = re.sub(r"\*{3,}", "", text)
        text = re.sub(r"_{3,}", "", text)
        # Remove empty links
        text = re.sub(r"\[\]\([^)]+\)", "", text)
        # Remove excessive headers
        text = re.sub(r"#{4,}", "###", text)
        return text

    @staticmethod
    def truncate_to_tokens(text: str, max_tokens: int = 4000) -> str:
        """Truncate text to approximate token count."""
        cjk_count = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
        other_count = len(text) - cjk_count
        approx_tokens = int(cjk_count / 1.5 + other_count / 4)

        if approx_tokens <= max_tokens:
            return text

        # Binary search for truncation point
        ratio = max_tokens / approx_tokens
        cut_point = int(len(text) * ratio * 0.9)
        return text[:cut_point] + "\n\n... (truncated)"

    @classmethod
    def clean(cls, text: str, strip_html: bool = True, normalize: bool = True) -> str:
        """Apply all cleaning steps."""
        if strip_html:
            text = cls.strip_html(text)
        if normalize:
            text = cls.normalize_whitespace(text)
        text = cls.clean_markdown(text)
        return text
