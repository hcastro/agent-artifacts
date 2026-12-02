# Diagnosing

Tools for step 1 of the workflow, and what each one tells you about the class of the problem. Record the same interaction before and after the fix with the same tool.

## Web

- **React DevTools Profiler.** Record the interaction. The flame graph shows each commit's duration and which components rendered in it. Turn on "Record why each component rendered while profiling" in the settings to see whether props, state, hooks or the parent caused it. A wide component that renders on unrelated interactions has unstable props or no bailout.
- **Highlight updates.** In the DevTools settings, this flashes each component as it renders. A subtree that keeps flashing while you do nothing is a loop.
- **Browser Performance panel.** Long tasks and heavy scripting during the interaction mean the work is CPU-bound. A mostly idle main thread with a long network request means the screen is waiting, not rendering.

## React Native

- **React DevTools Profiler.** React Native DevTools includes the same Profiler, and it reads the same way as on the web.
- **`<React.Profiler id onRender>`.** Log `phase` (`mount`, `update` or `nested-update`) and `actualDuration` for each commit. This separates one heavy mount from many repeated updates, and it works in builds where DevTools can't attach.
- **Render counter.** Increment a counter at the top of the component body and log the count with the time since the last render. Many lines with small gaps is a loop.
- **Android frame stats.** Reset the counters, do the interaction, then read them. Compare the janky frame percentage, the 90th, 95th and 99th percentile frame times, and missed vsync counts.

  ```bash
  adb shell dumpsys gfxinfo <package> reset
  # do the interaction on the device
  adb shell dumpsys gfxinfo <package>
  ```

- **iOS frame stats.** The Animation Hitches template in Instruments shows dropped frames for the same interaction.
- **CPU-bound or waiting.** Record a system trace (Perfetto on Android, Time Profiler on iOS) and look at the JS thread across the delay. Busy the whole time means render or compute work. Idle means the screen is waiting on async work.
- **Motion.** A frame count can improve while the screen still flickers or the slide still hitches. Record the screen and check the frames with the `verify-ui-motion` skill.
