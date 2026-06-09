"""
HTTP Utility - Lightweight HTTP request handler
HTTP请求工具 - 轻量级HTTP请求处理
"""

import json
import urllib.request
import urllib.error
import urllib.parse
from typing import Any, Dict, Optional


class HttpClient:
    """Lightweight HTTP client using only Python standard library."""

    DEFAULT_TIMEOUT = 30
    DEFAULT_USER_AGENT = "AgentBridge-CLI/1.0.0"

    def __init__(
        self,
        timeout: int = DEFAULT_TIMEOUT,
        user_agent: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        self.timeout = timeout
        self.headers = {
            "User-Agent": user_agent or self.DEFAULT_USER_AGENT,
            **(headers or {}),
        }

    def get(
        self,
        url: str,
        params: Optional[Dict[str, str]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Perform HTTP GET request.

        Returns:
            Dict with 'status_code', 'body' (str), 'json' (parsed if possible), 'headers'
        """
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"

        req_headers = {**self.headers, **(headers or {})}
        req = urllib.request.Request(url, headers=req_headers, method="GET")

        try:
            response = urllib.request.urlopen(req, timeout=timeout or self.timeout)
            body = response.read().decode("utf-8", errors="replace")
            content_type = response.headers.get("Content-Type", "")

            result = {
                "status_code": response.status,
                "body": body,
                "headers": dict(response.headers),
                "success": True,
            }

            # Try JSON parsing
            if "application/json" in content_type:
                try:
                    result["json"] = json.loads(body)
                except json.JSONDecodeError:
                    result["json"] = None

            return result

        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            return {
                "status_code": e.code,
                "body": body,
                "headers": dict(e.headers) if e.headers else {},
                "success": False,
                "error": f"HTTP {e.code}: {e.reason}",
            }
        except urllib.error.URLError as e:
            return {
                "status_code": 0,
                "body": "",
                "headers": {},
                "success": False,
                "error": f"URL Error: {e.reason}",
            }
        except Exception as e:
            return {
                "status_code": 0,
                "body": "",
                "headers": {},
                "success": False,
                "error": f"Request failed: {e}",
            }

    def fetch_json(
        self,
        url: str,
        params: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> Optional[Dict[str, Any]]:
        """Convenience method: GET and return parsed JSON."""
        result = self.get(url, params=params, **kwargs)
        if result.get("success") and result.get("json") is not None:
            return result["json"]
        return None

    def fetch_text(
        self,
        url: str,
        params: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> Optional[str]:
        """Convenience method: GET and return text body."""
        result = self.get(url, params=params, **kwargs)
        if result.get("success"):
            return result["body"]
        return None
