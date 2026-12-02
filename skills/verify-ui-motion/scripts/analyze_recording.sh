#!/usr/bin/env bash
# Extract frames from a UI recording and report how much each frame changed from the
# one before it. The output locates the motion window, lists any still runs inside it
# (a freeze or stutter), and gives frame numbers and times so a claim can cite them.
#
# Works on any video ffmpeg reads: Android `screenrecord` .mp4, Playwright .webm,
# QuickTime .mov. Requires ffmpeg (with ffprobe) and ImageMagick 6 or 7.
#
# Usage:
#   analyze_recording.sh <video> [--diff] [--sheet] [--window A-B] [--fps N] [--scale W] [--out DIR]
#
#   --diff         Per-frame change and a summary. The default when neither flag is given.
#   --sheet        Contact sheet (one image of all frames) to read the sequence by eye.
#   --window A-B   Limit the diff summary and the sheet to frames A..B (1-based).
#   --fps N        Sample rate. Default: the stream's nominal rate (r_frame_rate).
#   --scale W      Frame width in px (default 200).
#   --out DIR      Frame folder (default: <video-dir>/frames). Old f_*.png files there are deleted.
#
# Change values are the mean absolute pixel difference in units of 0.01% of full scale,
# so they mean the same thing under 8-bit and 16-bit ImageMagick builds.

# No `set -e` or `pipefail`: `compare` exits 1 whenever two frames differ, which is the
# normal case here. Errors that matter are checked explicitly.
set -u

usage() { sed -n '9,17p' "$0" | sed 's/^# \{0,1\}//'; }
die() { echo "analyze_recording.sh: $*" >&2; exit 2; }

case "${1:-}" in -h|--help) usage; exit 0;; esac
VIDEO="${1:-}"; [ $# -gt 0 ] && shift
[ -n "$VIDEO" ] || { usage >&2; exit 2; }
[ -f "$VIDEO" ] || die "no such file: $VIDEO"

OUT=""; SCALE=200; FPS=""; DO_DIFF=0; DO_SHEET=0; WIN_A=""; WIN_B=""; RATE=""
while [ $# -gt 0 ]; do case "$1" in
  --out) [ $# -ge 2 ] || die "--out needs a value"; OUT="$2"; shift 2;;
  --scale) [ $# -ge 2 ] || die "--scale needs a value"; SCALE="$2"; shift 2;;
  --fps) [ $# -ge 2 ] || die "--fps needs a value"; FPS="$2"; shift 2;;
  --diff) DO_DIFF=1; shift;;
  --sheet) DO_SHEET=1; shift;;
  --window)
    [ $# -ge 2 ] || die "--window needs A-B"
    [[ "$2" =~ ^[0-9]+-[0-9]+$ ]] || die "--window must look like 40-90, got: $2"
    WIN_A="${2%%-*}"; WIN_B="${2##*-}"; shift 2
    [ "$WIN_A" -le "$WIN_B" ] || die "--window start is after its end: $WIN_A-$WIN_B";;
  -h|--help) usage; exit 0;;
  *) die "unknown argument: $1 (see --help)";;
esac; done
[ "$DO_DIFF" = 0 ] && [ "$DO_SHEET" = 0 ] && DO_DIFF=1

command -v ffmpeg >/dev/null 2>&1 && command -v ffprobe >/dev/null 2>&1 \
  || die "ffmpeg and ffprobe are required (macOS: brew install ffmpeg, Debian/Ubuntu: apt install ffmpeg)"
if command -v magick >/dev/null 2>&1; then CMP="magick compare"; MON="magick montage"
elif command -v compare >/dev/null 2>&1 && command -v montage >/dev/null 2>&1; then CMP="compare"; MON="montage"
else die "ImageMagick is required (macOS: brew install imagemagick, Debian/Ubuntu: apt install imagemagick)"; fi

# Sample at a constant rate. Android screenrecord writes a frame only when the screen
# changes, so a stall leaves a timestamp gap instead of repeated frames. The fps filter
# fills that gap with copies of the last frame, which show up as still frames. Without
# it, ffmpeg's image output re-times the stream and can merge several real frames into
# one large jump. The nominal rate is the most frames the recorder would have written,
# so sampling at it adds no copies during real motion.
if [ -z "$FPS" ]; then
  RATE=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of default=nw=1:nk=1 "$VIDEO" 2>/dev/null | head -1)
  # 240 fps is above any phone or browser recorder, so a larger value is a bogus time base.
  FPS=$(awk -v r="$RATE" 'BEGIN{split(r,p,"/"); f=(p[2]>0)?p[1]/p[2]:p[1]; if(f>=1&&f<=240) printf "%g", f}')
  [ -n "$FPS" ] || die "can't read a usable frame rate (got '${RATE:-none}'). Pass --fps, for example --fps 30"
