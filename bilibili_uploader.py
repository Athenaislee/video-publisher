"""Bilibili uploader via biliup library."""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

from rich.console import Console

console = Console()

BILIUP_BIN = Path.home() / "Library" / "Python" / "3.9" / "bin" / "biliup"


def _ensure_biliup():
    if not BILIUP_BIN.exists():
        # Try finding biliup in PATH
        import shutil
        found = shutil.which("biliup")
        if found:
            return found
        console.print("[red]biliup not found. Run: pip3 install biliup[/red]")
        sys.exit(1)
    return str(BILIUP_BIN)


def login(cookies_file: str = "bili_cookies.json"):
    """Interactive QR-code login for Bilibili. Saves session cookies."""
    biliup = _ensure_biliup()
    console.print("[cyan]Scanning QR code to log in to Bilibili...[/cyan]")
    result = subprocess.run(
        [biliup, "login"],
        check=True,
        text=True,
    )
    # biliup saves cookies to bili_cookies.json by default
    console.print(f"[green]✓ Bilibili login successful. Cookies saved.[/green]")


def upload_video(
    video_file: str,
    title: str,
    description: str = "",
    tags: list = None,
    tid: int = 21,
    cover: str = None,
    source: str = "",
    cookies_file: str = "bili_cookies.json",
    no_reprint: int = 1,
    dynamic: str = "",
) -> dict:
    """Upload video to Bilibili using biliup CLI. Returns bvid info."""

    if not Path(video_file).exists():
        raise FileNotFoundError(f"Video file not found: {video_file}")

    cookies_path = Path(cookies_file)
    if not cookies_path.exists():
        raise FileNotFoundError(
            f"Bilibili cookies not found: {cookies_file}\n"
            "Run: python3 publish.py bili-login"
        )

    biliup = _ensure_biliup()
    tag_str = ",".join(tags or [])

    cmd = [
        biliup, "upload",
        video_file,
        "--title", title,
        "--desc", description,
        "--tid", str(tid),
        "--tag", tag_str,
        "--no-reprint", str(no_reprint),
    ]

    if cover and Path(cover).exists():
        cmd += ["--cover", cover]
    if source:
        cmd += ["--source", source]
    if dynamic:
        cmd += ["--dynamic", dynamic]
    if cookies_path.exists():
        cmd += ["--cookies", str(cookies_path)]

    console.print(f"[cyan]Uploading to Bilibili: [bold]{title}[/bold][/cyan]")
    console.print(f"  Tags: {tag_str or '(none)'}")

    result = subprocess.run(cmd, capture_output=False, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"biliup failed with exit code {result.returncode}")

    console.print(f"[green]✓ Bilibili upload complete![/green]")
    console.print(f"  [dim]Note: BVID appears in biliup output above. Video is under review.[/dim]")
    return {"title": title, "status": "uploaded"}
