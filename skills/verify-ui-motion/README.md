# verify-ui-motion

This skill makes your agent prove what a UI does over time before it says a bug is reproduced or fixed. The agent records the real interaction, extracts the frames, and measures how much each frame changed from the one before. A freeze, a stutter, or a two-phase slide shows up as still frames inside the motion, with frame numbers the agent cites in its answer.

Use it for animations, transitions, scroll and slide jank, flicker, layout shift, and open and close glitches. It covers Android apps through `adb` and web apps through Playwright.

## Before you begin

To use the skill, you need the following:

- An agent that can run shell commands and read image files.
- `ffmpeg` (with `ffprobe`) and ImageMagick 6 or 7 for the analyzer script. On macOS, run `brew install ffmpeg imagemagick`. On Debian or Ubuntu, run `sudo apt install ffmpeg imagemagick`.
- For Android: Android platform-tools (`adb`) and a device or emulator that `adb devices` lists.
- For the web: Node.js and Playwright. Run `npm install playwright`, then `npx playwright install chromium`. A Playwright MCP server alone isn't enough, because it can't record video.

## Install the skill

Follow [Install a skill](../../README.md#install-a-skill) in the repository README, selecting `verify-ui-motion`.

## Use the skill

Describe the motion problem, or ask the agent to confirm a fix. The following requests trigger the skill:

- "The bottom sheet stutters halfway when it opens on Android. Reproduce it."
- "Did my fix stop the page from jumping when the hero image loads? Check it in the browser."
- "The tab transition feels janky. Record it and tell me where it stalls."

To attach screenshots or video of a change to a pull request, use [`capture-pr-evidence`](../capture-pr-evidence).

## How it works

The agent follows the workflow in [`SKILL.md`](SKILL.md). The following figure shows the loop on a test clip where a sliding box stalls for 0.4 seconds:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/01-record-diff-loop-dark.svg">
  <img src="assets/01-record-diff-loop.svg" alt="Four panels connected by arrows. Panel 1, record the real interaction: a phone with a red REC indicator and a card sliding in, recorded on Android with screenrecord and input tap in one adb shell session, or on the web with Playwright recordVideo. Panel 2, extract frames at a constant rate: frames f_0027, f_0028 and f_0029 show a blue box that moves and then stops, then 11 more still frames, then f_0041 where it moves again. A gap in the recording becomes repeated frames, so a stall shows. Panel 3, diff each frame against the one before: the change from 27 to 28 is 62.5, from 28 to 29 it is 0.0 and stays 0.0 through frame 40, and from 40 to 41 it is 62.2. Panel 4, read the frames, then claim: the analyzer prints a motion window of frames 15 to 60 and a still run at frames 29 to 40, 0.93 to 1.30 seconds, flagged as a possible freeze. A contact sheet outlines the still frames in red. The claim reads: freeze reproduced at frames 29 to 40, 0.4 seconds. An arrow loops back to panel 1: for a fix, record the same repro against the new code.">
</picture>

1. **Record.** The agent drives the exact repro the user described and records it. On Android it starts `screenrecord` and sends the taps in the same `adb shell` session, because taps sent from the host during a recording produce an empty file. On the web it writes a short Playwright script with the `recordVideo` option.
1. **Extract.** [`scripts/analyze_recording.sh`](scripts/analyze_recording.sh) samples the video at a constant frame rate. Android writes a frame only when the screen changes, so resampling turns a stall into repeated frames that the next step can see.
1. **Diff.** The script compares each frame with the one before it and prints the change per frame. It marks the motion window and lists every run of still frames inside it, with frame numbers and times.
1. **Read and claim.** The agent reads a contact sheet of the frames to see what moved, and reads element positions from the UI for any claim about direction. Then it states the result and cites the frames. To confirm a fix, it records the same repro against the new code and compares the two.

The per-frame change has a shape for each kind of problem. The following figure shows the script's output on three test clips of the same slide:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/02-change-signatures-dark.svg">
  <img src="assets/02-change-signatures.svg" alt="Three bar charts of the change from the previous frame, for frames 12 to 64 of a 30 fps clip, each with a dashed threshold line at 15% of the peak. Smooth: the bars rise and fall in one continuous hump across the motion window, frames 15 to 48, and the script reports that motion looks continuous. Stutter: the same hump has two gaps of two still frames each, at frames 26 to 27 and 38 to 39, marked in red, and the script reports 4 still frames in 2 runs. Freeze: the hump splits into two halves around a 12-frame still run at frames 29 to 40, and the script reports 12 still frames in 1 run.">
</picture>

A still run of two or three frames is a stutter. A long one between two stretches of motion is a freeze or a two-phase glitch. One spike between zeros means the recorder was too slow to catch the motion.

## Run the analyzer yourself

The script works on any video that `ffmpeg` reads, including `.mp4`, `.webm`, and `.mov`:

```bash
scripts/analyze_recording.sh recording.mp4 --diff
scripts/analyze_recording.sh recording.mp4 --sheet
scripts/analyze_recording.sh recording.mp4 --diff --window 40-90
```

Frames go to a `frames/` folder next to the video. `--sheet` writes `frames/sheet.png`. `--window` limits the summary to one action when the clip holds several. For every option, run the script with `--help`.

## What's in the folder

The skill folder holds the following files:

- `SKILL.md`: the workflow, how to read the analyzer's output, and the gotchas.
- `references/native-android-adb.md`: recording, driving, and reading state on Android, plus `gfxinfo` and `atrace` for frame timing and CPU load.
- `references/web-playwright.md`: a `recordVideo` script, reading geometry from the DOM, traces, and what the Playwright MCP server can and can't do.
- `scripts/analyze_recording.sh`: extracts frames, measures change per frame, flags still runs, and builds a contact sheet.
- `assets/01-record-diff-loop.svg` and `assets/01-record-diff-loop-dark.svg`: the loop figure, in light and dark.
- `assets/02-change-signatures.svg` and `assets/02-change-signatures-dark.svg`: the per-frame change figure, in light and dark.
