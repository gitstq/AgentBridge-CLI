"""
Tests for AgentBridge-CLI core modules
"""

import sys
import os
import unittest

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentbridge.utils.output import (
    format_table,
    format_json,
    truncate_text,
    count_tokens_approx,
    format_bytes,
)
from agentbridge.processors.structurer import ContentStructurer


class TestContentCleaner(unittest.TestCase):
    """Test ContentCleaner utility."""

    def setUp(self):
        from agentbridge.processors.cleaner import ContentCleaner
        self.cleaner = ContentCleaner

    def test_strip_html(self):
        html = "<p>Hello <b>World</b></p><script>alert('x')</script>"
        result = self.cleaner.strip_html(html)
        self.assertIn("Hello", result)
        self.assertIn("World", result)
        self.assertNotIn("<script>", result)
        self.assertNotIn("<b>", result)

    def test_normalize_whitespace(self):
        text = "Hello   World"
        result = self.cleaner.normalize_whitespace(text)
        self.assertIn("Hello", result)
        self.assertIn("World", result)
        self.assertNotIn("   ", result)

    def test_extract_urls(self):
        text = "Visit https://example.com and http://test.org"
        urls = self.cleaner.extract_urls(text)
        self.assertEqual(len(urls), 2)
        self.assertIn("https://example.com", urls)

    def test_remove_urls(self):
        text = "Visit https://example.com for more"
        result = self.cleaner.remove_urls(text)
        self.assertNotIn("https://", result)

    def test_truncate_to_tokens(self):
        text = "Hello world " * 1000
        result = self.cleaner.truncate_to_tokens(text, max_tokens=50)
        self.assertTrue(len(result) < len(text))
        self.assertIn("truncated", result)


class TestCacheStore(unittest.TestCase):
    """Test CacheStore utility."""

    def setUp(self):
        from agentbridge.utils.cache import CacheStore
        self.cache = CacheStore(default_ttl=1)

    def test_set_and_get(self):
        self.cache.set("key1", "value1")
        self.assertEqual(self.cache.get("key1"), "value1")

    def test_get_missing(self):
        self.assertIsNone(self.cache.get("nonexistent"))

    def test_delete(self):
        self.cache.set("key1", "value1")
        self.assertTrue(self.cache.delete("key1"))
        self.assertIsNone(self.cache.get("key1"))

    def test_ttl_expiry(self):
        import time
        self.cache.set("key1", "value1", ttl=0)
        time.sleep(0.1)
        self.assertIsNone(self.cache.get("key1"))

    def test_clear(self):
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        self.cache.clear()
        self.assertEqual(self.cache.size, 0)

    def test_stats(self):
        self.cache.set("key1", "value1")
        self.cache.get("key1")  # hit
        self.cache.get("key2")  # miss
        stats = self.cache.stats
        self.assertEqual(stats["hits"], 1)
        self.assertEqual(stats["misses"], 1)


class TestOutputUtils(unittest.TestCase):
    """Test output formatting utilities."""

    def test_format_table(self):
        data = [
            {"Name": "GitHub", "Status": "OK"},
            {"Name": "Reddit", "Status": "OK"},
        ]
        result = format_table(data)
        self.assertIn("GitHub", result)
        self.assertIn("Reddit", result)
        self.assertIn("Name", result)
        self.assertIn("---", result)

    def test_format_table_empty(self):
        result = format_table([])
        self.assertEqual(result, "(no data)")

    def test_format_json(self):
        data = {"key": "value", "number": 42}
        result = format_json(data)
        self.assertIn('"key"', result)
        self.assertIn('"value"', result)

    def test_truncate_text(self):
        text = "A" * 100
        result = truncate_text(text, max_length=50)
        self.assertTrue(len(result) < 100)
        self.assertTrue(result.endswith("..."))

    def test_count_tokens_approx(self):
        # English text
        tokens = count_tokens_approx("Hello world, this is a test")
        self.assertGreater(tokens, 0)
        # CJK text
        tokens_cjk = count_tokens_approx("你好世界")
        self.assertGreater(tokens_cjk, 0)

    def test_format_bytes(self):
        self.assertEqual(format_bytes(500), "500.0 B")
        self.assertEqual(format_bytes(1500), "1.5 KB")
        self.assertEqual(format_bytes(1500000), "1.4 MB")


