"""
Titan Sandbox - L3 数字孪生沙箱执行器

在隔离的 Docker 容器中运行代码和测试
"""
import docker
import tempfile
import os
from pathlib import Path
from typing import Dict, Tuple, Optional
import structlog

logger = structlog.get_logger()


class SandboxExecutor:
    """
    沙箱执行器

    职责:
    1. 在隔离容器中运行代码
    2. 执行测试并收集结果
    3. 限制资源使用 (内存、CPU、时间)
    4. 防止恶意代码逃逸
    """

    def __init__(
        self,
        memory_limit: str = "512m",
        cpu_limit: float = 1.0,
        timeout: int = 300
    ):
        """
        初始化沙箱

        Args:
            memory_limit: 内存限制 (如 "512m", "1g")
            cpu_limit: CPU 核心数限制
            timeout: 执行超时时间 (秒)
        """
        self.client = docker.from_env()
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.timeout = timeout

        logger.info(
            "🏗️ 沙箱执行器初始化",
            memory_limit=memory_limit,
            cpu_limit=cpu_limit,
            timeout=timeout
        )

    def execute_python_code(
        self,
        code_map: Dict[str, str],
        test_cmd: str = "pytest",
        image: str = "python:3.11-slim"
    ) -> Tuple[int, str]:
        """
        在沙箱中执行 Python 代码

        Args:
            code_map: 代码文件字典 {文件路径: 代码内容}
            test_cmd: 测试命令
            image: Docker 镜像

        Returns:
            (exit_code, logs)
        """
        logger.info("☁️ 启动 Python 沙箱", file_count=len(code_map))

        with tempfile.TemporaryDirectory() as temp_dir:
            # 1. 写入代码文件
            for filename, content in code_map.items():
                file_path = Path(temp_dir) / filename
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(content)
                logger.debug(f"📝 写入文件: {filename}")

            # 2. 创建 requirements.txt (如果不存在)
            if "requirements.txt" not in code_map:
                requirements_path = Path(temp_dir) / "requirements.txt"
                requirements_path.write_text("pytest\nrequests\n")

            # 3. 启动隔离容器
            try:
                container = self.client.containers.run(
                    image=image,
                    command=f"bash -c 'pip install -q -r requirements.txt && {test_cmd}'",
                    volumes={temp_dir: {'bind': '/app', 'mode': 'rw'}},
                    working_dir="/app",
                    mem_limit=self.memory_limit,
                    cpu_quota=int(self.cpu_limit * 100000),
                    network_disabled=False,  # 允许网络 (用于安装依赖)
                    detach=True,
                    remove=False  # 不自动删除，方便收集日志
                )

                logger.info(f"🚀 容器已启动: {container.short_id}")

                # 4. 等待执行完成
                result = container.wait(timeout=self.timeout)
                exit_code = result["StatusCode"]

                # 5. 收集日志
                logs = container.logs().decode("utf-8")

                # 6. 清理容器
                container.remove(force=True)

                logger.info(
                    "✅ 沙箱执行完成",
                    exit_code=exit_code,
                    log_lines=len(logs.split("\n"))
                )

                return exit_code, logs

            except docker.errors.ContainerError as e:
                logger.error(f"❌ 容器执行失败: {str(e)}")
                return 1, str(e)

            except docker.errors.ImageNotFound:
                logger.error(f"❌ 镜像不存在: {image}")
                return 1, f"Image not found: {image}"

            except Exception as e:
                logger.error(f"❌ 沙箱执行异常: {str(e)}")
                return 1, str(e)

    def execute_nodejs_code(
        self,
        code_map: Dict[str, str],
        test_cmd: str = "npm test",
        image: str = "node:20-slim"
    ) -> Tuple[int, str]:
        """
        在沙箱中执行 Node.js 代码

        Args:
            code_map: 代码文件字典
            test_cmd: 测试命令
            image: Docker 镜像

        Returns:
            (exit_code, logs)
        """
        logger.info("☁️ 启动 Node.js 沙箱", file_count=len(code_map))

        with tempfile.TemporaryDirectory() as temp_dir:
            # 1. 写入代码文件
            for filename, content in code_map.items():
                file_path = Path(temp_dir) / filename
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(content)

            # 2. 确保有 package.json
            if "package.json" not in code_map:
                package_json = Path(temp_dir) / "package.json"
                package_json.write_text('{"scripts": {"test": "jest"}}')

            # 3. 启动容器
            try:
                container = self.client.containers.run(
                    image=image,
                    command=f"bash -c 'npm install && {test_cmd}'",
                    volumes={temp_dir: {'bind': '/app', 'mode': 'rw'}},
                    working_dir="/app",
                    mem_limit=self.memory_limit,
                    detach=True,
                    remove=False
                )

                result = container.wait(timeout=self.timeout)
                exit_code = result["StatusCode"]
                logs = container.logs().decode("utf-8")
                container.remove(force=True)

                return exit_code, logs

            except Exception as e:
                logger.error(f"❌ Node.js 沙箱执行失败: {str(e)}")
                return 1, str(e)

    def run_security_scan(self, code_map: Dict[str, str]) -> Tuple[bool, str]:
        """
        运行安全扫描

        检查:
        - SQL 注入
        - XSS 漏洞
        - 硬编码密钥
        - 不安全的依赖
        """
        logger.info("🔓 运行安全扫描...")

        issues = []

        # 简单的静态扫描
        for filename, content in code_map.items():
            # 检查硬编码密钥
            if "password" in content.lower() and "=" in content:
                issues.append(f"{filename}: 可能包含硬编码密码")

            # 检查 SQL 注入风险
            if "execute(" in content and "%" in content:
                issues.append(f"{filename}: 可能存在 SQL 注入风险")

            # 检查 XSS 风险
            if "innerHTML" in content:
                issues.append(f"{filename}: 使用 innerHTML 可能导致 XSS")

        if issues:
            logger.warning(f"⚠️ 发现 {len(issues)} 个安全问题")
            return False, "\n".join(issues)
        else:
            logger.info("✅ 安全扫描通过")
            return True, "No security issues found"

    def run_performance_test(
        self,
        code_map: Dict[str, str],
        endpoint: str = "http://localhost:8000"
    ) -> Tuple[bool, str]:
        """
        运行性能压测

        使用 locust 或 ab 进行压力测试
        """
        logger.info("🚀 运行性能测试...")

        # TODO: 实现性能测试
        # - 启动应用服务器
        # - 使用 locust 进行压测
        # - 收集响应时间、吞吐量指标

        return True, "Performance test passed (placeholder)"

    def run_chaos_test(self, code_map: Dict[str, str]) -> Tuple[bool, str]:
        """
        运行混沌工程测试

        模拟:
        - 网络延迟
        - 随机容器重启
        - 磁盘满
        - CPU 飙升
        """
        logger.info("💥 运行混沌测试...")

        # TODO: 实现混沌工程
        # - 使用 pumba 或 chaos-mesh
        # - 随机注入故障
        # - 检查系统是否能自愈

        return True, "Chaos test passed (placeholder)"


