"""
Titan Engine - 状态定义
定义 LangGraph 的全局状态结构
"""
from typing import TypedDict, List, Dict, Annotated, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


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

    user_intent: str
    """用户原始意图 (经过防火墙清洗后的)"""

    # ==========================================
    # L1: 认知层输出
    # ==========================================
    task_breakdown: List[Dict]
    """COO 拆解的任务列表"""

    architecture_plan: str
    """架构师的设计方案"""

    # ==========================================
    # L1.5: 意图对齐层输出
    # ==========================================
    ui_prototype: str
    """UX Agent 生成的 UI 代码 (React/Next.js)"""

    bdd_specs: str
    """PM Agent 生成的 BDD 测试剧本 (Gherkin 格式)"""

    review_status: str
    """L0 人类审核状态: pending | approved | rejected"""

    review_feedback: Optional[str]
    """如果被拒绝，人类的反馈意见"""

    # ==========================================
    # L2: 生产层输出
    # ==========================================
    code_files: Dict[str, str]
    """生成的代码文件 {文件路径: 代码内容}"""

    infrastructure_config: Dict[str, str]
    """SRE 生成的配置文件 (Docker, K8s, Terraform)"""

    # ==========================================
    # L3: 验证层结果
    # ==========================================
    test_results: Dict[str, bool]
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

    sandbox_logs: str
    """沙箱执行的完整日志"""

    # ==========================================
    # L-1: 治理层监控
    # ==========================================
    budget_usage: float
    """当前任务已消耗的成本 (USD)"""

    token_count: int
    """累计消耗的 Token 数量"""

    compliance_status: str
    """合规检查状态: pass | fail"""

    security_issues: List[str]
    """发现的安全问题列表"""

    # ==========================================
    # 元数据
    # ==========================================
    current_agent: str
    """当前正在执行的 Agent 名称"""

    iteration_count: int
    """当前迭代次数 (防止无限循环)"""

    max_iterations: int
    """最大允许迭代次数"""

    error: Optional[str]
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
