"""
Core Engine Module - Channel Registry, Discovery, and Dispatch
核心引擎模块 - 渠道注册、发现与调度
"""

from .engine import BridgeEngine
from .config import ConfigManager
from .doctor import DoctorEngine

__all__ = ["BridgeEngine", "ConfigManager", "DoctorEngine"]
