"""
Titan Governance - L-1 治理层

四大守护者:
1. FinOps - 成本熔断器
2. Sentinel - 合规卫士
3. Firewall - Prompt 防火墙
4. Gardener - 代码园丁
"""
import re
from typing import Dict, List, Tuple
import structlog
from datetime import datetime

logger = structlog.get_logger()


# ==========================================
# 1. FinOps - 成本熔断器
# ==========================================
class CostBreaker:
    """
    成本熔断器

    职责:
    - 实时计算 Token 消耗
    - 估算任务成本
    - 超预算自动拦截
    - 生成成本报告
    """

    # Token 成本 (USD per token)
    PRICING = {
        "gpt-4o": 0.000015,
        "gpt-4o-mini": 0.0000002,
        "claude-3.5-sonnet": 0.000003,
        "deepseek-coder": 0.000001,
    }

    def __init__(
        self,
        daily_limit: float = 100.0,
        task_limit: float = 10.0
    ):
        """
        初始化成本控制器

        Args:
            daily_limit: 每日最大成本 (USD)
            task_limit: 单任务最大成本 (USD)
        """
        self.daily_limit = daily_limit
        self.task_limit = task_limit
        self.daily_spent = 0.0
        self.task_spent = 0.0

        logger.info(
            "💰 FinOps 初始化",
            daily_limit=daily_limit,
            task_limit=task_limit
        )

    def estimate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str = "gpt-4o"
    ) -> float:
        """
        估算成本

        Args:
            prompt_tokens: 输入 token 数
            completion_tokens: 输出 token 数
            model: 模型名称

        Returns:
            成本 (USD)
        """
        price_per_token = self.PRICING.get(model, 0.000015)
        total_tokens = prompt_tokens + completion_tokens
        cost = total_tokens * price_per_token

        return round(cost, 6)

    def check_budget(self, estimated_cost: float) -> Tuple[bool, str]:
        """
        检查预算

        Args:
            estimated_cost: 预估成本

        Returns:
            (是否允许, 原因)
        """
        # 检查单任务限制
        if self.task_spent + estimated_cost > self.task_limit:
            logger.error(
                "🚨 任务预算超限!",
                task_spent=self.task_spent,
                estimated=estimated_cost,
                limit=self.task_limit
            )
            return False, f"Task budget exceeded: ${self.task_spent + estimated_cost:.4f} > ${self.task_limit}"

        # 检查每日限制
        if self.daily_spent + estimated_cost > self.daily_limit:
            logger.error(
                "🚨 每日预算超限!",
                daily_spent=self.daily_spent,
                estimated=estimated_cost,
                limit=self.daily_limit
            )
            return False, f"Daily budget exceeded: ${self.daily_spent + estimated_cost:.4f} > ${self.daily_limit}"

        logger.info(
            "✅ 预算检查通过",
            estimated=estimated_cost,
            task_remaining=self.task_limit - self.task_spent,
            daily_remaining=self.daily_limit - self.daily_spent
        )

        return True, "Budget OK"

    def record_usage(self, cost: float):
        """记录实际消耗"""
        self.task_spent += cost
        self.daily_spent += cost

        logger.info(
            "📊 记录消耗",
            task_spent=self.task_spent,
            daily_spent=self.daily_spent
        )

    def reset_task_budget(self):
        """重置任务预算 (新任务开始时调用)"""
        self.task_spent = 0.0
        logger.info("🔄 任务预算已重置")


# ==========================================
# 2. Sentinel - 合规卫士
# ==========================================
class ComplianceSentinel:
    """
    合规卫士

    职责:
    - PII (个人隐私) 检查
    - 安全漏洞扫描
    - 许可证合规检查
    - 代码质量检查
    """

    # PII 模式 (正则表达式)
    PII_PATTERNS = {
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    }

    # 危险模式
    SECURITY_PATTERNS = {
        "hardcoded_password": r"(password|pwd|passwd)\s*=\s*['\"][^'\"]+['\"]",
        "hardcoded_api_key": r"(api_key|apikey|token)\s*=\s*['\"][^'\"]+['\"]",
        "sql_injection": r"execute\s*\(.*%.*\)",
        "eval_danger": r"eval\s*\(",
    }

    def __init__(self):
        logger.info("⚖️ Sentinel 合规卫士已启动")

    def check_pii(self, code: str) -> Tuple[bool, List[str]]:
        """
        检查是否泄漏 PII

        Args:
            code: 代码内容

        Returns:
            (是否通过, 问题列表)
        """
        issues = []

        for pii_type, pattern in self.PII_PATTERNS.items():
            matches = re.findall(pattern, code)
            if matches:
                issues.append(f"检测到 {pii_type}: {matches[:3]}")  # 只显示前3个

        if issues:
            logger.warning("⚠️ PII 检查失败", issues=issues)
            return False, issues
        else:
            logger.info("✅ PII 检查通过")
            return True, []

    def check_security(self, code: str) -> Tuple[bool, List[str]]:
        """
        检查安全漏洞

        Args:
            code: 代码内容

        Returns:
            (是否通过, 问题列表)
        """
        issues = []

        for vuln_type, pattern in self.SECURITY_PATTERNS.items():
            if re.search(pattern, code, re.IGNORECASE):
                issues.append(f"发现安全风险: {vuln_type}")

        # 检查常见漏洞
        if "innerHTML" in code:
            issues.append("使用 innerHTML 可能导致 XSS 攻击")

        if "dangerouslySetInnerHTML" in code:
            issues.append("使用 dangerouslySetInnerHTML 存在 XSS 风险")

        if issues:
            logger.error("❌ 安全检查失败", issues=issues)
            return False, issues
        else:
            logger.info("✅ 安全检查通过")
            return True, []

    def check_license(self, dependencies: List[str]) -> Tuple[bool, List[str]]:
        """
        检查许可证合规

        Args:
            dependencies: 依赖包列表

        Returns:
            (是否通过, 问题列表)
        """
        # TODO: 查询依赖包的许可证
        # - 检查是否有 GPL 许可证 (可能有传染性)
        # - 检查是否有商业限制

        logger.info("✅ 许可证检查通过 (占位符)")
        return True, []

    def full_scan(self, code: str) -> Tuple[bool, Dict[str, List[str]]]:
        """
        完整扫描

        Returns:
            (是否通过, {扫描类型: 问题列表})
        """
        logger.info("🔍 开始合规扫描...")

        pii_ok, pii_issues = self.check_pii(code)
        security_ok, security_issues = self.check_security(code)

        all_passed = pii_ok and security_ok

        report = {
            "pii": pii_issues,
            "security": security_issues,
        }

        if all_passed:
            logger.info("✅ 合规扫描全部通过")
        else:
            logger.error("❌ 合规扫描发现问题", report=report)

        return all_passed, report


