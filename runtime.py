import os
import re
import subprocess
import time
from pathlib import Path

APP = Path("/Applications/logioptionsplus.app")
UPDATER = "system/com.logi.optionsplus.updater"
AGENT = f"gui/{os.getuid()}/com.logi.cp-dev-mgr"


def agent_pid():
    service = subprocess.run(["/bin/launchctl", "print", AGENT], capture_output=True, text=True)
    match = re.search(r"^\s*pid = (\d+)", service.stdout, re.M)
    return int(match[1]) if match else None


def startup_wait(pid):
    try:
        result = subprocess.run(["/usr/bin/sample", str(pid), "1", "-file", "/dev/stdout"],
                                capture_output=True, text=True, timeout=6)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode or "Call graph:" not in result.stdout:
        return None
    main = re.split(r"\n +[0-9]+ Thread_", result.stdout, maxsplit=2)[1:2]
    if not main or "com.apple.main-thread" not in main[0]:
        return None
    if "logi::startup_backend" not in main[0]:
        return ""
    if "fetch_depot_info_via_router" in main[0]:
        return "等待 Updater 资源信息"
    if "query_device_list" in main[0]:
        return "等待设备列表"
    return "后台仍在初始化"


def reconnect():
    if not APP.is_dir() or Path("/dev/console").stat().st_uid != os.getuid():
        print("请在装有 Options+ 的 Mac 上使用当前桌面用户运行")
        return False
    print("正在重启 Logi Updater，macOS 可能要求输入管理员密码", flush=True)
    for command in (
        ["/usr/bin/sudo", "/bin/launchctl", "kickstart", "-kp", UPDATER],
        ["/bin/launchctl", "kickstart", "-kp", AGENT],
    ):
        if subprocess.run(command).returncode:
            print("重启失败", command[-1])
            return False
    stop = subprocess.run(["/usr/bin/pkill", "-u", str(os.getuid()), "-x", "logioptionsplus"])
    if stop.returncode not in (0, 1):
        return False
    time.sleep(3)
    if subprocess.run(["/usr/bin/open", str(APP)]).returncode:
        return False
    print("等待 Options+ 初始化…", flush=True)
    time.sleep(12)
    return True


def check_agent():
    pid = agent_pid()
    if not pid:
        print("未找到运行中的 Options+ agent")
        return 5
    wait = startup_wait(pid)
    if wait is None or agent_pid() != pid:
        print("无法确认后台启动状态，请查看 Options+ 界面")
        return 1
    if wait:
        print(f"agent {pid} 仍在启动，{wait}。请稍后复查")
        return 5
    print(f"agent {pid} 未见启动阻塞。请在 Options+ 确认设备卡片并测试自定义按键")
    return 0
