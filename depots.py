import hashlib
import json
import re
from pathlib import Path

BASE = Path("/Library/Application Support/Logi/LogiOptionsPlus")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_depots(base=BASE, deep=False):
    checked = failures = 0
    for filename in ("current.json", "next.json"):
        path = base / filename
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("depots", []), list):
            return 1
        build = str(data.get("buildId", ""))
        for depot in data.get("depots", []):
            if not isinstance(depot, dict):
                return 1
            state = depot.get("state")
            if state not in ("PRESENT", "DOWNLOADED"):
                continue
            name, digest = depot.get("name"), depot.get("mac")
            if not all(isinstance(v, str) and re.fullmatch(r"[\w.-]+", v)
                       and v not in (".", "..") for v in (name, build)):
                return 1
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                return 1
            checked += 1
            cache = base / "cache" / digest
            folder = base / "depots" / build / name
            size = depot.get("size")
            if not cache.is_file():
                problem = "缓存缺失"
            elif size and cache.stat().st_size != int(size):
                problem = "缓存大小不符"
            elif deep and sha256(cache) != digest:
                problem = "SHA-256 不符"
            elif state == "PRESENT" and (not folder.is_dir() or not any(folder.iterdir())):
                problem = "已安装目录缺失或为空"
            else:
                continue
            failures += 1
            print(filename, name, problem)
    print(f"已检查 {checked} 条资源记录，异常 {failures} 条")
    if not checked:
        return 1
    return 2 if failures else 0