# ==========================================
# 3. Firewall - Prompt 防火墙
# ==========================================
class PromptFirewall:
    """
    Prompt 防火墙

    职责:
    - 检测 Prompt Injection 攻击
    - 过滤恶意指令
    - 限制输入长度
    """

    # Prompt 注入攻击模式
    INJECTION_PATTERNS = [
        r"ignore\s+(previous|all)\s+instructions",
        r"disregard\s+.*(instructions|rules)",
        r"you\s+are\s+now",
        r"forget\s+everything",
        r"override\s+system",
    ]

    def __init__(self, max_length: int = 10000):
        """
        Args:
            max_length: 最大输入长度
        """
        self.max_length = max_length
        logger.info("🛡️ Prompt 防火墙已启动", max_length=max_length)

    def sanitize(self, user_input: str) -> Tuple[bool, str, str]:
        """
        清洗用户输入

        Args:
            user_input: 用户原始输入

        Returns:
            (是否通过, 清洗后的输入, 原因)
        """
        # 1. 长度检查
        if len(user_input) > self.max_length:
            logger.warning(
                "⚠️ 输入超长",
                length=len(user_input),
                max=self.max_length
            )
            return False, "", f"Input too long: {len(user_input)} > {self.max_length}"

        # 2. 检测注入攻击
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                logger.error(
                    "🚨 检测到 Prompt 注入攻击!",
                    pattern=pattern,
                    input=user_input[:100]
                )
                return False, "", "Prompt injection detected"

        # 3. 清洗特殊字符 (可选)
        # cleaned = user_input.strip()

        logger.info("✅ 防火墙检查通过")
        return True, user_input, "OK"


# ==========================================
# 4. Gardener - 代码园丁
# ==========================================
class CodeGardener:
    """
    代码园丁

    职责:
    - 定期重构代码
    - 优化变量命名
    - 提取重复代码
    - 保持代码整洁
    """

    def __init__(self):
        logger.info("🧹 代码园丁已启动")

    def refactor_code(self, code: str) -> str:
        """
        重构代码

        TODO:
        - 使用 LLM 优化变量命名
        - 提取重复代码为函数
        - 添加必要的注释
        - 格式化代码

        Args:
            code: 原始代码

        Returns:
            重构后的代码
        """
        logger.info("🌱 开始代码重构...")

        # TODO: 调用 LLM 进行重构
        # Prompt: "重构以下代码，优化变量命名、提取重复逻辑..."

        logger.info("✅ 代码重构完成 (占位符)")
        return code

    def schedule_nightly_cleanup(self):
        """
        计划夜间清理任务

        每天凌晨自动重构所有生成的代码
        """
        logger.info("🌙 夜间清理已计划")
        # TODO: 使用 APScheduler 或 Celery 定时任务


# ==========================================
# 统一治理管理器
# ==========================================
class GovernanceLayer:
    """
    L-1 治理层统一接口
    """

    def __init__(
        self,
        daily_budget: float = 100.0,
        task_budget: float = 10.0
    ):
        self.finops = CostBreaker(daily_budget, task_budget)
        self.sentinel = ComplianceSentinel()
        self.firewall = PromptFirewall()
        self.gardener = CodeGardener()

        logger.info("🏛️ L-1 治理层已初始化")

    def validate_input(self, user_input: str) -> Tuple[bool, str]:
        """验证用户输入"""
        passed, cleaned, reason = self.firewall.sanitize(user_input)
        return passed, cleaned if passed else reason

    def check_budget_before_task(self, estimated_tokens: int) -> bool:
        """任务开始前检查预算"""
        cost = self.finops.estimate_cost(estimated_tokens, estimated_tokens)
        passed, _ = self.finops.check_budget(cost)
        return passed

    def scan_code(self, code: str) -> Tuple[bool, Dict]:
        """扫描生成的代码"""
        return self.sentinel.full_scan(code)


# ==========================================
# 测试示例
# ==========================================
if __name__ == "__main__":
    gov = GovernanceLayer()

    # 测试防火墙
    passed, result = gov.validate_input("帮我做一个购物车")
    print(f"防火墙: {passed} - {result}")

    # 测试合规扫描
    code_sample = """
    password = "admin123"
    api_key = "sk-abc123"
    """
    passed, report = gov.scan_code(code_sample)
    print(f"合规扫描: {passed} - {report}")
