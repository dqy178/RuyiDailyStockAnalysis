#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试硅基流动（SiliconFlow）API Key 是否可用。

用法:
    python scripts/test_siliconflow_key.py
    python scripts/test_siliconflow_key.py --key sk-xxx
    python scripts/test_siliconflow_key.py --key-file key.txt
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import requests

DEFAULT_BASE_URL = "https://api.siliconflow.cn/v1"
DEFAULT_KEY_FILE = Path(__file__).resolve().parent.parent / "key.txt"


def resolve_api_key(explicit_key: str | None, key_file: Path | None) -> str | None:
    if explicit_key:
        return explicit_key.strip()
    if key_file is not None:
        text = key_file.read_text(encoding="utf-8").strip()
        if text:
            return text.splitlines()[0].strip()
    env_key = Path(__file__).resolve().parent.parent / ".env"
    if env_key.exists():
        for line in env_key.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("LLM_SILICONFLOW_API_KEY="):
                value = line.split("=", 1)[1].strip().strip("\"'")
                if value:
                    return value
    return None


def test_siliconflow_key(api_key: str, base_url: str = DEFAULT_BASE_URL) -> bool:
    url = base_url.rstrip("/") + "/models"
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            model_count = len(data.get("data", [])) if isinstance(data, dict) else 0
            print(f"[OK] SiliconFlow API Key 可用，状态码: {resp.status_code}，可用模型数: {model_count}")
            return True
        print(f"[FAIL] SiliconFlow API Key 不可用，状态码: {resp.status_code}，响应: {resp.text[:500]}")
        return False
    except requests.RequestException as exc:
        print(f"[ERROR] 请求 SiliconFlow 失败: {exc}")
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="测试 SiliconFlow API Key")
    parser.add_argument("--key", help="直接提供 API Key")
    parser.add_argument("--key-file", type=Path, default=DEFAULT_KEY_FILE, help="存放 API Key 的文件路径，默认 key.txt")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="API Base URL")
    args = parser.parse_args()

    api_key = resolve_api_key(args.key, args.key_file)
    if not api_key:
        print("[FAIL] 未找到 SiliconFlow API Key，请通过 --key 或 key.txt 提供")
        return 1

    ok = test_siliconflow_key(api_key, args.base_url)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
