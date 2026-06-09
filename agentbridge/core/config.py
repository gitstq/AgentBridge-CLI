"""
Configuration Manager - Persistent config storage and management
配置管理器 - 持久化配置存储与管理
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """Manages AgentBridge configuration with file-based persistence."""

    DEFAULT_CONFIG_DIR = Path.home() / ".agentbridge"
    CONFIG_FILE = "config.json"
    CHANNELS_DIR = "channels"

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or self.DEFAULT_CONFIG_DIR
        self.config_path = self.config_dir / self.CONFIG_FILE
        self.channels_dir = self.config_dir / self.CHANNELS_DIR
        self._config: Dict[str, Any] = {}
        self._ensure_dirs()
        self._load()

    def _ensure_dirs(self) -> None:
        """Ensure config directories exist."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.channels_dir.mkdir(parents=True, exist_ok=True)

    def _load(self) -> None:
        """Load configuration from disk."""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self._config = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._config = {}
        else:
            self._config = self._default_config()

    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            "version": "1.0.0",
            "output_format": "markdown",
            "cache_enabled": True,
            "cache_ttl_seconds": 300,
            "request_timeout": 30,
            "user_agent": "AgentBridge-CLI/1.0.0",
            "max_retries": 3,
            "retry_delay": 1.0,
            "enabled_channels": [],
            "channel_configs": {},
            "global_headers": {},
        }

    def _save(self) -> None:
        """Persist configuration to disk."""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except OSError as e:
            raise RuntimeError(f"Failed to save config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value by key (supports dot notation)."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """Set a config value by key (supports dot notation)."""
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config or not isinstance(config[k], dict):
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self._save()

    def get_channel_config(self, channel_id: str) -> Dict[str, Any]:
        """Get configuration for a specific channel."""
        return self._config.get("channel_configs", {}).get(channel_id, {})

    def set_channel_config(self, channel_id: str, config: Dict[str, Any]) -> None:
        """Set configuration for a specific channel."""
        if "channel_configs" not in self._config:
            self._config["channel_configs"] = {}
        self._config["channel_configs"][channel_id] = config
        self._save()

    def enable_channel(self, channel_id: str) -> None:
        """Enable a channel by ID."""
        enabled = self._config.get("enabled_channels", [])
        if channel_id not in enabled:
            enabled.append(channel_id)
            self._config["enabled_channels"] = enabled
            self._save()

    def disable_channel(self, channel_id: str) -> None:
        """Disable a channel by ID."""
        enabled = self._config.get("enabled_channels", [])
        if channel_id in enabled:
            enabled.remove(channel_id)
            self._config["enabled_channels"] = enabled
            self._save()

    def list_enabled_channels(self) -> list:
        """List all enabled channel IDs."""
        return self._config.get("enabled_channels", [])

    @property
    def config_path_str(self) -> str:
        """Return config path as string."""
        return str(self.config_path)

    def reset(self) -> None:
        """Reset configuration to defaults."""
        self._config = self._default_config()
        self._save()

    def to_dict(self) -> Dict[str, Any]:
        """Return full config as dictionary."""
        return self._config.copy()
