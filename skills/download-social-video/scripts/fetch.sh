#!/usr/bin/env bash
# Download a social video as an MP4 that QuickTime plays: H.264 video, AAC
# audio, optionally two-pass encoded to fit under a size cap.
set -euo pipefail

# printf rather than a heredoc: bash writes heredocs to a temp file, which a
# locked-down sandbox can refuse, and the usage path must still work there.
usage() {
  printf '%s\n' \
    'Usage: fetch.sh <url> [options]' \
    '' \
    '  --out-dir DIR              Destination folder (default: ~/Downloads)' \
    '  --name NAME                Output name without .mp4 (default: <site>-<id>)' \
    '  --max-mb N                 Two-pass encode to fit under N MB (1 MB = 1,000,000 bytes)' \
    '  --cookies-from-browser B   Hand browser cookies to yt-dlp (chrome, safari, firefox, ...)' \
    '  --force                    Overwrite an existing output file' \
    '' \
    'Exit codes: 1 ffmpeg or ffprobe failed, 2 usage, 3 download failed,' \
    '4 missing tool, 5 output exists, 6 size cap too small for the video length.'
}

url="" out_dir="$HOME/Downloads" name="" max_mb="" cookies="" force=0
need_value() {
  [ $# -ge 2 ] && [ -n "$2" ] || { echo "$1 needs a value" >&2; usage >&2; exit 2; }
}
while [ $# -gt 0 ]; do
  case "$1" in
    --out-dir|--name|--max-mb|--cookies-from-browser) need_value "$@" ;;
  esac
  case "$1" in
    --out-dir) out_dir="$2"; shift 2 ;;
    --name) name="$2"; shift 2 ;;
    --max-mb) max_mb="$2"; shift 2 ;;
    --cookies-from-browser) cookies="$2"; shift 2 ;;
    --force) force=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
    *) url="$1"; shift ;;
  esac
done
[ -n "$url" ] || { usage >&2; exit 2; }
if [ -n "$max_mb" ] && ! awk -v m="$max_mb" 'BEGIN { exit !(m ~ /^[0-9]*\.?[0-9]+$/ && m > 0) }'; then
  echo "--max-mb takes a positive number, such as 25 or 9.5" >&2
  exit 2
fi

for bin in yt-dlp ffmpeg ffprobe; do
  command -v "$bin" >/dev/null || { echo "missing $bin; install with: brew install yt-dlp ffmpeg" >&2; exit 4; }
done