class TestConfigManager(unittest.TestCase):
    """Test ConfigManager."""

    def setUp(self):
        import tempfile
        from agentbridge.core.config import ConfigManager
        self.tmpdir = tempfile.mkdtemp()
        self.config = ConfigManager(config_dir=__import__("pathlib").Path(self.tmpdir))

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_default_config(self):
        self.assertIsNotNone(self.config.get("version"))
        self.assertEqual(self.config.get("output_format"), "markdown")

    def test_set_and_get(self):
        self.config.set("test_key", "test_value")
        self.assertEqual(self.config.get("test_key"), "test_value")

    def test_dot_notation(self):
        self.config.set("channel_configs.github.token", "abc123")
        self.assertEqual(self.config.get("channel_configs.github.token"), "abc123")

    def test_enable_channel(self):
        self.config.enable_channel("github")
        self.assertIn("github", self.config.list_enabled_channels())

    def test_disable_channel(self):
        self.config.enable_channel("github")
        self.config.disable_channel("github")
        self.assertNotIn("github", self.config.list_enabled_channels())

    def test_reset(self):
        self.config.set("test_key", "test_value")
        self.config.reset()
        self.assertIsNone(self.config.get("test_key"))


class TestBridgeEngine(unittest.TestCase):
    """Test BridgeEngine core functionality."""

    def setUp(self):
        import tempfile
        from agentbridge.core.config import ConfigManager
        from agentbridge.core.engine import BridgeEngine
        tmpdir = tempfile.mkdtemp()
        config = ConfigManager(config_dir=__import__("pathlib").Path(tmpdir))
        self.engine = BridgeEngine(config)

    def test_channel_discovery(self):
        stats = self.engine.get_stats()
        self.assertGreater(stats["total_channels"], 0)

    def test_list_channels(self):
        channels = self.engine.list_channels()
        self.assertGreater(len(channels), 0)

    def test_list_by_category(self):
        channels = self.engine.list_channels(category="dev")
        for c in channels:
            self.assertEqual(c.category, "dev")

    def test_get_channel(self):
        channel = self.engine.get_channel("github")
        self.assertIsNotNone(channel)
        self.assertEqual(channel.channel_id, "github")

    def test_get_nonexistent_channel(self):
        channel = self.engine.get_channel("nonexistent")
        self.assertIsNone(channel)

    def test_enable_disable(self):
        self.assertTrue(self.engine.enable_channel("github"))
        channels = self.engine.list_channels(enabled_only=True)
        self.assertTrue(any(c.channel_id == "github" for c in channels))

        self.assertTrue(self.engine.disable_channel("github"))
        channels = self.engine.list_channels(enabled_only=True)
        self.assertFalse(any(c.channel_id == "github" for c in channels))

    def test_categories(self):
        cats = self.engine.get_categories()
        self.assertIn("dev", cats)
        self.assertIn("social", cats)
        self.assertIn("chinese", cats)

    def test_fetch_nonexistent_channel(self):
        result = self.engine.fetch("nonexistent", "test")
        self.assertFalse(result.success)
        self.assertIn("not found", result.error)


class TestHttpClient(unittest.TestCase):
    """Test HttpClient."""

    def setUp(self):
        from agentbridge.utils.http import HttpClient
        self.http = HttpClient(timeout=10)

    def test_get_success(self):
        result = self.http.get("https://httpbin.org/get")
        self.assertTrue(result["success"])
        self.assertEqual(result["status_code"], 200)

    def test_get_json(self):
        data = self.http.fetch_json("https://httpbin.org/json")
        self.assertIsNotNone(data)
        self.assertIn("slideshow", data)

    def test_get_text(self):
        text = self.http.fetch_text("https://example.com")
        self.assertIsNotNone(text)
        self.assertIn("Example Domain", text)

    def test_get_404(self):
        result = self.http.get("https://httpbin.org/status/404")
        self.assertFalse(result["success"])
        self.assertEqual(result["status_code"], 404)


class TestContentStructurer(unittest.TestCase):
    """Test ContentStructurer."""

    def test_to_json(self):
        results = [{
            "channel_id": "test",
            "success": True,
            "content": "Hello",
            "items": [],
        }]
        output = ContentStructurer.to_json(results)
        self.assertIn("test", output)

    def test_merge_items(self):
        results = [
            {
                "channel_id": "a",
                "success": True,
                "items": [
                    {"title": "Alpha", "url": "https://a.com"},
                    {"title": "Beta", "url": "https://b.com"},
                ],
            },
            {
                "channel_id": "b",
                "success": True,
                "items": [
                    {"title": "Gamma", "url": "https://c.com"},
                ],
            },
        ]
        merged = ContentStructurer.merge_items(results)
        self.assertEqual(len(merged), 3)


if __name__ == "__main__":
    unittest.main()
