# Android: record and verify with adb

`screenrecord` captures real frames, `input` drives the UI, and `uiautomator` and `dumpsys` read true state. Requires Android platform-tools (`adb`) and a device or emulator that `adb devices` lists.

## Target the device and app

```bash
adb devices -l                 # find the serial
D=SERIAL; PKG=APP_PACKAGE      # for example emulator-5554 and com.example.app
adb -s $D shell pidof $PKG     # prints a PID when the app is running
```

## Record the interaction in one shell session

Start `screenrecord` and issue the taps inside the same `adb shell` session. Backgrounding `screenrecord` over adb while tapping from the host races adb's connection handling and produces an empty or 0-byte file. Keep this shape:

```bash
adb -s $D shell 'screenrecord --time-limit 6 --bit-rate 8000000 /sdcard/r.mp4 & \
  REC=$!; sleep 1.2; input tap 360 480; sleep 3.5; wait $REC'
adb -s $D pull /sdcard/r.mp4 ./r.mp4
```

- The first `sleep` lets the recorder start before the tap. The second covers the whole animation plus padding. `--time-limit` must exceed both together.
- `screenrecord` writes a frame only when the screen changes, so the file has a variable frame rate. The analyzer resamples it to a constant rate, which turns a stall into still frames. Don't extract frames with a bare `ffmpeg` command, which merges frames across the gaps.

## Drive the UI

```bash
adb -s $D shell input tap X Y
adb -s $D shell input swipe X1 Y1 X2 Y2 DURATION_MS
adb -s $D shell input keyevent KEYCODE_BACK
```

Take coordinates from `uiautomator dump`, described in the next section. To chain several steps in one recording, put them all inside the quoted shell command above.

## Read true state

```bash
adb -s $D exec-out uiautomator dump /dev/tty 2>/dev/null   # view tree with bounds
```

Search the output for a node's `bounds="[x1,y1][x2,y2]"`. The settled bounds of the screen underneath a transition give the animation type without watching it. On a 720-wide screen, a screen behind a card at full width 720 means the card slid up from the bottom. The same screen clipped to about 504 (720 × 0.7) means a horizontal slide with parallax.

The dump takes about 3.5 seconds. Use it for state, never for timing.

## Analyze the recording

```bash
scripts/analyze_recording.sh ./r.mp4 --diff
scripts/analyze_recording.sh ./r.mp4 --sheet
```

## Frame-level jank numbers (optional)

```bash
adb -s $D shell dumpsys gfxinfo $PKG reset   # before the interaction
# ...run the interaction...
adb -s $D shell dumpsys gfxinfo $PKG         # janky frames %, 90th/95th/99th percentile, missed vsync
```

## CPU-bound or waiting (optional)

When a delay feels long, a system trace shows whether the app's threads are busy or idle during it. Use the same one-session shape:

```bash
adb -s $D shell 'atrace -t 6 -b 32000 sched freq idle > /data/local/tmp/t.txt & \
  ATP=$!; sleep 1.2; input tap 216 1515; sleep 4; wait $ATP'
adb -s $D pull /data/local/tmp/t.txt ./t.txt
```

Sum each thread's running time across the delay from the `sched_switch` lines. In React Native the JS thread is `mqt_v_js` under the New Architecture and `mqt_js` otherwise. The UI thread carries the app's process name. A thread pegged near 100% means the delay is render or compute work. A mostly idle one means the app waits on something async, such as the network.

## Gotchas

- `window_animation_scale` (Developer options, or `adb shell settings put global window_animation_scale`) slows only native window transitions. It has no effect on JavaScript-driven animations such as `@react-navigation/stack`. To slow one for capture, raise its `transitionSpec` duration in code for the test.
- A React Native Metro dev bundle runs 2 to 4 times slower than a release build. Treat its absolute milliseconds as relative, and confirm a performance win on a release build.
- Any `adb` command from the host while a backgrounded `adb shell` command runs can return empty or partial output. Use one session per capture.
