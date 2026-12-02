---
name: improve-react-performance
description: Diagnoses and fixes React and React Native render performance by profiling first. Sorts the problem into a re-render loop, one heavy render, or an async wait that no render fix can help, applies the matching fix, and profiles again the same way. Covers components that re-render on idle or on every keystroke, lists that re-render every row or remount, slow screen, route and tab opens, navigation transitions that freeze mid-slide, flicker, and bursty event handlers. Use when the user says a React or React Native screen is slow, janky, laggy or stutters, something re-renders too often, a FlatList or FlashList is slow or flashes, switching tabs takes seconds, an animation freezes, or asks to profile or optimize React rendering. Not for bundle size or app startup time.
---

# Improve React performance

Read the class of the problem from a profiler before changing code. Reading code suggests memoizing whatever looks expensive, and the slowness often lives somewhere else: a loop of cheap renders, one heavy mount during a transition, or a screen that is waiting on data.

**Done when:** the same measurement on the same path shows the win, nothing else got slower, and a motion fix has been seen on a recording.

## Workflow

```
- [ ] 1. Reproduce the symptom and profile it
- [ ] 2. Name the class from the profile
- [ ] 3. Apply the matching pattern
- [ ] 4. Profile again with the same method on the same path
```

1. **Profile.** Record the slow interaction on its real path. [references/diagnosing.md](references/diagnosing.md) lists the tools for web and React Native and what each one shows.
2. **Classify.** Pick one of three classes from what the profile shows:
   - **Re-render loop:** many short commits while nothing on screen changes.
   - **One heavy render:** few commits, one of them long. Usually a big mount or synchronous work in render.
   - **Not a render:** the JS thread sits idle while the UI waits on async work. Memoizing won't help.
3. **Fix.** Use the table below to find the pattern in [references/patterns.md](references/patterns.md).
4. **Measure again.** Use the same tool, build type and path as step 1, and compare against that recording, not a remembered impression. For jank, flicker or a frozen transition, record the screen and check the frames with the `verify-ui-motion` skill. A frame count can improve while the motion still looks wrong. If there's no clear win, go back to step 1.

## Symptom, class, and pattern

| Symptom | Class | Likely cause | Pattern |
|---|---|---|---|
| Re-renders on idle, on a timer, or on every keystroke | Loop | Event or subscription handler sets state on no-op events, selector returns a new reference, timer | 2, then 1 |
| Every list row re-renders on any change | Loop | Unstable `extraData`, `renderItem` or row handler props, rows not memoized | 3, 1 |
| List flashes or scroll resets | Loop | A runtime value in the list's `key` remounts it | 3 |
| Bursty events cause repeated work | Loop | Unthrottled fan-out on reconnect, scroll or resize | 2 |
| Transition or animation freezes mid-slide | Heavy | Heavy synchronous mount during the transition | 4 |
| Screen opens blank, then fills in | Not a render | Refetch on mount with no cache | 5 |
| Tab or route switch takes seconds | Not a render, then heavy | Refetch, recompute and cascade on every focus | 6, then 1 |

## Gotchas

- **`memo` without stable props does nothing.** Stabilize the object, array and function props first, then add `memo`. This is the most common failed fix.
- **Check for React Compiler.** If the project uses it, most components and callbacks are already memoized. A component that still re-renders is often one the compiler skipped, so find out why before you add manual `useCallback` and `useMemo`.
- **Realtime handlers loop on keep-alives.** A websocket or subscription handler that reloads on every event re-renders on a timer, because reconnects and echoes count as events. Return early unless the payload carries a real change.
- **A runtime value in a list `key` remounts the whole list.** It shows as a flash and a scroll reset, and it looks like a data bug.
- **Defer only what the first frame doesn't need.** In one case, deferring a post and its comments past the opening transition made the screen feel like it reloaded on every open. Deferring only the reply composer fixed the freeze without that cost.
- **Seed a focus throttle with the mount time.** A last-refresh timestamp that starts at zero makes the first focus fetch again right after the mount fetch.
- **Dev builds inflate render cost about 2 to 4 times.** Treat milliseconds from a dev build as relative, and confirm a win on a release or production build before investing more.
- **"Redux is slow" is almost always a rendering problem.** Profile component renders before rewriting selectors or store wiring. For react-redux specifics such as `useSelector` equality and `connect`, use the `redux-best-practices` skill if it's installed.
- **A manual `shouldComponentUpdate` rots.** Every future prop that affects the render must be added to the comparator. Prefer `memo` with stable props unless stabilizing the props is riskier.
- **A fix that changes behavior is not a win.** For keeping the change minimal, use the `strategic-code-design` skill.
