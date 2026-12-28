"""Check a paired iOS device, or run reviewed Swift steps in a temporary UI test."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import uuid

HERE = Path(__file__).resolve().parent
CONFIG = Path.home() / ".config/drive-ios-device/runner.json"
# Allow a sleeping network connection to reconnect without waiting indefinitely.
DEVICE_TIMEOUT = "15"


class Failure(Exception):
    """A user-facing error without raw device output."""


def require(condition, message):
    if not condition:
        raise Failure(message)


def configuration(path, target):
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Failure("Cannot read runner JSON. Check the path and README setup.") from exc
    require(isinstance(cfg, dict), "Expected an object with device, team and bundle.")
    for key in ("device", "team", "bundle"):
        value = cfg.get(key)
        require(isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*", value),
                f"Missing or invalid {key} in runner configuration.")
    bundle = r"[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+"
    require(re.fullmatch(bundle, target), "Specify the installed app bundle ID.")
    require(re.fullmatch(bundle, cfg["bundle"]) and not cfg["bundle"].endswith(".xctrunner"),
            "Use a dedicated runner bundle base without .xctrunner.")
    require(target not in (cfg["bundle"], cfg["bundle"] + ".xctrunner"),
            "The target and runner must have distinct bundle IDs.")
    return cfg


def info(action, device, *extra):
    result = subprocess.run(
        ["xcrun", "devicectl", "device", "info", action, "--device", device,
         "--timeout", DEVICE_TIMEOUT, "--json-output", "-", *extra],
        capture_output=True, text=True)
    require(result.returncode == 0, f"Cannot check {action}. Check Xcode, pairing and connectivity.")
    try:
        return json.loads(result.stdout)["result"]
    except (ValueError, KeyError, TypeError) as exc:
        raise Failure(f"Unexpected devicectl reply for {action}.") from exc


def lookup(device, bundle):
    apps = info("apps", device, "--include-all-apps", "--bundle-id", bundle)["apps"]
    require(isinstance(apps, list) and len(apps) <= 1 and
            all(a["bundleIdentifier"] == bundle for a in apps),
            "Ambiguous app response. Check the bundle ID in Xcode.")
    return apps[0] if apps else None


def check_device(device, app, runner):
    details = info("details", device)
    hw = details["hardwareProperties"]
    link = details["connectionProperties"]
    require(hw["reality"] == "physical" and hw["deviceType"] in ("iPhone", "iPad")
            and hw["udid"] == device, "Expected the configured physical iPhone or iPad.")
    require(link["pairingState"] == "paired" and link["transportType"] == "localNetwork",
            "Expected an Xcode-paired device reachable over Wi-Fi.")
    require(info("lockState", device)["passcodeRequired"] is False, "Unlock the device first.")
    require(lookup(device, app), "Target app unavailable on this device.")
    require(lookup(device, runner) is None, "Runner already installed. Verify ownership in Xcode.")
    print("Paired device and target app found over Wi-Fi. No passcode required.", flush=True)


def project(work, cfg, app, steps, fast, marker):
    for key in ("bundle", "team"):
        (work / key).write_text(cfg[key])
    template = (HERE / "Check.swift.template").read_text()
    swift = (template.replace("__TARGET__", json.dumps(app))
             .replace("__FAST__", str(fast).lower()).replace("__FINISHED__", marker)
             .replace("__STEPS__", steps))
    (work / "Check.swift").write_text(swift, encoding="utf-8")
    env = os.environ.copy()
    ruby = "ruby"
    brew = shutil.which("brew")
    if brew:
        root = Path(subprocess.check_output([brew, "--prefix"], text=True).strip())
        gems = root / "opt/cocoapods/libexec"
        interpreter = root / "opt/ruby/bin/ruby"
        if gems.is_dir() and interpreter.is_file():
            env["GEM_HOME"] = str(gems)
            ruby = str(interpreter)
    subprocess.run([ruby, HERE / "project.rb"], cwd=work, env=env, check=True)


def remove_runner(device, runner):
    app = lookup(device, runner)
    if app:
        require(app.get("builtByDeveloper") is True and app.get("name") == "DeviceCheck-Runner",
                "Unexpected runner identity. Left it installed for manual review.")
        subprocess.run(["xcrun", "devicectl", "device", "uninstall", "app", "--device",
                        device, runner, "--timeout", DEVICE_TIMEOUT],
                       check=True, capture_output=True)
        require(lookup(device, runner) is None, "Runner removal unconfirmed.")
    print("Temporary runner absent.")


def execute(work, device, runner, marker):
    cmd = ["xcodebuild", "-project", "DeviceCheck.xcodeproj", "-scheme", "DeviceCheck",
           "-destination", "platform=iOS,id=" + device, "-destination-timeout", "20",
           "-derivedDataPath", str(work / "derived"), "-parallel-testing-enabled", "NO",
           "-only-testing:DeviceCheck/Check/testFlow", "test"]
    require(lookup(device, runner) is None, "Runner appeared during setup. Stopping.")
    try:
        with (work / "test.log").open("w") as log:
            result = subprocess.run(cmd, cwd=work, stdout=log, stderr=subprocess.STDOUT)
        lines = (work / "test.log").read_text(errors="replace").splitlines()
        for line in lines:
            if line.startswith("FLOW "):
                print(line[:500])
        require(result.returncode == 0 and marker in lines,
                "Run unconfirmed. Check signing, Swift and the observed app state before retrying.")
    finally:
        try:
            remove_runner(device, runner)
        except (Failure, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
            raise Failure("Cleanup unconfirmed. Inspect the device and runner in Xcode before retrying.") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", required=True, help="Installed target bundle ID")
    parser.add_argument("--config", type=Path, default=CONFIG, help="Private runner JSON path")
    parser.add_argument("--steps", type=Path, help="Reviewed Swift body. Omit to check only.")
    parser.add_argument("--fast-navigation", action="store_true",
                        help="Opt into experimental shorter XCTest waits inside navigate blocks")
    args = parser.parse_args()
    require(not args.fast_navigation or args.steps, "--fast-navigation requires --steps.")
    cfg = configuration(args.config, args.app)
    device, runner = cfg["device"], cfg["bundle"] + ".xctrunner"
    # Serialize across configuration files used by the same Mac account.
    lock_dir = CONFIG.parent
    lock_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (lock_dir / "run.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Failure("Another device check is running.") from exc
        check_device(device, args.app, runner)
        if args.steps is None:
            return
        steps = args.steps.read_text(encoding="utf-8")
        require(steps.strip(), "Empty steps file.")
        marker = "FINISHED-" + uuid.uuid4().hex
        with tempfile.TemporaryDirectory(prefix="DeviceCheck-") as temp:
            project(Path(temp), cfg, args.app, steps, args.fast_navigation, marker)
            execute(Path(temp), device, runner, marker)


if __name__ == "__main__":
    try:
        main()
    except Failure as exc:
        raise SystemExit(str(exc))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, KeyboardInterrupt):
        raise SystemExit("Device check interrupted or unavailable. Check tools, paths, device and runner state.")
