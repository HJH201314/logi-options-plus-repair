import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import depots
import runtime


class AgentTests(unittest.TestCase):
    @patch("runtime.subprocess.run")
    def test_sampling(self, run):
        for frame, expected in [
            ("idle", ""),
            ("logi::startup_backend query_device_list", "等待设备列表"),
            ("logi::startup_backend fetch_depot_info_via_router", "等待 Updater 资源信息"),
        ]:
            run.return_value = Mock(returncode=0, stdout=(
                "Call graph:\n    10 Thread_1 com.apple.main-thread\n" + frame
                + "\n    10 Thread_2 logi::startup_backend"))
            self.assertEqual(runtime.startup_wait(42), expected)
        run.side_effect = subprocess.TimeoutExpired("sample", 6)
        self.assertIsNone(runtime.startup_wait(42))

    @patch("runtime.time.sleep")
    @patch("runtime.subprocess.run")
    @patch("runtime.APP", Mock(is_dir=lambda: True))
    @patch("runtime.Path")
    def test_restart(self, path, run, sleep):
        path.return_value.stat.return_value.st_uid = runtime.os.getuid()
        run.return_value.returncode = 0
        self.assertTrue(runtime.reconnect())
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(commands[0], ["/usr/bin/sudo", "/bin/launchctl", "kickstart",
                                      "-kp", "system/com.logi.optionsplus.updater"])
        self.assertEqual(commands[1][-1], runtime.AGENT)
        self.assertEqual([cmd[0] for cmd in commands[1:]],
                         ["/bin/launchctl", "/usr/bin/pkill", "/usr/bin/open"])
        run.reset_mock()
        run.return_value.returncode = 1
        self.assertFalse(runtime.reconnect())
        run.assert_called_once()


class ResourceTests(unittest.TestCase):
    def test_cache_and_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            digest = hashlib.sha256(b"abc").hexdigest()
            cache = base / "cache" / digest
            cache.parent.mkdir()
            data = {"buildId": "1", "depots": [
                {"name": "demo", "state": "PRESENT", "size": 3, "mac": digest},
                {"name": "excluded", "state": "LOCKED"}]}
            (base / "current.json").write_text(json.dumps(data))
            self.assertEqual(depots.check_depots(base), 2)
            cache.write_bytes(b"abc")
            self.assertEqual(depots.check_depots(base), 2)
            folder = base / "depots/1/demo"
            folder.mkdir(parents=True)
            (folder / "file").touch()
            self.assertEqual(depots.check_depots(base, deep=True), 0)
            cache.write_bytes(b"xyz")
            self.assertEqual(depots.check_depots(base, deep=True), 2)
