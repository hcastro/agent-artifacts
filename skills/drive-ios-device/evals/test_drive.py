"""Run with python3 -m unittest discover -s evals. No device or signing required."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import drive


class DeviceChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.cfg = dict(device="example", team="TEAMID", bundle="org.example.Tests")
        self.app = "org.example.App"
        self.runner = self.cfg["bundle"] + ".xctrunner"
        self.config = self.work / "private.json"
        self.config.write_text(json.dumps(self.cfg))

    def test_separate_bundle(self):
        self.assertEqual(drive.configuration(self.config, self.app), self.cfg)
        for wrong in (self.runner, self.cfg["bundle"], "not an identifier"):
            with self.assertRaises(drive.Failure):
                drive.configuration(self.config, wrong)

    def test_read_only(self):
        with patch.object(drive, "CONFIG", self.config), patch.object(
            drive, "check_device"
        ) as check, patch.object(drive, "project") as project, patch.object(
            sys, "argv", ["drive.py", "--app", self.app, "--config", str(self.config)]
        ):
            drive.main()
            check.assert_called_once_with("example", self.app, self.runner)
            project.assert_not_called()

    def test_preflight(self):
        hw = dict(reality="physical", udid="example", deviceType="iPhone")
        link = dict(pairingState="paired", transportType="localNetwork")
        for device, connection, locked, existing in (
            (dict(hw, reality="simulated"), link, False, None),
            (dict(hw, udid="different"), link, False, None),
            (hw, dict(link, transportType="wired"), False, None),
            (hw, link, True, None),
            (hw, link, False, {"name": "already installed"}),
        ):
            with self.subTest(device=device, connection=connection, locked=locked, existing=existing):
                replies = [dict(hardwareProperties=device, connectionProperties=connection),
                           dict(passcodeRequired=locked)]
                with patch.object(drive, "info", side_effect=replies), patch.object(
                    drive, "lookup", side_effect=[{"name": "app"}, existing]
                ), self.assertRaises(drive.Failure):
                    drive.check_device("example", self.app, self.runner)

    @patch.object(drive.subprocess, "run")
    def test_never_uninstall_foreign_app(self, run):
        with patch.object(drive, "lookup", return_value={"name": "Other", "builtByDeveloper": True}):
            with self.assertRaises(drive.Failure):
                drive.remove_runner("example", self.runner)
        run.assert_not_called()

    @patch.object(drive.subprocess, "run")
    def test_failed_run_cleans_only_new_runner(self, run):
        run.return_value.returncode = 1
        created = {"name": "DeviceCheck-Runner", "builtByDeveloper": True}
        with patch.object(drive, "lookup", side_effect=[None, created, None]):
            with self.assertRaisesRegex(drive.Failure, "unconfirmed"):
                drive.execute(self.work, "example", self.runner, "test-marker")
        self.assertEqual(run.call_count, 2)
        self.assertIn("uninstall", run.call_args.args[0])
        self.assertIn(self.runner, run.call_args.args[0])

    @patch.object(drive.subprocess, "run")
    def test_success_needs_completion_marker(self, run):
        run.return_value.returncode = 0
        with patch.object(drive, "lookup", return_value=None):
            with self.assertRaisesRegex(drive.Failure, "unconfirmed"):
                drive.execute(self.work, "example", self.runner, "test-marker")

    @patch.object(drive.subprocess, "run")
    def test_template_modes(self, run):
        with patch.object(drive.shutil, "which", return_value=None):
            for flag in (False, True):
                drive.project(self.work, self.cfg, self.app, "app.activate()", flag, "done")
                swift = (self.work / "Check.swift").read_text()
                self.assertIn(f"let fastNavigation = {str(flag).lower()}", swift)
                self.assertIn('print("done")', swift)
                self.assertNotIn("__STEPS__", swift)
