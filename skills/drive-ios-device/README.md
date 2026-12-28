# Drive an iOS device

Ask a coding agent to verify a result on a paired iPhone or iPad over Wi-Fi. The agent can navigate an installed native app, check visible content, and time a series of taps. You can also run the helper yourself. A temporary XCUITest bundle drives the device without adding a service to your app.

> On my paired iPhone, open Calculator and verify that its window appears. Leave the calculation untouched.

Use [Install a skill](../../README.md#install-a-skill) and select `drive-ios-device`. Run the commands below from this skill's directory.

## Set up the Mac and device

1. Use a Mac with Xcode selected as the active developer directory, Python 3.9 or later, and Ruby with the `xcodeproj` gem. Install the gem with `gem install xcodeproj` if needed. The helper also recognizes Homebrew CocoaPods with Homebrew Ruby. Check `xcodebuild -version` and `xcrun devicectl --version`.
2. Use a physical iPhone or iPad running iOS or iPadOS 18 or later. Follow [Apple’s device pairing guide](https://developer.apple.com/documentation/xcode/managing-your-simulated-and-physical-devices-in-device-hub). Use a compatible Xcode version, Developer Mode and a device already prepared for development. Keep it unlocked on the same network as the Mac. The helper requires a wireless connection.
3. In Xcode, confirm development signing is already set up for this device and your team. Reserve a unique bundle ID for the temporary UI test runner. The installed runner ID is the base plus `.xctrunner`. Xcode needs a valid development identity and provisioning for that ID. The helper does not request provisioning updates.
4. Create a private configuration file outside your checkout. Use the physical device UDID from Xcode, your team ID and the dedicated bundle base. Replace the examples below. Keep signing keys in the macOS keychain.

```sh
mkdir -p ~/.config/drive-ios-device
chmod 700 ~/.config/drive-ios-device
```

Save the following JSON as `~/.config/drive-ios-device/runner.json` and set its permissions to `600`.

```json
{
  "device": "YOUR-DEVICE-UDID",
  "team": "YOURTEAMID",
  "bundle": "org.example.DeviceCheck"
}
```

You can select another private file with `--config PATH`. Use one configuration per device. Avoid simultaneous use of the same runner from other Macs or tools.

## Check the connection

Find the target bundle ID with Xcode or `xcrun devicectl device info apps --device DEVICE_ID --include-all-apps`. Keep the output private. For example, if Calculator is installed, run the following command.

```sh
python3 scripts/drive.py --app com.apple.calculator
```

Without a steps file the helper only checks device identity, pairing, transport, lock state, target app and runner availability. It never installs or launches an app in this mode.

## Run a small check

Save this Swift function body in a private file named `check.swift`. Review every step. The file runs as code and can interact with real data. The app argument selects the foreground app and provides no sandbox for arbitrary Swift.

```swift
requireState("visible window") {
    app.state == .runningForeground && app.windows.firstMatch.exists
}
print("FLOW window visible")
```

```sh
python3 scripts/drive.py --app com.apple.calculator --steps /path/to/check.swift
```

The helper generates a temporary Xcode project, runs a single test, and checks that the test runner is gone. It prints lines beginning with `FLOW ` and the elapsed time inside the test after activation. Build, signing and cleanup are outside that timer. The app can stay open. Code and test results in the temporary directory are removed on normal exit. Xcode and the device can retain their own diagnostic logs.

### Faster navigation

Batch steps in one test. Use `requireState` for observable changes instead of sleeping after every action. For a known, reversible path you can try `--fast-navigation` with a `navigate` block.

```swift
// Replace the labels with unique controls from the intended app.
navigate {
    app.buttons["Library"].tap()
    app.buttons["Collections"].tap()
}
requireState("collections visible") {
    app.navigationBars["Collections"].exists
}
```

The flag enables an experimental 75 ms idle timeout inside the block through private XCTest symbols. If the symbols are missing, the block uses normal taps. The helper restores the previous timeout on exit. These symbols can change across Xcode versions. Keep this code in a local test runner. Use standard timing for writes. Compare identical actions and verify the same final screen before drawing conclusions.

## Troubleshooting and checks

- **Device unavailable** — Confirm Xcode sees the correct physical device over Wi-Fi. Check the UDID and lock state. A simulator or USB-only connection fails the check.
- **Build failed** — Check the selected Xcode, Ruby dependencies, signing, and Swift step syntax. Use a minimal read-only check to isolate the problem.
- **Runner already present or cleanup unconfirmed** — Inspect the exact runner ID in Xcode. Remove only a temporary runner you know belongs to your run. Inspect the app before repeating any step that could have changed data.
- **Inconsistent results** — Disable fast navigation. Observe the destination, wait for transitions to settle and narrow the query to a unique match.

Run `python3 -m unittest discover -s evals` for offline checks. They simulate device responses. Validate real gestures on your own device before relying on a workflow. The initial physical-device check used an iPhone. iPad behavior still needs device verification.
