#!/usr/bin/env python3
"""
publish.py — One-command video publisher for YouTube + Bilibili

Usage:
  python3 publish.py upload --file video.mp4 --title "My Video" \
      --desc "Description" --tags "AI,trading" --cover thumb.jpg
  python3 publish.py youtube  ...   (YouTube only)
  python3 publish.py bilibili ...   (Bilibili only)
  python3 publish.py bili-login     (First-time Bilibili QR login)
"""

import sys
from pathlib import Path

import click
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

CONFIG_FILE = Path(__file__).parent / "config.yaml"
LOCAL_CONFIG = Path(__file__).parent / "config.local.yaml"


def load_config() -> dict:
    config = {}
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            config = yaml.safe_load(f) or {}
    if LOCAL_CONFIG.exists():
        with open(LOCAL_CONFIG) as f:
            local = yaml.safe_load(f) or {}
        # Deep merge
        for section, values in local.items():
            if section in config and isinstance(config[section], dict):
                config[section].update(values)
            else:
                config[section] = values
    return config


def parse_tags(tags_str: str) -> list:
    if not tags_str:
        return []
    return [t.strip() for t in tags_str.split(",") if t.strip()]


@click.group()
def cli():
    """Video Publisher: Upload to YouTube and Bilibili simultaneously."""
    pass


@cli.command()
def bili_login():
    """First-time login: scan QR code to authenticate with Bilibili."""
    from bilibili_uploader import login
    cfg = load_config()
    cookies_file = cfg.get("bilibili", {}).get("cookies_file", "bili_cookies.json")
    login(cookies_file)


@cli.command()
@click.option("--file", "-f", required=True, help="Path to video file")
@click.option("--title", "-t", required=True, help="Video title")
@click.option("--desc", "-d", default="", help="Video description")
@click.option("--tags", default="", help="Comma-separated tags")
@click.option("--cover", default=None, help="Thumbnail image path")
@click.option("--privacy", default=None, help="YouTube privacy: public/private/unlisted")
@click.option("--category", default=None, help="YouTube category ID (default: 22)")
@click.option("--tid", default=None, type=int, help="Bilibili tid (default: 21)")
def upload(file, title, desc, tags, cover, privacy, category, tid):
    """Upload video to BOTH YouTube and Bilibili."""
    cfg = load_config()
    yt_cfg = cfg.get("youtube", {})
    bili_cfg = cfg.get("bilibili", {})

    tag_list = parse_tags(tags)

    console.print(Panel(
        f"[bold]Video:[/bold] {file}\n"
        f"[bold]Title:[/bold] {title}\n"
        f"[bold]Tags:[/bold] {', '.join(tag_list) or '(none)'}\n"
        f"[bold]Targets:[/bold] YouTube + Bilibili",
        title="[bold cyan]Publishing Video[/bold cyan]",
        border_style="cyan",
    ))

    results = {}

    # ── YouTube ──────────────────────────────────────────────
    try:
        from youtube_uploader import upload_video as yt_upload
        yt_result = yt_upload(
            video_file=file,
            title=title,
            description=desc,
            tags=tag_list,
            category_id=category or yt_cfg.get("default_category", "22"),
            privacy=privacy or yt_cfg.get("default_privacy", "public"),
            language=yt_cfg.get("default_language", "zh-CN"),
            thumbnail=cover,
            client_secrets_file=yt_cfg.get("client_secrets_file", "client_secrets.json"),
            token_file=yt_cfg.get("token_file", "youtube_token.json"),
        )
        results["youtube"] = yt_result
    except Exception as e:
        console.print(f"[red]YouTube upload failed: {e}[/red]")
        results["youtube"] = {"error": str(e)}

    # ── Bilibili ─────────────────────────────────────────────
    try:
        from bilibili_uploader import upload_video as bili_upload
        bili_result = bili_upload(
            video_file=file,
            title=title,
            description=desc,
            tags=tag_list,
            tid=tid or bili_cfg.get("default_tid", 21),
            cover=cover,
            source=bili_cfg.get("default_source", ""),
            cookies_file=bili_cfg.get("cookies_file", "bili_cookies.json"),
        )
        results["bilibili"] = bili_result
    except Exception as e:
        console.print(f"[red]Bilibili upload failed: {e}[/red]")
        results["bilibili"] = {"error": str(e)}

    # ── Summary ───────────────────────────────────────────────
    table = Table(title="Upload Results", border_style="green")
    table.add_column("Platform", style="bold")
    table.add_column("Status")
    table.add_column("Link")

    for platform, result in results.items():
        if "error" in result:
            table.add_row(platform, "[red]FAILED[/red]", result["error"][:60])
        elif platform == "youtube":
            table.add_row(platform, "[green]✓ Done[/green]", result.get("url", ""))
        else:
            table.add_row(platform, "[green]✓ Done[/green]", "Under review (check Studio)")

    console.print(table)


@cli.command()
@click.option("--file", "-f", required=True, help="Path to video file")
@click.option("--title", "-t", required=True, help="Video title")
@click.option("--desc", "-d", default="", help="Video description")
@click.option("--tags", default="", help="Comma-separated tags")
@click.option("--cover", default=None, help="Thumbnail image path")
@click.option("--privacy", default=None, help="public/private/unlisted")
@click.option("--category", default=None, help="Category ID")
def youtube(file, title, desc, tags, cover, privacy, category):
    """Upload video to YouTube only."""
    cfg = load_config()
    yt_cfg = cfg.get("youtube", {})
    from youtube_uploader import upload_video as yt_upload
    yt_upload(
        video_file=file,
        title=title,
        description=desc,
        tags=parse_tags(tags),
        category_id=category or yt_cfg.get("default_category", "22"),
        privacy=privacy or yt_cfg.get("default_privacy", "public"),
        language=yt_cfg.get("default_language", "zh-CN"),
        thumbnail=cover,
        client_secrets_file=yt_cfg.get("client_secrets_file", "client_secrets.json"),
        token_file=yt_cfg.get("token_file", "youtube_token.json"),
    )


@cli.command()
@click.option("--file", "-f", required=True, help="Path to video file")
@click.option("--title", "-t", required=True, help="Video title")
@click.option("--desc", "-d", default="", help="Video description")
@click.option("--tags", default="", help="Comma-separated tags")
@click.option("--cover", default=None, help="Cover image path")
@click.option("--tid", default=None, type=int, help="分区 tid (default: 21)")
def bilibili(file, title, desc, tags, cover, tid):
    """Upload video to Bilibili only."""
    cfg = load_config()
    bili_cfg = cfg.get("bilibili", {})
    from bilibili_uploader import upload_video as bili_upload
    bili_upload(
        video_file=file,
        title=title,
        description=desc,
        tags=parse_tags(tags),
        tid=tid or bili_cfg.get("default_tid", 21),
        cover=cover,
        cookies_file=bili_cfg.get("cookies_file", "bili_cookies.json"),
    )


if __name__ == "__main__":
    cli()
