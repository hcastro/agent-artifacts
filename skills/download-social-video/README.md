# download-social-video

This skill helps your agent save a video from Instagram, TikTok, X, or any other site that yt-dlp supports as an MP4 file that plays in QuickTime and on iPhone. It can also shrink the file to fit under a size you choose, so you can send it in a chat app or by email.

The skill produces a file to keep or share. It doesn't watch, transcribe, or analyze the video.

## Before you begin

To use the skill, you need the following:

- An agent that can run shell commands with network access.
- `bash`, [`yt-dlp`](https://github.com/yt-dlp/yt-dlp), and [FFmpeg](https://ffmpeg.org/) (`ffmpeg` and `ffprobe`). On macOS, run `brew install yt-dlp ffmpeg`.
- Write access to wherever yt-dlp is installed. When a download fails, the script upgrades yt-dlp through Homebrew, pipx, or `yt-dlp -U` and tries again.
- Optional: A signed-in browser, for private posts. The agent asks before it reads your browser cookies. On macOS, Safari cookies need Full Disk Access for the terminal.

## Install the skill

Follow [Install a skill](../../README.md#install-a-skill) in the repository README, selecting `download-social-video`.

## Use the skill

Share a link and ask for the video. The following requests trigger the skill:

- "Download this reel: https://www.instagram.com/reel/POST_CODE/"
- "Save this TikTok as an mp4."
- "This video won't open in QuickTime. Fix it."
- "Grab the video from this tweet and keep it under 25 MB so I can text it."

To read, transcribe, or compare what social posts say or show, use [`research-social-video`](../research-social-video) instead.

## How it works

The agent runs `scripts/fetch.sh` with the link. The script saves `~/Downloads/<site>-<id>.mp4` by default and prints the path, codecs, resolution, length, size, and what it did. The following figure shows the path a link takes through the script:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/01-fetch-path-dark.svg">
  <img src="assets/01-fetch-path.svg" alt="A flow in four numbered steps. Step 1 cleans the link: an Instagram share link has its ?igsh= tracking query struck out. Step 2 downloads with yt-dlp. If the download fails, the script upgrades yt-dlp through Homebrew, pipx, or yt-dlp -U and retries once, because a stale extractor looks like a login error. If the retry also fails, the script exits with code 3, and the agent asks before using browser cookies. Step 3 probes the codecs and duration with ffprobe. Step 4 picks one of three paths. H.264 or HEVC video under any size cap is copied with no quality loss. With --max-mb set, the video is two-pass encoded at a bitrate computed from the cap, and a cap that leaves under 300 kbps exits with code 6. Other video, such as VP9 or AV1, with no cap is re-encoded with libx264 at CRF 22. All three paths save the same MP4 in Downloads. AAC and MP3 audio are copied, and Opus and other audio become AAC at 160k.">
</picture>

A re-encode can make the file larger than the download, because H.264 needs more bits than VP9 for the same picture. When you want to share the file, ask for a size cap. The following figure shows the difference:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/02-reencode-size-dark.svg">
  <img src="assets/02-reencode-size.svg" alt="A bar chart of file sizes in megabytes. The VP9 download of one Instagram reel is 85 MB. The same reel re-encoded to H.264 at CRF 18 is 258 MB, 3.0 times larger, at the top of a shaded band that marks the 2 to 3 times more bitrate H.264 needs for the same quality. With --max-mb 25, the two-pass encode lands under 25 MB, because the cap sets the bitrate. A note says about 22 MB per minute, or 3 Mbps, looks clean for 1080 by 1920 phone video, and that sizes are decimal MB, as in Finder.">
</picture>

The script exits with a code that tells the agent what to do next, such as a missing tool, an existing output file, or a size cap too small for the video's length. [`SKILL.md`](SKILL.md) lists each code.

## What's in the folder

The skill folder holds the following files:

- `SKILL.md`: how to run the script, how to pick a size, and what each exit code means.
- `scripts/fetch.sh`: downloads, checks codecs, re-encodes when needed, and prints a summary. Run `scripts/fetch.sh --help` for its options.
- `assets/01-fetch-path.svg` and `assets/01-fetch-path-dark.svg`: the path a link takes through the script, in light and dark.
- `assets/02-reencode-size.svg` and `assets/02-reencode-size-dark.svg`: why a re-encode can grow the file, in light and dark.
