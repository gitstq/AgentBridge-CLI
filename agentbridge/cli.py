#!/usr/bin/env python3
"""
AgentBridge-CLI - Lightweight AI Agent Internet Capability Bridge Engine
轻量级AI Agent互联网能力桥接引擎

Usage:
    agentbridge search <query> [--channels <ids>] [--format <fmt>] [--limit <n>]
    agentbridge fetch <channel> <query> [--format <fmt>] [--limit <n>]
    agentbridge channels [--category <cat>] [--all]
    agentbridge doctor
    agentbridge config <set|get|reset> [key] [value]
    agentbridge info
    agentbridge version
"""

import sys
import argparse
from typing import List, Optional

from agentbridge import __version__
from agentbridge.core.engine import BridgeEngine
from agentbridge.core.config import ConfigManager
from agentbridge.core.doctor import DoctorEngine
from agentbridge.processors.cleaner import ContentCleaner
from agentbridge.processors.structurer import ContentStructurer
from agentbridge.processors.summarizer import ContentSummarizer
from agentbridge.utils.output import format_table, format_json


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="agentbridge",
        description="🦞 AgentBridge-CLI - Lightweight AI Agent Internet Capability Bridge Engine",
        epilog="轻量级AI Agent互联网能力桥接引擎",
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # search command
    search_parser = subparsers.add_parser(
        "search", help="Search across all enabled channels"
    )
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument(
        "-c", "--channels", help="Comma-separated channel IDs to search"
    )
    search_parser.add_argument(
        "-f", "--format", choices=["markdown", "json", "text"], default="markdown",
        help="Output format (default: markdown)",
    )
    search_parser.add_argument(
        "-l", "--limit", type=int, default=5, help="Results per channel (default: 5)"
    )
    search_parser.add_argument(
        "--categories", help="Comma-separated categories to filter"
    )

    # fetch command
    fetch_parser = subparsers.add_parser(
        "fetch", help="Fetch content from a specific channel"
    )
    fetch_parser.add_argument("channel", help="Channel ID (e.g., github, reddit, hackernews)")
    fetch_parser.add_argument("query", help="Search query or URL")
    fetch_parser.add_argument(
        "-f", "--format", choices=["markdown", "json", "text"], default="markdown",
        help="Output format (default: markdown)",
    )
    fetch_parser.add_argument(
        "-l", "--limit", type=int, default=10, help="Max results (default: 10)"
    )
    fetch_parser.add_argument(
        "-t", "--type", default=None, help="Fetch type (channel-specific)"
    )

    # channels command
    channels_parser = subparsers.add_parser(
        "channels", help="List available channels"
    )
    channels_parser.add_argument(
        "-c", "--category", help="Filter by category"
    )
    channels_parser.add_argument(
        "--all", action="store_true", help="Show all channels (including disabled)"
    )
    channels_parser.add_argument(
        "-f", "--format", choices=["table", "json"], default="table",
        help="Output format (default: table)",
    )

    # doctor command
    subparsers.add_parser("doctor", help="Run environment diagnostics")

    # config command
    config_parser = subparsers.add_parser("config", help="Manage configuration")
    config_parser.add_argument("action", choices=["get", "set", "reset", "path"])
    config_parser.add_argument("key", nargs="?", help="Config key")
    config_parser.add_argument("value", nargs="?", help="Config value")

    # info command
    subparsers.add_parser("info", help="Show engine info and stats")

    # enable/disable commands
    enable_parser = subparsers.add_parser("enable", help="Enable a channel")
    enable_parser.add_argument("channel", help="Channel ID to enable")

    disable_parser = subparsers.add_parser("disable", help="Disable a channel")
    disable_parser.add_argument("channel", help="Channel ID to disable")

    # health command
    health_parser = subparsers.add_parser("health", help="Check channel health")
    health_parser.add_argument("channel", nargs="?", help="Channel ID (optional, checks all if omitted)")

    return parser


def cmd_search(args, engine: BridgeEngine) -> int:
    """Execute search command."""
    channel_ids = None
    if args.channels:
        channel_ids = [c.strip() for c in args.channels.split(",")]

    categories = None
    if args.categories:
        categories = [c.strip() for c in args.categories.split(",")]

    if channel_ids:
        results = engine.fetch_multi(channel_ids, args.query, limit=args.limit)
    else:
        results = engine.search_all(
            args.query,
            categories=categories,
            limit_per_channel=args.limit,
        )

    if not results:
        print("No results found. Try enabling more channels with: agentbridge enable <channel>")
        return 1

    # Format output
    if args.format == "json":
        print(ContentStructurer.to_json([vars(r) for r in results]))
    elif args.format == "text":
        print(ContentStructurer.to_plain_text([vars(r) for r in results]))
    else:
        report = ContentStructurer.to_markdown_report(
            f"AgentBridge Search: {args.query}",
            [vars(r) for r in results],
        )
        print(report)

    # Print summary
    summary = ContentSummarizer.generate_cross_channel_summary([vars(r) for r in results])
    print(f"\n---\n{summary}")
    return 0


def cmd_fetch(args, engine: BridgeEngine) -> int:
    """Execute fetch command."""
    kwargs = {"limit": args.limit}
    if args.type:
        kwargs["type"] = args.type

    result = engine.fetch(args.channel, args.query, **kwargs)

    if not result.success:
        print(f"❌ Error: {result.error}")
        return 1

    if args.format == "json":
        print(format_json(vars(result)))
    elif args.format == "text":
        print(result.content)
    else:
        if result.title:
            print(f"# {result.title}\n")
        if result.url:
            print(f"Source: {result.url}\n")
        print(result.content)

    return 0


