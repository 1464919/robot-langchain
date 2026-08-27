"""环境变量加载工具。

优先从项目根目录的 .env 加载（需安装 python-dotenv），
同时始终支持由操作系统直接提供环境变量。
"""

import os
from pathlib import Path


def load_project_env() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return

    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")


def require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(
            f"未配置 {name}：请复制 .env.example 为 .env 并填入对应值"
        )
    return value


load_project_env()
