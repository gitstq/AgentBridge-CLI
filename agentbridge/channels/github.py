"""
GitHub Channel - Fetch content from GitHub (repos, issues, PRs, users)
GitHub渠道 - 获取仓库、Issue、PR、用户信息
"""

from typing import Any, Dict, List, Optional
from agentbridge.channels.base import BaseChannel
from agentbridge.core.engine import ChannelInfo, FetchResult
from agentbridge.utils.http import HttpClient


class GitHubChannel(BaseChannel):
    """Fetch content from GitHub using the public API."""

    API_BASE = "https://api.github.com"

    def __init__(self, config=None):
        super().__init__(config)
        self.http = HttpClient(timeout=30)
        self.token = None
        if config:
            ch_config = config.get_channel_config("github")
            self.token = ch_config.get("token") if ch_config else None

    def get_info(self) -> ChannelInfo:
        return ChannelInfo(
            channel_id="github",
            name="GitHub",
            description="Search repos, issues, PRs, and user profiles on GitHub",
            category="dev",
            platform="api",
            requires_auth=False,
            tags=["code", "repos", "issues", "developers", "open-source"],
        )

    def _get_headers(self) -> Dict[str, str]:
        headers = {"Accept": "application/vnd.github.v3+json"}
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        return headers

    def health_check(self) -> Dict[str, Any]:
        # Test with a simple public endpoint
        result = self.http.get(
            f"{self.API_BASE}/repositories",
            params={"since": "0", "per_page": "1"},
            headers=self._get_headers(),
        )
        if result.get("success"):
            return {
                "available": True,
                "message": "GitHub API accessible (unauthenticated rate limit: 10 req/min)",
            }
        return {
            "available": False,
            "error": result.get("error", "Unknown error"),
        }

    def fetch(self, query: str, **kwargs) -> FetchResult:
        """Search GitHub. Supports: repos, issues, users, code."""
        search_type = kwargs.get("type", "repos")
        limit = kwargs.get("limit", 10)
        sort = kwargs.get("sort", "stars" if search_type == "repos" else "updated")

        url = f"{self.API_BASE}/search/{search_type}"
        params = {
            "q": query,
            "sort": sort,
            "order": "desc",
            "per_page": min(limit, 30),
        }

        result = self.http.get(url, params=params, headers=self._get_headers())

        if not result.get("success"):
            return self._make_error_result("github", result.get("error", "API request failed"))

        data = result.get("json", {})
        total = data.get("total_count", 0)
        items = data.get("items", [])

        # Format items
        formatted_items = []
        for item in items[:limit]:
            formatted_items.append(self._format_item(item, search_type))

        content = self._build_content(formatted_items, search_type, total, query)

        return self._make_success_result(
            channel_id="github",
            content=content,
            title=f"GitHub {search_type.title()} Search: {query}",
            url=f"https://github.com/search?q={query}&type={search_type}",
            items=formatted_items,
            metadata={"total_count": total, "search_type": search_type},
        )

    def _format_item(self, item: Dict, search_type: str) -> Dict[str, Any]:
        """Format a GitHub search result item."""
        if search_type == "repos":
            return {
                "title": item.get("full_name", "Unknown"),
                "url": item.get("html_url", ""),
                "description": item.get("description", "") or "No description",
                "stars": item.get("stargazers_count", 0),
                "forks": item.get("forks_count", 0),
                "language": item.get("language", "N/A"),
                "updated": item.get("updated_at", ""),
            }
        elif search_type == "issues":
            return {
                "title": item.get("title", "Unknown"),
                "url": item.get("html_url", ""),
                "description": item.get("body", "")[:200] if item.get("body") else "",
                "state": item.get("state", ""),
                "labels": [l["name"] for l in item.get("labels", [])],
                "created": item.get("created_at", ""),
            }
        elif search_type == "users":
            return {
                "title": item.get("login", "Unknown"),
                "url": item.get("html_url", ""),
                "description": item.get("bio", "") or "No bio",
                "followers": item.get("followers", 0),
                "repos": item.get("public_repos", 0),
            }
        return {"title": str(item.get("name", "Unknown")), "url": item.get("html_url", "")}

    def _build_content(
        self, items: List[Dict], search_type: str, total: int, query: str
    ) -> str:
        """Build text content from search results."""
        lines = [
            f"## GitHub {search_type.title()} Search Results",
            f"**Query:** `{query}` | **Total:** {total} results",
            "",
        ]

        for i, item in enumerate(items, 1):
            lines.append(f"### {i}. {item.get('title', 'Unknown')}")
            if item.get("url"):
                lines.append(f"- **URL:** {item['url']}")
            if item.get("description"):
                lines.append(f"- **Description:** {item['description'][:200]}")
            if search_type == "repos":
                lines.append(
                    f"- ⭐ {item.get('stars', 0)} | 🍴 {item.get('forks', 0)} | "
                    f"💻 {item.get('language', 'N/A')}"
                )
            elif search_type == "users":
                lines.append(
                    f"- 👥 {item.get('followers', 0)} followers | "
                    f"📦 {item.get('repos', 0)} repos"
                )
            lines.append("")

        return "\n".join(lines)
