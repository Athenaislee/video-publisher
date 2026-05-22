"""YouTube uploader via YouTube Data API v3 with OAuth2."""

import os
import pickle
import time
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

console = Console()

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
API_SERVICE_NAME = "youtube"
API_VERSION = "v3"
RETRIABLE_STATUS_CODES = [500, 502, 503, 504]
MAX_RETRIES = 10


def get_authenticated_service(client_secrets_file: str, token_file: str):
    creds = None
    token_path = Path(token_file)

    if token_path.exists():
        with open(token_path, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as f:
            pickle.dump(creds, f)

    return build(API_SERVICE_NAME, API_VERSION, credentials=creds)


def upload_video(
    video_file: str,
    title: str,
    description: str = "",
    tags: list = None,
    category_id: str = "22",
    privacy: str = "public",
    language: str = "zh-CN",
    thumbnail: str = None,
    client_secrets_file: str = "client_secrets.json",
    token_file: str = "youtube_token.json",
) -> dict:
    """Upload a video to YouTube. Returns video info dict with id and url."""

    if not Path(video_file).exists():
        raise FileNotFoundError(f"Video file not found: {video_file}")
    if not Path(client_secrets_file).exists():
        raise FileNotFoundError(
            f"client_secrets.json not found: {client_secrets_file}\n"
            "Download from Google Cloud Console → APIs & Services → Credentials"
        )

    console.print(f"[cyan]Authenticating with YouTube...[/cyan]")
    youtube = get_authenticated_service(client_secrets_file, token_file)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categoryId": category_id,
            "defaultLanguage": language,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_file, chunksize=10 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    console.print(f"[cyan]Uploading: [bold]{title}[/bold][/cyan]")
    video_id = None

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Uploading to YouTube", total=100)
        retry = 0
        response = None

        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    pct = int(status.progress() * 100)
                    progress.update(task, completed=pct)
            except HttpError as e:
                if e.resp.status in RETRIABLE_STATUS_CODES:
                    retry += 1
                    if retry > MAX_RETRIES:
                        raise
                    wait = 2 ** retry
                    console.print(f"[yellow]Retrying in {wait}s (attempt {retry}/{MAX_RETRIES})[/yellow]")
                    time.sleep(wait)
                else:
                    raise
        progress.update(task, completed=100)

    video_id = response["id"]
    url = f"https://www.youtube.com/watch?v={video_id}"
    console.print(f"[green]✓ YouTube upload complete![/green]")
    console.print(f"  URL: [link={url}]{url}[/link]")

    if thumbnail and Path(thumbnail).exists():
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail),
            ).execute()
            console.print(f"[green]✓ Thumbnail set[/green]")
        except HttpError as e:
            console.print(f"[yellow]Thumbnail upload failed: {e}[/yellow]")

    return {"id": video_id, "url": url, "title": title}