fi
[[ "$FPS" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "--fps must be a number, got: $FPS"
AVG=$(ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of default=nw=1:nk=1 "$VIDEO" 2>/dev/null | head -1)

[ -n "$OUT" ] || OUT="$(dirname "$VIDEO")/frames"
mkdir -p "$OUT" || die "can't create $OUT"
rm -f "$OUT"/f_*.png "$OUT"/.diffs
ffmpeg -loglevel error -i "$VIDEO" -vf "fps=${FPS},scale=${SCALE}:-1" "$OUT/f_%04d.png" \
  || die "ffmpeg could not decode $VIDEO"
N=$(find "$OUT" -maxdepth 1 -name 'f_*.png' | wc -l | tr -d ' ')
[ "$N" -gt 1 ] || die "only $N frame(s) extracted from $VIDEO, nothing to compare"
DUR=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$VIDEO" 2>/dev/null)
echo "frames: $N   duration: ${DUR:-?}s   sampled at ${FPS} fps"
# A 2% gap between the sampling rate and the average rate is beyond rounding, so the
# recorder skipped frames somewhere (normal for screenrecord on a static screen).
awk -v f="$FPS" -v a="$AVG" 'BEGIN{ split(a,q,"/"); if (q[2]>0) { fa=q[1]/q[2]
  if (fa < f*0.98) printf "variable frame rate (average %.1f fps): gaps are filled with still frames\n", fa } }'

in_window() { [ -z "$WIN_A" ] || { [ "$1" -ge "$WIN_A" ] && [ "$1" -le "$WIN_B" ]; }; }

if [ "$DO_DIFF" = 1 ]; then
  echo "=== change from the previous frame (frame:value) ==="
  prev=""; i=0; line=""
  : > "$OUT/.diffs"
  for f in "$OUT"/f_*.png; do
    i=$((i+1))
    if [ -n "$prev" ] && in_window "$i"; then
      # compare prints "ABS (NORMALIZED)". Take the normalized value, scaled to 0.01% units.
      d=$($CMP -metric MAE "$prev" "$f" null: 2>&1 | sed -n 's/.*(\([0-9.e+-]*\)).*/\1/p' | head -1)
      [ -n "$d" ] || die "ImageMagick compare gave no metric for $f"
      v=$(awk -v x="$d" 'BEGIN{printf "%.1f", x*10000}')
      echo "$i:$v" >> "$OUT/.diffs"; line="$line $i:$v"
    fi
    prev="$f"
  done
  [ -s "$OUT/.diffs" ] || die "no frames inside --window $WIN_A-$WIN_B (the clip has $N)"
  echo "${line# }"
  echo "--- summary ---"
  awk -F: -v fps="$FPS" '
    { k[NR]=$1; v[NR]=$2+0; if (v[NR]>max) { max=v[NR]; maxi=$1 } }
    END {
      # Motion threshold: 15% of the peak, so slow easing at the ends of a transition
      # still counts as motion. The floor of 1 (0.01% of full scale) sits above codec
      # noise on a static screen, so a recording with no motion reports none.
      th = max*0.15; if (th < 1) th = 1
      # A still frame inside motion changes less than a fifth of the threshold.
      still = th*0.2
      ms=0; me=0
      for (j=1; j<=NR; j++) if (v[j] > th) { if (!ms) ms=j; me=j }
      if (!ms) { printf "no motion: every frame changed by %.1f or less\n", max; exit }
      printf "peak %.1f at frame %d; motion window frames %d-%d (%.2fs-%.2fs, threshold %.1f)\n", \
        max, maxi, k[ms], k[me], (k[ms]-1)/fps, (k[me]-1)/fps, th
      runs=0; total=0; rs=0
      for (j=ms; j<=me+1; j++) {
        if (j<=me && v[j] < still) { if (!rs) rs=j; continue }
        if (rs) {
          n=j-rs; total+=n; runs++
          printf "  still run: frames %d-%d (%d frames, %.2fs-%.2fs)\n", k[rs], k[j-1], n, (k[rs]-1)/fps, (k[j-1]-1)/fps
          rs=0
        }
      }
      # One isolated still frame can be an encoder duplicate, so a verdict takes two.
      if (total >= 2) printf "POSSIBLE FREEZE OR STUTTER: %d still frames in %d run(s) inside the motion window\n", total, runs
      else print "motion looks continuous: no still run inside the motion window"
    }' "$OUT/.diffs"
fi

if [ "$DO_SHEET" = 1 ]; then
  SHEET="$OUT/sheet.png"
  sel=(); i=0
  for f in "$OUT"/f_*.png; do i=$((i+1)); in_window "$i" && sel+=("$f"); done
  [ "${#sel[@]}" -gt 0 ] || die "no frames inside --window $WIN_A-$WIN_B (the clip has $N)"
  # 12 columns keep a whole 3 to 5 second clip on one readable sheet. A window is
  # usually a few dozen frames, so 10 columns leave each frame larger.
  if [ -n "$WIN_A" ]; then cols=10; else cols=12; fi
  # Builds without Freetype print font warnings even though the sheet has no labels.
  # Keep stderr quiet unless montage fails.
  if ! err=$($MON "${sel[@]}" -tile "${cols}x" -geometry +2+2 -background black "$SHEET" 2>&1); then
    die "ImageMagick montage failed to build $SHEET: $err"
  fi
  echo "contact sheet: $SHEET (frames run left to right, top to bottom)"
fi
