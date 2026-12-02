# Patterns

The fixes that the table in `SKILL.md` points to, with the tradeoff each one carries. Apply the one the profile points to, then measure again.

1. [Stop a re-render cascade](#1-stop-a-re-render-cascade)
2. [Gate an event-driven render loop](#2-gate-an-event-driven-render-loop)
3. [Keep list identity stable](#3-keep-list-identity-stable)
4. [Defer heavy content past a transition](#4-defer-heavy-content-past-a-transition)
5. [Render from a cache or placeholder](#5-render-from-a-cache-or-placeholder)
6. [Throttle work on focus](#6-throttle-work-on-focus)

## 1. Stop a re-render cascade

Give the child stable props, then wrap it in `memo`. An inline object, array or arrow function in the parent's JSX is a new reference on every render, and it defeats the bailout.

A class component whose handler props churn and can't easily be stabilized can use a `shouldComponentUpdate` that compares only the props that affect the render. That is safe only when the ignored handlers can be held stale, such as navigation calls, ref calls and `setState`. The comparator must grow with every new render-affecting prop, so prefer `memo` with stable props when stabilizing them isn't risky.

## 2. Gate an event-driven render loop

A realtime, websocket or event handler that sets state or reloads on every event re-renders on a timer, because keep-alives, reconnects and echoes of your own writes are events too. React only to events that carry a change:

```js
function handleRealtimeEvent(payload) {
  if (!payload?.hasNewData) return; // ignore keep-alive, reconnect and echo events
  refresh();
}
```

The field that marks a real change depends on the API.

- Update items in place by identity instead of replacing the list or bumping a `key`. A list that reconciles in place survives live updates without flicker.
- For bursty fan-out such as reconnect handshakes, scroll and resize, debounce the handler on the trailing edge so a burst collapses into one pass.

## 3. Keep list identity stable

These apply to `FlatList`, `FlashList` and other virtualized lists.

- **`extraData`:** a fresh object on each render re-renders every row. Return the same reference until an input changes.
- **`renderItem` and row handlers:** keep their identities stable, and memoize the row component.
- **`key`:** never put a value that changes at runtime in the list's `key`. It remounts the whole list, which shows as a flash and a scroll reset. Use a stable key and reconcile the data in place.
- **`getItemType`:** in `FlashList`, set it for mixed row types so rows recycle into the right kind.

## 4. Defer heavy content past a transition

A heavy synchronous mount while a navigation animation plays blocks the JS thread, and the slide freezes. Mount the heavy, non-essential subtree after the transition ends:

```jsx
const [ready, setReady] = useState(false);
useEffect(
  () => navigation.addListener('transitionEnd', () => setReady(true)),
  [navigation],
);

return (
  <>
    <Post post={post} />
    {ready ? <ReplyComposer /> : null}
  </>
);
```

On the web, use `startTransition` or `useDeferredValue` for the deferred part.

Defer only what the first frame doesn't need. Deferring the post and its comments made the screen feel like it reloaded on every open. Deferring only the reply composer below them fixed the freeze without that cost.

## 5. Render from a cache or placeholder

A screen that refetches on every mount and shows a spinner until the data arrives feels slow even when the data is small.

- Render at once from a cache, such as a session-only store slice keyed by id, or from a placeholder built from data already in hand, such as the item passed as a navigation param.
- Refresh from the server in the background and reconcile the result in place.
- Hide the blocking spinner when there's already something to show.

## 6. Throttle work on focus

A screen that refetches, recomputes and re-renders on every focus makes each tab switch cost seconds. Refresh on focus only when the data is empty or older than a time to live:

```js
const lastRefresh = useRef(Date.now()); // the mount fetch counts as the first refresh

useFocusEffect(
  useCallback(() => {
    if (!data.length || Date.now() - lastRefresh.current > TTL_MS) {
      lastRefresh.current = Date.now();
      refresh();
    }
  }, [data.length, refresh]),
);
```

- Let the realtime path keep counts and badges fresh while the focus refresh is throttled. The focus refresh becomes a fallback instead of a cost on every tap.
- Keep pull-to-refresh as the explicit way to force a refresh.
