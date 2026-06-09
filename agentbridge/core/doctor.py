"""
Doctor Engine - Environment diagnostics and health checks
环境诊断引擎 - 平台健康检测与依赖诊断
"""

import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DiagnosticResult:
    """Result of a single diagnostic check."""
    name: str
    status: str  # "ok", "warning", "error", "skip"
    message: str
    details: Optional[str] = None
    fix_hint: Optional[str] = None


@dataclass
class DiagnosticReport:
    """Complete diagnostic report."""
    results: List[DiagnosticResult] = field(default_factory=list)

    @property
    def ok_count(self) -> int:
        return sum(1 for r in self.results if r.status == "ok")

    @property
    def warning_count(self) -> int:
        return sum(1 for r in self.results if r.status == "warning")

    @property
    def error_count(self) -> int:
        return sum(1 for r in self.results if r.status == "error")

    @property
    def skip_count(self) -> int:
        return sum(1 for r in self.results if r.status == "skip")

    @property
    def is_healthy(self) -> bool:
        return self.error_count == 0


class DoctorEngine:
    """Environment diagnostics and health check engine."""

    # Tools that AgentBridge channels may depend on
    REQUIRED_TOOLS = {
        "curl": "HTTP requests (fallback)",
        "python3": "Python runtime",
    }

    OPTIONAL_TOOLS = {
        "gh": "GitHub CLI - for GitHub channel",
        "yt-dlp": "YouTube downloader - for YouTube channel",
        "jq": "JSON processor - for data parsing",
        "rsvg-convert": "SVG converter - for image processing",
    }

    def __init__(self):
        self.results: List[DiagnosticResult] = []

    def check_python_version(self) -> DiagnosticResult:
        """Check Python version meets minimum requirements."""
        version = sys.version_info
        if version >= (3, 9):
            return DiagnosticResult(
                name="Python Version",
                status="ok",
                message=f"Python {version.major}.{version.minor}.{version.micro}",
            )
        return DiagnosticResult(
            name="Python Version",
            status="error",
            message=f"Python {version.major}.{version.minor} is below minimum 3.9",
            fix_hint="Upgrade to Python 3.9 or later",
        )

    def check_tool(self, tool_name: str, description: str) -> DiagnosticResult:
        """Check if a CLI tool is available."""
        path = shutil.which(tool_name)
        if path:
            try:
                result = subprocess.run(
                    [tool_name, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                version_info = result.stdout.strip().split("\n")[0]
                return DiagnosticResult(
                    name=f"Tool: {tool_name}",
                    status="ok",
                    message=f"Found at {path}",
                    details=version_info,
                )
            except (subprocess.TimeoutExpired, OSError):
                return DiagnosticResult(
                    name=f"Tool: {tool_name}",
                    status="ok",
                    message=f"Found at {path}",
                )
        return DiagnosticResult(
            name=f"Tool: {tool_name}",
            status="warning",
            message=f"{tool_name} not found ({description})",
            fix_hint=f"Install {tool_name}: visit its official website",
        )

    def check_network(self) -> DiagnosticResult:
        """Check basic network connectivity."""
        import urllib.request
        import urllib.error

        try:
            req = urllib.request.Request(
                "https://httpbin.org/get",
                headers={"User-Agent": "AgentBridge-CLI/1.0.0"},
                method="HEAD",
            )
            urllib.request.urlopen(req, timeout=10)
            return DiagnosticResult(
                name="Network Connectivity",
                status="ok",
                message="Network connection successful",
            )
        except urllib.error.URLError as e:
            return DiagnosticResult(
                name="Network Connectivity",
                status="error",
                message=f"Network connection failed: {e.reason}",
                fix_hint="Check your internet connection and proxy settings",
            )
        except Exception as e:
            return DiagnosticResult(
                name="Network Connectivity",
                status="warning",
                message=f"Network check inconclusive: {e}",
            )

    def check_config_dir(self, config_path: str) -> DiagnosticResult:
        """Check config directory exists and is writable."""
        from pathlib import Path

        config_dir = Path(config_path).parent
        if config_dir.exists():
            if os.access(config_dir, os.W_OK):
                return DiagnosticResult(
                    name="Config Directory",
                    status="ok",
                    message=f"Config dir: {config_dir}",
                )
            return DiagnosticResult(
                name="Config Directory",
                status="error",
                message=f"Config dir not writable: {config_dir}",
                fix_hint=f"chmod +w {config_dir}",
            )
        try:
            config_dir.mkdir(parents=True, exist_ok=True)
            return DiagnosticResult(
                name="Config Directory",
                status="ok",
                message=f"Config dir created: {config_dir}",
            )
        except OSError as e:
            return DiagnosticResult(
                name="Config Directory",
                status="error",
                message=f"Cannot create config dir: {e}",
                fix_hint="Manually create the directory",
            )

    def run_full_diagnosis(self, config_path: str = "") -> DiagnosticReport:
        """Run all diagnostic checks and return a complete report."""
        self.results = []

        # Core checks
        self.results.append(self.check_python_version())
        self.results.append(self.check_network())

        # Config directory
        if config_path:
            self.results.append(self.check_config_dir(config_path))

        # Required tools
        for tool, desc in self.REQUIRED_TOOLS.items():
            self.results.append(self.check_tool(tool, desc))

        # Optional tools
        for tool, desc in self.OPTIONAL_TOOLS.items():
            self.results.append(self.check_tool(tool, desc))

        return DiagnosticReport(results=self.results)


# Need os module
import os
