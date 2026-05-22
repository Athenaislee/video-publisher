# publish-video

Publish a video to YouTube and/or Bilibili in one step.

## When to use

Trigger on: "publish video", "upload to YouTube", "upload to B站", "发布视频", "上传B站", "post video", "/publish"

## Setup (first time only)

Before using, complete these one-time setups:

### YouTube Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com) → Enable **YouTube Data API v3**
2. Create **OAuth 2.0 Client ID** (Desktop App) → Download as `client_secrets.json`
3. Place `client_secrets.json` in the `video-publisher/` directory
4. First upload triggers browser OAuth flow → saves `youtube_token.json` automatically

### Bilibili Setup
```bash
cd ~/AI\ trading\ agent/video-publisher
python3 publish.py bili-login
# Scan QR code in terminal → cookies saved to bili_cookies.json
```

## Commands

### Publish to both platforms
```bash
cd ~/AI\ trading\ agent/video-publisher
python3 publish.py upload \
  --file "/path/to/video.mp4" \
  --title "视频标题" \
  --desc "视频描述" \
  --tags "AI,交易,量化" \
  --cover "/path/to/thumbnail.jpg"
```

### YouTube only
```bash
python3 publish.py youtube \
  --file video.mp4 \
  --title "Title" \
  --privacy public
```

### Bilibili only
```bash
python3 publish.py bilibili \
  --file video.mp4 \
  --title "标题" \
  --tid 21
```

## Parameters

| Flag | Description | Default |
|------|-------------|---------|
| `--file` | Video file path (mp4/mov/avi) | required |
| `--title` | Video title | required |
| `--desc` | Description / 简介 | "" |
| `--tags` | Comma-separated tags | "" |
| `--cover` | Thumbnail image | None |
| `--privacy` | YouTube: public/private/unlisted | public |
| `--category` | YouTube category ID | 22 |
| `--tid` | Bilibili 分区 ID | 21 |

## Bilibili 分区 tid 参考

| tid | 分区 |
|-----|------|
| 21 | 日常 |
| 193 | MV |
| 124 | 社会·美食·旅行 |
| 65 | 网络游戏 |
| 188 | 科学科普 |
| 182 | 影视杂谈 |

## Skill Instructions for Claude

When the user wants to publish a video:

1. **Collect info**: Ask for video file path, title, description, tags, and thumbnail if not provided
2. **Check setup**: Verify `client_secrets.json` and `bili_cookies.json` exist in `~/AI trading agent/video-publisher/`
3. **Run the command**:
   ```bash
   cd ~/AI\ trading\ agent/video-publisher && python3 publish.py upload \
     --file "<video_path>" \
     --title "<title>" \
     --desc "<description>" \
     --tags "<tag1,tag2>" \
     --cover "<thumbnail_path>"
   ```
4. **Report results**: Show YouTube URL and Bilibili status from the output

### If setup is missing
- Missing `client_secrets.json` → guide user through Google Cloud Console steps
- Missing `bili_cookies.json` → run `python3 publish.py bili-login` to scan QR code

### Config customization
Edit `~/AI trading agent/video-publisher/config.local.yaml` to set personal defaults without touching the base config.
