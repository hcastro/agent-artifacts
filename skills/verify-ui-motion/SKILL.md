---
name: verify-ui-motion
description: Verifies UI behavior that moves or depends on timing by recording the real interaction and reading it frame by frame, instead of trusting code, a single screenshot or "it should work". Records Android through `adb screenrecord` and web through Playwright `recordVideo`, then a bundled script finds the motion window and flags freezes and stutters with frame numbers. Use when reproducing or confirming an animation, transition, scroll or slide jank, stutter, freeze, flicker, remount, layout shift or open and close glitch, when the user says the UI "feels janky", "lags", "flickers", "jumps" or "pauses", or before claiming a visual bug is reproduced or fixed. Not for still screenshots of a static result, and not for attaching media to a pull request, which is the capture-pr-evidence skill's job.
---

# Verify UI motion

A screenshot proves that something is on screen. Only a recording proves how it moved and when. For motion and timing, record the real interaction and read the frames. If you can't name the frames that show a behavior, you haven't verified it.

**Done when:** the claim ("reproduced", "fixed" or "still broken") cites frame numbers or times from a recording of the exact repro.

## Workflow

```
- [ ] 1. Take control of the surface and drive the exact repro the user described
- [ ] 2. Record the interaction at the surface's real frame rate, with padding before and after
- [ ] 3. Run scripts/analyze_recording.sh --diff, then --sheet, and Read the sheet
- [ ] 4. Read true geometry for any claim about direction or position
- [ ] 5. Claim, citing frames. For a fix, record the same repro against the old and new code
```

Pick the surface and read its reference before step 1:

- **Android:** [references/native-android-adb.md](references/native-android-adb.md). Record and tap inside one `adb shell` session. Driving taps from the host while `screenrecord` runs gives an empty capture.
- **Web:** [references/web-playwright.md](references/web-playwright.md). Write a short `recordVideo` script. A Playwright MCP server can take screenshots and read the DOM, but it can't record video.

If the frames contradict what you expected, the frames win.

## The analyzer

Run `scripts/analyze_recording.sh <video> [--diff] [--sheet] [--window A-B] [--fps N]` on any recording (`.mp4`, `.webm`, `.mov`). It needs `ffmpeg` (with `ffprobe`) and ImageMagick 6 or 7. It extracts frames into `<video-dir>/frames/` and prints how much each frame changed from the one before it. Run it with `--help` for every option.

`--diff` ends with a summary like this one, from a box that stalls for 0.4 seconds mid-slide:

```
peak 68.1 at frame 44; motion window frames 15-60 (0.47s-1.97s, threshold 10.2)
  still run: frames 29-40 (12 frames, 0.93s-1.30s)
POSSIBLE FREEZE OR STUTTER: 12 still frames in 1 run(s) inside the motion window
```

Read the per-frame values this way:

- **Smooth:** one continuous ramp up and down, no still run inside the motion window.
- **Stutter:** short still runs of two or three frames inside the motion.
- **Freeze or two-phase glitch:** a long still run between two stretches of motion, such as a slide that pauses and then finishes.
- **One huge spike between zeros:** the change fell between two sampled frames. The recorder was too slow. Raise the recorder's rate. Don't pass a `--fps` above it, since repeated frames read as stalls.

The motion window spans the first to the last moving frame. A recording of two actions (open, then back) shows the idle gap between them as a still run. Pass `--window A-B` to analyze one action at a time.

`--sheet` writes `frames/sheet.png`, every frame in one image. Read it to see what moved, which the numbers can't tell you. To inspect one frame, Read `frames/f_NNNN.png`.

## Gotchas

- **Compare like with like.** Record the same repro the same way against the buggy and the fixed code. A new recording against a remembered impression proves nothing.
- **Read geometry, not appearance.** Android `bounds=` from `uiautomator dump` and web `boundingBox()` or computed `transform` say which way a panel came in. A screen underneath at full width means a vertical slide. One clipped to about 70% means a horizontal slide's parallax.
- **Don't time anything with `uiautomator dump`.** It takes about 3.5 seconds. Use it for state and the recording for timing.
- **Slow recorders hide motion.** A mobile MCP server's screen recorder ran at about 10 fps, too coarse for a 300 ms transition. Use `adb screenrecord` (about 30 fps or more) or Playwright video.
- **Debug builds lie about speed.** A React Native Metro dev bundle runs 2 to 4 times slower than a release build. Treat its milliseconds as relative.
- **`window_animation_scale` doesn't slow JavaScript animations.** To slow a React Native JS-stack transition for capture, raise its duration in code for the test. On the web, launch Playwright with `slowMo`.