# Share links carry tracking params (?igsh=, ?stkn=, ?s=) the download doesn't need.
case "$url" in
  *instagram.com/*|*tiktok.com/*|*://x.com/*|*twitter.com/*) url="${url%%\?*}" ;;
esac

work="$(mktemp -d "${TMPDIR:-/tmp}/download-social-video.XXXXXX")"
trap 'rm -rf "$work"' EXIT

download() {
  local args=(--no-update --no-playlist -f 'bv*+ba/b' --merge-output-format mp4
    -o "$work/%(extractor_key)s-%(id)s.%(ext)s" --print after_move:filepath)
  if [ -n "$cookies" ]; then args+=(--cookies-from-browser "$cookies"); fi
  yt-dlp "${args[@]}" "$url" 2>"$work/yt-dlp.err"
}

upgrade_ytdlp() {
  local before
  before="$(yt-dlp --version)"
  if command -v brew >/dev/null && brew list --versions yt-dlp >/dev/null 2>&1; then
    brew upgrade yt-dlp >&2 || true
  elif command -v pipx >/dev/null && pipx list --short 2>/dev/null | grep -q '^yt-dlp '; then
    pipx upgrade yt-dlp >&2 || true
  else
    yt-dlp -U >&2 || true
  fi
  echo "yt-dlp $before -> $(yt-dlp --version)" >&2
}

# A stale yt-dlp shows up as "login required" on Instagram, so upgrade before
# treating the error as a real login wall.
if ! src="$(download)"; then
  echo "yt-dlp failed; upgrading it and retrying once" >&2
  upgrade_ytdlp
  if ! src="$(download)"; then
    tail -5 "$work/yt-dlp.err" >&2
    if grep -qiE 'login|cookies|rate-limit' "$work/yt-dlp.err"; then
      echo "still blocked after upgrade; --cookies-from-browser is the next step" >&2
    fi
    exit 3
  fi
fi

count="$(printf '%s\n' "$src" | grep -c .)"
src="$(printf '%s\n' "$src" | sed -n 1p)"
[ -f "$src" ] || { echo "yt-dlp reported no file" >&2; exit 3; }
if [ "$count" -gt 1 ]; then echo "post has $count videos; keeping the first" >&2; fi

if [ -z "$name" ]; then
  base="$(basename "$src")"
  base="${base%.*}"
  site="$(printf '%s' "${base%%-*}" | tr '[:upper:]' '[:lower:]')"
  name="$site-${base#*-}"
fi
dest="$out_dir/$name.mp4"
if [ -e "$dest" ] && [ "$force" -eq 0 ]; then
  echo "$dest already exists; pass --force to overwrite" >&2
  exit 5
fi

stream() { ffprobe -v error -select_streams "$1" -show_entries "stream=$2" -of csv=p=0 "$src" | sed -n 1p; }
vcodec="$(stream v:0 codec_name)"
acodec="$(stream a:0 codec_name)"
abr="$(stream a:0 bit_rate)"
duration="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$src")"
size="$(wc -c <"$src" | tr -d ' ')"

# QuickTime rejects Opus, Vorbis, and other non-MP4-native audio. akbps is the
# audio bitrate the size-cap math subtracts: the probed rate for copied audio
# (128k, a typical AAC rate, when the probe has none), or the 160k AAC target
# used for converted audio.
case "$acodec" in
  aac|mp3)
    aargs=(-c:a copy)
    case "$abr" in ''|*[!0-9]*) akbps=128 ;; *) akbps=$((abr / 1000)) ;; esac ;;
  '') aargs=(-an); akbps=0 ;;
  *) aargs=(-c:a aac -b:a 160k); akbps=160 ;;
esac

over_cap=0
if [ -n "$max_mb" ]; then
  over_cap="$(awk -v s="$size" -v m="$max_mb" 'BEGIN { print (s > m * 1000000) ? 1 : 0 }')"
fi

common=(-hide_banner -loglevel error -y -i "$src" -map 0:v:0 -map '0:a:0?')
# yuv420p needs even width and height, hence the scale. preset slow spends
# encode time for a smaller file at the same quality.
x264=(-c:v libx264 -preset slow -pix_fmt yuv420p -vf 'scale=trunc(iw/2)*2:trunc(ih/2)*2' -tag:v avc1)

if { [ "$vcodec" = h264 ] || [ "$vcodec" = hevc ]; } && [ "$over_cap" -eq 0 ]; then
  # QuickTime only plays HEVC tagged hvc1, not hev1.
  tag=avc1
  if [ "$vcodec" = hevc ]; then tag=hvc1; fi
  ffmpeg "${common[@]}" -c:v copy -tag:v "$tag" "${aargs[@]}" -movflags +faststart "$work/out.mp4"
  action="kept $vcodec video as-is"
elif [ -n "$max_mb" ]; then
  case "$duration" in
    ''|N/A) echo "ffprobe found no duration, so --max-mb can't set a bitrate" >&2; exit 1 ;;
  esac
  # 0.97 leaves headroom for MP4 container overhead.
  vkbps="$(awk -v m="$max_mb" -v d="$duration" -v a="$akbps" 'BEGIN { printf "%d", m * 8000 * 0.97 / d - a }')"
  # Below about 300 kbps, H.264 phone video turns to visible blocks.
  if [ "$vkbps" -lt 300 ]; then
    echo "--max-mb $max_mb leaves ${vkbps}k for ${duration}s of video; raise the cap" >&2
    exit 6
  fi
  ffmpeg "${common[@]}" "${x264[@]}" -b:v "${vkbps}k" -pass 1 -passlogfile "$work/pass" -an -f null /dev/null
  ffmpeg "${common[@]}" "${x264[@]}" -b:v "${vkbps}k" -pass 2 -passlogfile "$work/pass" \
    "${aargs[@]}" -movflags +faststart "$work/out.mp4"
  action="re-encoded $vcodec -> h264, two-pass at ${vkbps}k"
else
  # CRF 22 rather than 18: an 85 MB VP9 reel became 258 MB at CRF 18, because
  # H.264 needs two to three times VP9's bitrate for the same quality.
  ffmpeg "${common[@]}" "${x264[@]}" -crf 22 "${aargs[@]}" -movflags +faststart "$work/out.mp4"
  action="re-encoded $vcodec -> h264 at crf 22"
fi

mkdir -p "$out_dir"
mv -f "$work/out.mp4" "$dest"

out() { ffprobe -v error -select_streams "$1" -show_entries "stream=$2" -of csv=p=0:s=x "$dest" | sed -n 1p; }
printf 'saved   %s\n' "$dest"
printf 'video   %s %s\n' "$(out v:0 codec_name)" "$(out v:0 width,height)"
printf 'audio   %s\n' "$(out a:0 codec_name)"
printf 'length  %s\n' "$(awk -v d="$duration" 'BEGIN { r = int(d + 0.5); printf "%d:%02d", r / 60, r % 60 }')"
printf 'size    %s MB\n' "$(awk -v s="$(wc -c <"$dest" | tr -d ' ')" 'BEGIN { printf "%.1f", s / 1000000 }')"
printf 'action  %s\n' "$action"
