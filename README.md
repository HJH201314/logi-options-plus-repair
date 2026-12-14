# Logi Options+ Repair for macOS

[中文说明](#中文说明) · Unofficial, local-only troubleshooting tool for Logi Options+.

Use this when macOS sees your mouse but Options+ stays on **Loading configuration** or **Getting resources**. The app and agent can both be running while startup is blocked.

## Quick start

Requires macOS, Python 3.9+ and Logi Options+ installed in Applications. No pip dependencies. Download and unzip the [source](https://github.com/HJH201314/logi-options-plus-repair/archive/refs/heads/main.zip) or clone it.

```sh
git clone https://github.com/HJH201314/logi-options-plus-repair.git
cd logi-options-plus-repair
python3 repair.py
```

If startup stays stuck, save any pending edits in Options+ and wait for active updates to finish. Run the following **as your desktop user**. Custom buttons may briefly stop working.

```sh
python3 repair.py --reconnect
```

Only the system Updater restart requests administrator privileges. The tool then restarts the current user's agent, closes and reopens Options+, waits 12 seconds and checks again. It does not clear preferences, change Bluetooth pairing or download replacement files.

Check the device card and try a custom button. If initialization is still pending, wait a minute and rerun the read-only check. Use `python3 repair.py --deep` to compare cached files with SHA-256 values in the installed manifests. For missing files or persistent failures, see [Logitech Support](https://support.logi.com/).

## What the check tells you

The tool reads launchd state, samples the agent's main thread for one second in memory, and checks downloaded and installed resource records. A sample can also catch normal startup. A clean check cannot verify button mappings or physical connectivity. Process names, symbols and manifest formats can change across releases.

| Exit | Meaning |
| --- | --- |
| 0 | No detected issue |
| 1 | Check incomplete, unsupported environment or command failed |
| 2 | Resource mismatch |
| 5 | Agent missing or initializing |
| 6 | Both agent and resource issues |

The restart sequence restored an MX Master 4 on macOS 27.2.1 with Options+ 3.0.1033036. The Python port was checked against the running installation and recorded startup samples. Its restart commands were tested with mocks. Other versions and devices are unverified.

## 中文说明

当 macOS 已识别鼠标，Options+ 却一直卡在「加载配置」或「获取资源」时，可用这个工具检查后台启动状态。默认只读，无需安装第三方 Python 包。

下载并解压[源码](https://github.com/HJH201314/logi-options-plus-repair/archive/refs/heads/main.zip)，在解压后的目录打开终端，使用 Python 3.9 或以上版本。

| 命令 | 用途 |
| --- | --- |
| `python3 repair.py` | 检查后台进程、启动等待和资源文件 |
| `python3 repair.py --deep` | 额外核对缓存文件的 SHA-256 |
| `python3 repair.py --reconnect` | 重启服务与客户端，再自动复查 |

重连前请保存正在编辑的设置，并等软件更新结束。直接以当前桌面用户运行，只有重启系统 Updater 时会调用 sudo。随后工具会重启用户后台、重新打开客户端，等待 12 秒再复查。自定义按键可能短暂失效。工具保留配置和蓝牙配对，不上传采样数据。

刚启动时也可能采到等待状态，可稍等一分钟再体检。请以设备卡片和自定义按键实测为准。资源缺失或持续异常时，请使用[罗技官方支持](https://support.logi.com/)。提交 issue 时请注明系统和软件版本、设备型号与错误提示，隐去用户名、序列号及个人路径。

## Development

Run `python3 -m unittest -v`. Tests use synthetic manifests and mocked service commands. No Logitech binaries or user data are included.

Independent project, unaffiliated with Logitech. MIT licensed.
