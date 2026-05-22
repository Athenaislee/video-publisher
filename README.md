# Video Publisher

One-command video uploader for **YouTube + Bilibili (B站)** — runs as a CLI script and as a Claude Code Skill.

## Quick Start

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Set up Bilibili (scan QR)
python3 publish.py bili-login

# 3. Place YouTube client_secrets.json here (see Setup below)

# 4. Publish!
python3 publish.py upload \
  --file video.mp4 \
  --title "My Video Title" \
  --desc "Video description" \
  --tags "AI,trading,quant" \
  --cover thumbnail.jpg
```

## Setup

### YouTube (one-time)
1. [Google Cloud Console](https://console.cloud.google.com) → Enable **YouTube Data API v3**
2. Create **OAuth 2.0 Client ID** (Desktop App type)
3. Download JSON → rename to `client_secrets.json` → place in this folder
4. First run opens browser for OAuth consent → auto-saves `youtube_token.json`

### Bilibili (one-time)
```bash
python3 publish.py bili-login
# Scan the QR code → saves bili_cookies.json
```

## Commands

| Command | Description |
|---------|-------------|
| `publish.py upload` | Upload to YouTube **and** Bilibili |
| `publish.py youtube` | YouTube only |
| `publish.py bilibili` | Bilibili only |
| `publish.py bili-login` | Bilibili QR code login |

### All options
```
--file    / -f   Video file path (required)
--title   / -t   Video title (required)
--desc    / -d   Description
--tags           Comma-separated tags
--cover          Thumbnail/cover image
--privacy        YouTube: public / private / unlisted (default: public)
--category       YouTube category ID (default: 22 = People & Blogs)
--tid            Bilibili 分区 ID (default: 21 = 日常)
```

## Config

Copy `config.yaml` → `config.local.yaml` and customize:
```yaml
youtube:
  default_privacy: "public"
  default_category: "28"   # Science & Tech

bilibili:
  default_tid: 188   # 科学科普
```

`config.local.yaml` is gitignored — safe for personal defaults.

## Claude Code Skill

Import the skill into your Claude Code setup:
```bash
cp skills/publish-video.md ~/.claude/skills/publish-video.md
```

Then in Claude Code: `/publish` or just say "publish my video to YouTube and B站"

## File Structure

```
video-publisher/
├── publish.py            # Main CLI entry point
├── youtube_uploader.py   # YouTube Data API v3 uploader
├── bilibili_uploader.py  # Bilibili uploader via biliup
├── config.yaml           # Default config
├── config.local.yaml     # Your personal config (gitignored)
├── client_secrets.json   # YouTube OAuth (gitignored)
├── youtube_token.json    # YouTube token (gitignored)
├── bili_cookies.json     # Bilibili session (gitignored)
├── requirements.txt
└── skills/
    └── publish-video.md  # Claude Code Skill definition
```

## Security

Credential files are gitignored. Never commit:
- `client_secrets.json`
- `youtube_token.json`
- `bili_cookies.json`
- `config.local.yaml`
