"""
Titan Engine - Agents

导出所有 Agent 模块
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
current_file = Path(__file__).resolve()
packages_dir = current_file.parent.parent.parent
sys.path.insert(0, str(packages_dir))

from titan_engine.agents import coo, pm, ux, coder

__all__ = [
    "coo",
    "pm",
    "ux",
    "coder",
]
