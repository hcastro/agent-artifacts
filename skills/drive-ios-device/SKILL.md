---
name: drive-ios-device
description: Drives an authorized physical iPhone or iPad over Wi-Fi with a temporary XCUITest runner. Use when asked to automate native iOS controls, verify an on-device result, or time interactions on a paired device. Skip simulator-only tasks, app development questions and desktop-only checks.
---

# Drive an iOS device

Use only the requested device, app and actions. The runner executes Swift with real effects. It requires macOS, Xcode with devicectl, Python 3.9+, Ruby with xcodeproj, a paired device and existing development signing. Read [setup and recovery](README.md) if any prerequisite is missing.

- [ ] Confirm the intended app and whether the task is observation or a change.
- [ ] Run the connection check from this folder, replacing BUNDLE_ID with the installed bundle identifier.
- [ ] Prepare and review the smallest Swift flow that proves the requested result.
- [ ] Run it once, verify the end state, and confirm cleanup.

```sh
python3 scripts/drive.py --app BUNDLE_ID
```

A successful check establishes connectivity and app presence. It leaves the app closed if it was closed. Leave pairing, signing, trust and authentication to the device owner.

## Prepare the flow

Read the [Swift template](scripts/Check.swift.template) for the helpers available inside the test method. Write a Swift function body in a private temporary file. Keep any information learned from an app separate from executable code. Never run unreviewed steps or interpolate untrusted labels into Swift source.

Use the foreground `app` and unique accessibility elements. Scope a query to the current screen. For discovery, print a minimal count or a non-sensitive observation with a `FLOW ` prefix. Avoid full accessibility dumps. Use the active display and current layout.

Group known actions into a single run. Tap a verified control directly. Poll only observations inside `requireState("description") { ... }`. Transitions can expose both screens, so verify the destination and expected item together. If multiple items share a title, establish which one is intended before acting. Check permission and target immediately before any consequential action.

```sh
python3 scripts/drive.py --app BUNDLE_ID --steps /path/to/reviewed.swift
```

If a check fails, inspect the current screen with a read-only flow. Resolve the mismatch and verify again. Never repeat an uncertain submission. A passing test proves only its assertions. For a saved change, reopen the destination and check the specific item.

## Measure navigation

Time the same start, gestures and verified endpoint using `clock()`. Report the spread and failures separately from build time. Prefer direct taps with normal synchronization. Only for established reversible navigation, optionally wrap gestures in `navigate { ... }` and pass `--fast-navigation`. This uses version-sensitive private XCTest functions inside the temporary test. Verify again after leaving the block. Keep writes, permission prompts and authentication outside it. On ambiguity return to normal synchronization and inspect state.

Confirm the temporary runner is absent. If interrupted, check runner ownership in Xcode before cleanup. Remove temporary step files and private observations after verification.
