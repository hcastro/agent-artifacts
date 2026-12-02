# improve-react-performance

This skill helps your agent find and fix slow rendering in React and React Native apps. The agent profiles the slow interaction before it changes any code, sorts the problem into one of three classes, applies the fix that matches, and profiles again to confirm the win.

Use it for screens that feel slow or janky, components that re-render too often, lists that stutter or flash, slow tab and route switches, and navigation transitions that freeze.

## Before you begin

To use the skill, you need the following:

- An agent that can read and edit your code and run your app or tests.
- A way to profile the app. On the web, that's React DevTools and the browser's Performance panel. On React Native, it's React Native DevTools, plus `adb` for Android frame stats or Xcode Instruments for iOS.
- Optional: The [`verify-ui-motion`](../verify-ui-motion) skill, for recording the screen and checking that a jank or flicker fix landed.
- Optional: The [`strategic-code-design`](../strategic-code-design) skill, for keeping a fix small and behavior-preserving.
- Optional: A `redux-best-practices` skill, for react-redux specifics such as selector equality. It isn't part of this repository.

## Install the skill

Follow [Install a skill](../../README.md#install-a-skill) in the repository README, selecting `improve-react-performance`.

## Use the skill

Describe the slow interaction. The following requests trigger the skill:

- "The feed screen re-renders constantly even when I'm not touching it. Find out why."
- "Opening a post freezes the slide animation halfway. Fix it."
- "Switching between tabs takes two seconds. Profile it and make it faster."
- "Every row in this FlatList re-renders when I like one item."

To record an animation and check its frames without changing code, as in "Record the onboarding slide and tell me if it drops frames", use `verify-ui-motion`. Bundle size and app startup time are out of scope.

## How it works

The agent follows the process in [`SKILL.md`](SKILL.md). It reads the class of the problem from the profile, not from the code, because each class needs a different fix. The following figure shows the three profile signatures and the fix each one leads to:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/01-measure-loop-dark.svg">
  <img src="assets/01-measure-loop.svg" alt="A four-step loop. Step 1, Profile: record the slow interaction on its real path with the React DevTools Profiler, highlight updates, React.Profiler onRender, frame stats, and a system trace. Step 2, Read the class from the profile, shows three JS thread timelines. A re-render loop shows many short commits evenly spaced while nothing on screen changes. One heavy render shows a single long commit between two short ones. Not a render shows an almost empty JS thread above a long network request. Step 3 pairs each class with a fix: stop the loop with patterns 1, 2, and 3, lighten or move the render with patterns 4 and 1, and stop waiting instead of memoizing with patterns 5 and 6. Step 4, Profile again, uses the same tool, path, and build type, confirms on a release build, and watches motion fixes on a recording. An arrow from step 4 back to step 1 reads: No clear win? Back to step 1.">
</picture>

The steps are as follows:

1. **Profile.** The agent records the slow interaction with the tool that fits the platform. [`references/diagnosing.md`](references/diagnosing.md) lists the tools and what each one shows.
1. **Classify.** Many short commits mean a re-render loop. One long commit means a heavy render. An idle JS thread means the screen is waiting on data, and no render fix helps.
1. **Fix.** A table in `SKILL.md` maps the symptom to one of six patterns in [`references/patterns.md`](references/patterns.md).
1. **Profile again.** The agent repeats the same measurement on the same path. For motion problems, it records the screen as well, because a frame count can improve while the motion still looks wrong.

The most common fix stops a re-render cascade. By default, a state change re-renders every component below it. `memo` lets a child skip the render, but only when its props are the same references as last time. The following figure shows one liked row before and after the props are stabilized:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/02-render-fan-out-dark.svg">
  <img src="assets/02-render-fan-out.svg" alt="Two component trees side by side. In each, FeedScreen holds the state that changes when Row 3 is liked, and it has three children: Header, FeedList, and Composer. FeedList has five children, Row 1 to Row 5. On the left, labeled Before: inline props, the code reads Row onLike equals an inline arrow function, and all nine components are outlined as rendering. The caption reads 9 of 9 components render. On the right, labeled After: stable props, memoized children, the code reads Row onLike equals onLike, with useCallback and memo. Only FeedScreen, FeedList, and Row 3 render. Header, Composer, and the other four rows are dashed, meaning they bailed out because memo saw the same props. The caption reads 3 of 9 components render.">
</picture>

The skill also carries gotchas from real cases, such as a realtime handler that re-rendered on every keep-alive event, and a deferred transition that made a screen feel like it reloaded on every open.

## What's in the folder

The skill folder holds the following files:

- `SKILL.md`: the four-step workflow, the symptom table, and the gotchas.
- `references/diagnosing.md`: profiling tools for web and React Native, and how to read each one.
- `references/patterns.md`: the six fix patterns with code and tradeoffs.
- `assets/01-measure-loop.svg` and `assets/01-measure-loop-dark.svg`: the workflow figure in this README, in light and dark.
- `assets/02-render-fan-out.svg` and `assets/02-render-fan-out-dark.svg`: the re-render cascade figure, in light and dark.
