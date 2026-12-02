---
name: download-social-video
description: Downloads a video from Instagram (Reels, posts), TikTok, X or Twitter, or any other site yt-dlp supports, and saves it as an MP4 that plays in QuickTime and on iPhone, optionally under a target file size. Use when asked to "download this reel", "save this TikTok", "grab the video from this tweet", "get this as an mp4", or "make it small enough to send", when a downloaded video won't open in QuickTime ("contains some media which isn't compatible"), or when a video file is too big to share. The result is a file for the user to keep or send. Not for watching, transcribing, summarizing, or analyzing what a post says or shows. Use research-social-video for that.
---

# Download social video

Run the bundled script. It downloads, checks codecs, re-encodes only when needed, cleans up its temp files, and prints a summary.

```bash
<this-skill-dir>/scripts/fetch.sh "<url>" [--max-mb N] [--out-dir DIR] [--name NAME] [--cookies-from-browser BROWSER] [--force]
```

It needs `bash`, `yt-dlp`, `ffmpeg` and `ffprobe` (`brew install yt-dlp ffmpeg`). Give it network access. On a failed download it upgrades yt-dlp through Homebrew, pipx or `yt-dlp -U`, so it also needs write access to wherever yt-dlp is installed.

The default output is `~/Downloads/<site>-<id>.mp4`. Report the summary lines to the user: path, codecs, resolution, length, size, and what the script did.

## What the script handles

- **Tracking params.** It strips `?igsh=`, `?stkn=`, `?s=` and the rest of the query from Instagram, TikTok and X links.
- **Stale yt-dlp.** Instagram's extractor breaks every few weeks, and an outdated yt-dlp fails with "login required" or "rate-limit reached." On any download failure the script upgrades yt-dlp and retries once. Don't treat a login error as real until that retry has failed.
- **Codecs.** Instagram usually serves VP9 or AV1, which QuickTime refuses. H.264 and HEVC video are copied. Anything else is re-encoded with libx264. AAC and MP3 audio are copied. Opus and the rest become AAC.
- **Size.** With `--max-mb`, the script computes a bitrate from the duration and runs a two-pass encode. Without it, a re-encode uses CRF 22. A source that is already H.264 or HEVC and under the cap is copied with no quality loss.

## Picking a size

A re-encode can come out much larger than the download, because H.264 needs two to three times VP9's bitrate for the same quality. An 85 MB VP9 reel became 258 MB at CRF 18.

For sharing, offer `--max-mb`. About 22 MB per minute (3 Mbps) looks clean for 1080x1920 phone video. Sizes are decimal MB, which matches Finder.

## When it fails

| Exit | Meaning | Next step |
|------|---------|-----------|
| 1 | ffmpeg or ffprobe failed | Read stderr. A file with no duration can't take `--max-mb`. |
| 2 | Bad arguments | Fix the command from the usage text. |
| 3 | Download failed even after the upgrade | If stderr mentions login or cookies, the post may be private or Instagram is rate-limiting. Ask the user before rerunning with `--cookies-from-browser chrome` (or `safari`, `firefox`), because that reads their signed-in browser session. Safari cookies need Full Disk Access for the terminal. |
| 4 | yt-dlp or ffmpeg missing | `brew install yt-dlp ffmpeg` |
| 5 | Output file already exists | Ask before passing `--force`, or pick a different `--name`. |
| 6 | `--max-mb` too small for the video length | Raise the cap. The floor is about 300 kbps of video. |

A post with several videos keeps the first and prints a warning.