def cmd_channels(args, engine: BridgeEngine) -> int:
    """Execute channels list command."""
    channels = engine.list_channels(
        category=args.category,
        enabled_only=not args.all,
    )

    if args.format == "json":
        data = [
            {
                "id": c.channel_id,
                "name": c.name,
                "description": c.description,
                "category": c.category,
                "platform": c.platform,
                "enabled": c.enabled,
                "available": c.available,
                "tags": c.tags,
            }
            for c in channels
        ]
        print(format_json(data))
    else:
        table_data = [
            {
                "ID": c.channel_id,
                "Name": c.name,
                "Category": c.category,
                "Platform": c.platform,
                "Status": "✅" if c.enabled else "⚪",
                "Available": "🟢" if c.available else "🔴",
            }
            for c in channels
        ]
        print(format_table(table_data))
        print(f"\nTotal: {len(channels)} channels | "
              f"Enabled: {sum(1 for c in channels if c.enabled)} | "
              f"Available: {sum(1 for c in channels if c.available)}")

    return 0


def cmd_doctor(args, engine: BridgeEngine) -> int:
    """Execute doctor command."""
    doctor = DoctorEngine()
    report = doctor.run_full_diagnosis(engine.config.config_path_str)

    status_icons = {
        "ok": "✅",
        "warning": "⚠️",
        "error": "❌",
        "skip": "⏭️",
    }

    print("🦞 AgentBridge Doctor - Environment Diagnostics\n")
    print("=" * 50)

    for result in report.results:
        icon = status_icons.get(result.status, "❓")
        print(f"\n{icon} {result.name}")
        print(f"   {result.message}")
        if result.details:
            print(f"   {result.details}")
        if result.fix_hint:
            print(f"   💡 Fix: {result.fix_hint}")

    print("\n" + "=" * 50)
    print(f"Results: ✅ {report.ok_count} OK | ⚠️ {report.warning_count} Warnings | "
          f"❌ {report.error_count} Errors | ⏭️ {report.skip_count} Skipped")

    if report.is_healthy:
        print("\n🎉 Your environment is healthy!")
    else:
        print("\n⚠️ Some issues detected. Please fix the errors above.")

    return 0 if report.is_healthy else 1


def cmd_config(args, engine: BridgeEngine) -> int:
    """Execute config command."""
    config = engine.config

    if args.action == "path":
        print(config.config_path_str)
    elif args.action == "get":
        if args.key:
            value = config.get(args.key)
            print(f"{args.key} = {value}")
        else:
            print(format_json(config.to_dict()))
    elif args.action == "set":
        if not args.key or not args.value:
            print("❌ Usage: agentbridge config set <key> <value>")
            return 1
        config.set(args.key, args.value)
        print(f"✅ Set {args.key} = {args.value}")
    elif args.action == "reset":
        config.reset()
        print("✅ Configuration reset to defaults")

    return 0


def cmd_info(args, engine: BridgeEngine) -> int:
    """Execute info command."""
    stats = engine.get_stats()
    health = engine.check_all_health()

    print("🦞 AgentBridge-CLI")
    print(f"   Version: {__version__}")
    print(f"   Config: {engine.config.config_path_str}")
    print()
    print("📊 Engine Stats:")
    print(f"   Total Channels: {stats['total_channels']}")
    print(f"   Enabled: {stats['enabled_channels']}")
    print(f"   Available: {stats['available_channels']}")
    print(f"   Categories: {', '.join(stats['categories'])}")
    print()
    print("🏥 Channel Health:")

    for cid, h in health.items():
        icon = "🟢" if h.get("available") else "🔴"
        msg = h.get("message", h.get("error", ""))
        print(f"   {icon} {cid}: {msg[:60]}")

    return 0


def cmd_enable(args, engine: BridgeEngine) -> int:
    """Enable a channel."""
    if engine.enable_channel(args.channel):
        print(f"✅ Channel '{args.channel}' enabled")
        return 0
    print(f"❌ Channel '{args.channel}' not found")
    return 1


def cmd_disable(args, engine: BridgeEngine) -> int:
    """Disable a channel."""
    if engine.disable_channel(args.channel):
        print(f"✅ Channel '{args.channel}' disabled")
        return 0
    print(f"❌ Channel '{args.channel}' not found")
    return 1


def cmd_health(args, engine: BridgeEngine) -> int:
    """Check channel health."""
    if args.channel:
        result = engine.check_channel_health(args.channel)
        icon = "🟢" if result.get("available") else "🔴"
        print(f"{icon} {args.channel}: {result.get('message', result.get('error', ''))}")
    else:
        results = engine.check_all_health()
        for cid, r in results.items():
            icon = "🟢" if r.get("available") else "🔴"
            msg = r.get("message", r.get("error", ""))
            print(f"{icon} {cid}: {msg[:60]}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    # Initialize engine
    config = ConfigManager()
    engine = BridgeEngine(config)

    # Route commands
    commands = {
        "search": cmd_search,
        "fetch": cmd_fetch,
        "channels": cmd_channels,
        "doctor": cmd_doctor,
        "config": cmd_config,
        "info": cmd_info,
        "enable": cmd_enable,
        "disable": cmd_disable,
        "health": cmd_health,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args, engine)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