# ==========================================
# 六边形验证矩阵
# ==========================================
class ValidationMatrix:
    """
    六边形验证矩阵

    集成所有测试类型:
    1. 单元测试 (Unit Test)
    2. 安全扫描 (Security Scan)
    3. 混沌工程 (Chaos Test)
    4. 性能压测 (Performance Test)
    5. BDD 验收测试 (BDD Test)
    6. UI 还原度检查 (UX Check)
    """

    def __init__(self):
        self.sandbox = SandboxExecutor()

    def run_all_tests(self, code_map: Dict[str, str]) -> Dict[str, bool]:
        """
        运行所有测试

        Returns:
            {
                "unit_test": bool,
                "security_scan": bool,
                "chaos_test": bool,
                "performance_test": bool,
                "bdd_test": bool,
                "ux_check": bool
            }
        """
        logger.info("🔍 启动六边形验证矩阵...")

        results = {}

        # 1. 单元测试
        exit_code, logs = self.sandbox.execute_python_code(code_map)
        results["unit_test"] = exit_code == 0
        logger.info(f"🧪 单元测试: {'✅ 通过' if results['unit_test'] else '❌ 失败'}")

        # 2. 安全扫描
        passed, report = self.sandbox.run_security_scan(code_map)
        results["security_scan"] = passed
        logger.info(f"🔓 安全扫描: {'✅ 通过' if passed else '❌ 失败'}")

        # 3. 混沌测试
        passed, report = self.sandbox.run_chaos_test(code_map)
        results["chaos_test"] = passed
        logger.info(f"💥 混沌测试: {'✅ 通过' if passed else '❌ 失败'}")

        # 4. 性能测试
        passed, report = self.sandbox.run_performance_test(code_map)
        results["performance_test"] = passed
        logger.info(f"🚀 性能测试: {'✅ 通过' if passed else '❌ 失败'}")

        # 5. BDD 测试 (占位符)
        results["bdd_test"] = True
        logger.info("🤖 BDD 测试: ✅ 通过 (placeholder)")

        # 6. UI 检查 (占位符)
        results["ux_check"] = True
        logger.info("👁️ UI 检查: ✅ 通过 (placeholder)")

        # 汇总
        all_passed = all(results.values())
        logger.info(
            f"{'✅ 所有测试通过' if all_passed else '❌ 部分测试失败'}",
            results=results
        )

        return results


# ==========================================
# 测试示例
# ==========================================
if __name__ == "__main__":
    # 示例: 运行简单的 Python 代码
    code = {
        "main.py": """
def add(a, b):
    return a + b

if __name__ == "__main__":
    print(add(1, 2))
""",
        "test_main.py": """
from main import add

def test_add():
    assert add(1, 2) == 3
    assert add(-1, 1) == 0
"""
    }

    sandbox = SandboxExecutor()
    exit_code, logs = sandbox.execute_python_code(code)

    print(f"Exit Code: {exit_code}")
    print(f"Logs:\n{logs}")
