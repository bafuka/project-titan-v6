"""
Titan Sandbox - L3 数字孪生沙箱

在隔离的 Docker 容器中执行代码和测试
"""
from .runner import SandboxExecutor, ValidationMatrix

__version__ = "6.0.0"
__all__ = ["SandboxExecutor", "ValidationMatrix"]
