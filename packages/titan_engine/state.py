"""
Titan Engine - 状态定义
定义 LangGraph 的全局状态结构
"""
from typing import TypedDict, List, Dict, Annotated, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
import operator


# ==========================================
# 自定义 Reducer 函数
# ==========================================
def add_tokens(left: int, right: int) -> int:
    """累加 token 数量"""
    return left + right


def add_budget(left: float, right: float) -> float:
    """累加预算"""
    return left + right


def merge_agent_list(left: List[str], right: List[str]) -> List[str]:
    """合并 Agent 列表，保留最新的"""
    if not left:
        return right
    if not right:
        return left
    return left + right


def keep_first(left: str, right: str) -> str:
    """保留第一个非空值（用于 user_intent 等只读字段）"""
    return left if left else right


def keep_last(left: str, right: str) -> str:
    """保留最后一个非空值（用于状态更新字段）"""
    return right if right else left


def keep_last_optional(left: Optional[str], right: Optional[str]) -> Optional[str]:
    """保留最后一个值（可选字段）"""
    return right if right is not None else left


def merge_dicts(left: Dict, right: Dict) -> Dict:
    """合并字典（右边的值会覆盖左边的）"""
    if not left:
        return right
    if not right:
        return left
    return {**left, **right}


def keep_last_list(left: List, right: List) -> List:
    """保留最后一个非空列表"""
    return right if right else left


def keep_first_int(left: int, right: int) -> int:
    """保留第一个值（用于配置项如 max_iterations）"""
    return left if left else right


def max_int(left: int, right: int) -> int:
    """保留较大的值（用于迭代计数）"""
    return max(left, right)


class AgentState(TypedDict):
    """
    Project Titan V6 的全局状态

    这个状态会在所有 Agent 之间流转，是系统的"记忆"
    """

    # ==========================================
    # L0: 人类交互
    # ==========================================
    messages: Annotated[List[BaseMessage], add_messages]
    """对话历史 (用户与 AI 的所有对话)"""

    user_intent: Annotated[str, keep_first]
    """用户原始意图 (经过防火墙清洗后的) - 只在初始化时设置一次"""

    # ==========================================
    # L1: 认知层输出
    # ==========================================
    task_breakdown: Annotated[List[Dict], keep_last_list]
    """COO 拆解的任务列表"""

    architecture_plan: Annotated[str, keep_last]
    """架构师的设计方案"""

    # ==========================================
    # L1.5: 意图对齐层输出
    # ==========================================
    ui_prototype: Annotated[str, keep_last]
    """UX Agent 生成的 UI 代码 (React/Next.js)"""

    bdd_specs: Annotated[str, keep_last]
    """PM Agent 生成的 BDD 测试剧本 (Gherkin 格式)"""

    review_status: Annotated[str, keep_last]
    """L0 人类审核状态: pending | approved | rejected"""

    review_feedback: Annotated[Optional[str], keep_last_optional]
    """如果被拒绝，人类的反馈意见"""

    # ==========================================
    # L2: 生产层输出
    # ==========================================
    code_files: Annotated[Dict[str, str], merge_dicts]
    """生成的代码文件 {文件路径: 代码内容}"""

    infrastructure_config: Annotated[Dict[str, str], merge_dicts]
    """SRE 生成的配置文件 (Docker, K8s, Terraform)"""

    # ==========================================
    # L3: 验证层结果
    # ==========================================
    test_results: Annotated[Dict[str, bool], merge_dicts]
    """
    六边形验证矩阵结果:
    {
        "unit_test": True/False,
        "security_scan": True/False,
        "chaos_test": True/False,
        "performance_test": True/False,
        "bdd_test": True/False,
        "ux_check": True/False
    }
    """

    sandbox_logs: Annotated[str, keep_last]
    """沙箱执行的完整日志"""

    # ==========================================
    # L-1: 治理层监控
    # ==========================================
    budget_usage: Annotated[float, add_budget]
    """当前任务已消耗的成本 (USD) - 支持并行累加"""

    token_count: Annotated[int, add_tokens]
    """累计消耗的 Token 数量 - 支持并行累加"""

    compliance_status: Annotated[str, keep_last]
    """合规检查状态: pass | fail"""

    security_issues: Annotated[List[str], operator.add]
    """发现的安全问题列表 - 支持并行合并"""

    # ==========================================
    # 元数据
    # ==========================================
    current_agent: Annotated[List[str], merge_agent_list]
    """当前正在执行的 Agent 名称列表 - 支持并行执行时记录多个 Agent"""

    iteration_count: Annotated[int, max_int]
    """当前迭代次数 (防止无限循环)"""

    max_iterations: Annotated[int, keep_first_int]
    """最大允许迭代次数"""

    error: Annotated[Optional[str], keep_last_optional]
    """如果发生错误，记录在这里"""


# ==========================================
# 子状态类型 (可选)
# ==========================================
class TaskItem(TypedDict):
    """单个任务项"""
    id: str
    title: str
    agent: str  # 负责的 Agent 名称
    status: str  # pending | in_progress | completed | failed
    dependencies: List[str]  # 依赖的任务 ID


class CodeFile(TypedDict):
    """代码文件元信息"""
    path: str
    content: str
    language: str
    purpose: str
