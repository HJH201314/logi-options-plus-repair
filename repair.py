#!/usr/bin/env python3
import argparse
import os
import sys

from depots import check_depots
from runtime import check_agent, reconnect


def main():
    parser = argparse.ArgumentParser(description="Logi Options+ for macOS · 默认只读体检")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="只读检查服务和资源")
    mode.add_argument("--reconnect", action="store_true", help="重启 Updater、agent 和客户端后复查")
    parser.add_argument("--deep", action="store_true", help="核对资源缓存 SHA-256")
    args = parser.parse_args()
    if sys.platform != "darwin" or os.getuid() == 0:
        print("请在 macOS 中以普通用户运行，无需在命令前加 sudo")
        return 1
    if args.reconnect and not reconnect():
        return 1
    runtime = check_agent()
    try:
        resources = check_depots(deep=args.deep)
    except (OSError, ValueError, TypeError) as exc:
        print("资源读取失败", exc)
        return 1
    if resources == 1:
        print("资源清单不可用或格式不受支持")
        return 1
    if resources:
        print("资源异常请通过 Logitech 官方安装程序修复")
    if runtime == 5 and not args.reconnect:
        print("若界面持续卡住，可运行 python3 repair.py --reconnect")
    if runtime == 1:
        return 1
    return 6 if runtime and resources else runtime or resources


if __name__ == "__main__":
    sys.exit(main())
