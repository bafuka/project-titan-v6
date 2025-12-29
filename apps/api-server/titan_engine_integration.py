"""
Titan Engine - FastAPI 集成

将 LangGraph 工作流集成到 FastAPI 应用中
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent  # apps/api-server -> apps -> project-titan-v6
sys.path.insert(0, str(project_root))

# 确保加载环境变量（在导入 agents 之前）
from dotenv import load_dotenv
env_file = project_root / ".env"
load_dotenv(env_file)

from typing import Dict, AsyncGenerator, Optional
import structlog
from langchain_core.messages import HumanMessage
import uuid

# 导入 LangGraph 工作流
from titan_engine.workflows.main import create_workflow
from titan_engine.state import AgentState
from titan_engine.governance.guards import GovernanceLayer

logger = structlog.get_logger()


# ==========================================
# 会话管理器
# ==========================================
class SessionManager:
    """
    管理工作流会话
    每个会话对应一个用户任务
    """
    def __init__(self):
        self.sessions: Dict[str, Dict] = {}
        logger.info("📋 会话管理器已初始化")

    def create_session(self, user_request: str) -> str:
        """创建新会话"""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "user_request": user_request,
            "status": "pending",
            "created_at": None,
            "state": None
        }
        logger.info("🆕 创建会话", session_id=session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict]:
        """获取会话信息"""
        return self.sessions.get(session_id)

    def update_session(self, session_id: str, updates: Dict):
        """更新会话"""
        if session_id in self.sessions:
            self.sessions[session_id].update(updates)

    def delete_session(self, session_id: str):
        """删除会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info("🗑️ 删除会话", session_id=session_id)


class TitanEngine:
    """
    Titan V6 引擎

    负责管理 LangGraph 工作流和状态
    """

    def __init__(self):
        """初始化引擎"""
        logger.info("🚀 初始化 Titan V6 引擎...")

        # 创建工作流
        self.workflow = create_workflow()

        # 创建治理层
        self.governance = GovernanceLayer(
            daily_budget=float(os.getenv("MAX_DAILY_COST_USD", 100.0)),
            task_budget=float(os.getenv("MAX_TASK_COST_USD", 10.0))
        )

        # 创建会话管理器
        self.session_manager = SessionManager()

        logger.info("✅ Titan V6 引擎已就绪")

    async def process_request(
        self,
        user_input: str,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[Dict, None]:
        """
        处理用户请求 (流式输出)

        Args:
            user_input: 用户输入
            session_id: 会话 ID（用于断点续传）

        Yields:
            状态更新事件（包含 session_id）
        """
        logger.info("📥 收到用户请求", input=user_input[:100], session_id=session_id)

        # 如果没有提供 session_id，创建新会话
        if not session_id:
            session_id = self.session_manager.create_session(user_input)

        # L-1: 防火墙检查
        passed, cleaned_or_reason = self.governance.validate_input(user_input)
        if not passed:
            yield {
                "type": "error",
                "session_id": session_id,
                "message": f"输入被防火墙拦截: {cleaned_or_reason}"
            }
            return

        cleaned_input = cleaned_or_reason

        # L-1: 预算检查
        budget_ok = self.governance.check_budget_before_task(estimated_tokens=5000)
        if not budget_ok:
            yield {
                "type": "error",
                "session_id": session_id,
                "message": "预算不足，任务被拦截"
            }
            return

        # 构建初始状态
        initial_state: AgentState = {
            "messages": [HumanMessage(content=cleaned_input)],
            "user_intent": cleaned_input,
            "task_breakdown": [],
            "architecture_plan": "",
            "ui_prototype": "",
            "bdd_specs": "",
            "review_status": "pending",
            "review_feedback": None,
            "code_files": {},
            "infrastructure_config": {},
            "test_results": {},
            "sandbox_logs": "",
            "budget_usage": 0.0,
            "token_count": 0,
            "compliance_status": "pending",
            "security_issues": [],
            "current_agent": [],  # 使用列表格式,支持并行执行
            "iteration_count": 0,
            "max_iterations": 10,
            "error": None
        }

        try:
            # 流式执行工作流
            async for event in self._run_workflow_stream(initial_state, session_id):
                # 将 session_id 添加到每个事件
                event["session_id"] = session_id
                yield event

        except Exception as e:
            logger.error("❌ 工作流执行失败", error=str(e))
            yield {
                "type": "error",
                "session_id": session_id,
                "message": f"系统错误: {str(e)}"
            }

    async def _run_workflow_stream(
        self,
        initial_state: AgentState,
        session_id: str
    ) -> AsyncGenerator[Dict, None]:
        """
        流式执行工作流

        Args:
            initial_state: 初始状态
            session_id: 会话 ID

        Yields:
            状态更新事件
        """
        # 发送开始事件
        yield {
            "type": "workflow_start",
            "message": "Titan V6 开始工作..."
        }

        try:
            # 使用 stream 实现真正的流式输出
            # 设置递归限制为 50（工作流节点链较长）
            # 使用 session_id 作为 thread_id 支持断点续传
            config = {
                "configurable": {"thread_id": session_id},
                "recursion_limit": 50
            }

            for event in self.workflow.stream(initial_state, config):
                # event 格式: {node_name: state_update}
                for node_name, state_update in event.items():
                    logger.info(f"📤 节点 {node_name} 执行完成")

                    # 保存当前状态到会话
                    self.session_manager.update_session(session_id, {
                        "status": node_name,
                        "state": state_update
                    })

                    # 根据节点类型发送不同的事件
                    if node_name == "firewall":
                        yield {
                            "type": "agent_update",
                            "agent": "Firewall",
                            "message": "✅ 安全检查通过",
                        }

                    elif node_name == "finops":
                        yield {
                            "type": "agent_update",
                            "agent": "FinOps",
                            "message": "✅ 预算检查通过",
                        }

                    elif node_name == "coo":
                        yield {
                            "type": "agent_update",
                            "agent": "COO",
                            "message": "🧠 任务拆解完成",
                            "data": state_update.get("task_breakdown", [])
                        }

                    elif node_name == "pm":
                        yield {
                            "type": "agent_update",
                            "agent": "PM",
                            "message": "📝 BDD 测试剧本已生成",
                            "data": state_update.get("bdd_specs", "")
                        }

                    elif node_name == "ux":
                        yield {
                            "type": "agent_update",
                            "agent": "UX",
                            "message": "🎨 UI 原型已生成",
                            "data": state_update.get("ui_prototype", "")
                        }

                    elif node_name == "human_review":
                        # 到达人类审核关卡 - 保存状态并等待
                        self.session_manager.update_session(session_id, {
                            "status": "waiting_review",
                            "state": state_update
                        })

                        yield {
                            "type": "human_review_required",
                            "message": "🚦 请审核 UI 原型和 BDD 剧本",
                            "ui_prototype": state_update.get("ui_prototype", ""),
                            "bdd_specs": state_update.get("bdd_specs", ""),
                            "task_breakdown": state_update.get("task_breakdown", [])
                        }
                        # 工作流会在这里自然结束（因为我们设置了 wait -> END）
                        return

                    elif node_name == "architect":
                        yield {
                            "type": "agent_update",
                            "agent": "Architect",
                            "message": "📐 架构设计完成",
                            "data": state_update.get("architecture_plan", "")
                        }

                    elif node_name == "coder":
                        yield {
                            "type": "agent_update",
                            "agent": "Coder",
                            "message": "💻 代码生成完成",
                            "data": list(state_update.get("code_files", {}).keys())
                        }

                    elif node_name == "sre":
                        yield {
                            "type": "agent_update",
                            "agent": "SRE",
                            "message": "🛡️ 基础设施配置完成",
                            "data": list(state_update.get("infrastructure_config", {}).keys())
                        }

                    elif node_name == "sentinel":
                        yield {
                            "type": "agent_update",
                            "agent": "Sentinel",
                            "message": "⚖️ 合规检查完成",
                            "data": {
                                "status": state_update.get("compliance_status", ""),
                                "issues": state_update.get("security_issues", [])
                            }
                        }

                    elif node_name == "sandbox":
                        yield {
                            "type": "agent_update",
                            "agent": "Sandbox",
                            "message": "☁️ 沙箱验证完成",
                            "data": state_update.get("test_results", {})
                        }

            # 发送完成事件
            self.session_manager.update_session(session_id, {"status": "completed"})
            yield {
                "type": "workflow_complete",
                "message": "✅ 任务执行完成",
            }

        except Exception as e:
            logger.error("❌ 工作流执行异常", error=str(e))
            self.session_manager.update_session(session_id, {"status": "error"})
            yield {
                "type": "error",
                "message": str(e)
            }

    async def continue_after_review(
        self,
        session_id: str,
        approved: bool,
        feedback: str = ""
    ) -> AsyncGenerator[Dict, None]:
        """
        审核后继续执行工作流

        Args:
            session_id: 会话 ID
            approved: 是否批准
            feedback: 反馈意见

        Yields:
            状态更新事件
        """
        logger.info("🔄 继续执行工作流", session_id=session_id, approved=approved)

        session = self.session_manager.get_session(session_id)
        if not session:
            yield {
                "type": "error",
                "session_id": session_id,
                "message": "会话不存在"
            }
            return

        # 构建更新状态（只包含需要更新的字段）
        update_values = {
            "review_status": "approved" if approved else "rejected",
            "review_feedback": feedback if not approved else None
        }

        try:
            # 继续执行工作流（从中断点恢复）
            # 使用相同的 thread_id，LangGraph 会从 checkpoint 恢复状态
            config = {
                "configurable": {"thread_id": session_id},
                "recursion_limit": 50
            }

            # 关键：先更新 checkpoint 中的状态
            self.workflow.update_state(config, update_values)

            # 然后调用 stream(None, config) 从中断点继续执行
            # 传递 None 表示不是新的输入，而是继续被中断的工作流
            for event in self.workflow.stream(None, config):
                for node_name, state_update in event.items():
                    logger.info(f"📤 节点 {node_name} 执行完成")

                    # 更新会话状态
                    self.session_manager.update_session(session_id, {
                        "status": node_name,
                        "state": state_update
                    })

                    # 发送事件（使用与 _run_workflow_stream 相同的逻辑）
                    if node_name == "architect":
                        yield {
                            "type": "agent_update",
                            "session_id": session_id,
                            "agent": "Architect",
                            "message": "📐 架构设计完成",
                            "data": state_update.get("architecture_plan", "")
                        }

                    elif node_name == "coder":
                        yield {
                            "type": "agent_update",
                            "session_id": session_id,
                            "agent": "Coder",
                            "message": "💻 代码生成完成",
                            "data": list(state_update.get("code_files", {}).keys())
                        }

                    elif node_name == "sre":
                        yield {
                            "type": "agent_update",
                            "session_id": session_id,
                            "agent": "SRE",
                            "message": "🛡️ 基础设施配置完成",
                            "data": list(state_update.get("infrastructure_config", {}).keys())
                        }

                    elif node_name == "sentinel":
                        yield {
                            "type": "agent_update",
                            "session_id": session_id,
                            "agent": "Sentinel",
                            "message": "⚖️ 合规检查完成",
                            "data": {
                                "status": state_update.get("compliance_status", ""),
                                "issues": state_update.get("security_issues", [])
                            }
                        }

                    elif node_name == "sandbox":
                        yield {
                            "type": "agent_update",
                            "session_id": session_id,
                            "agent": "Sandbox",
                            "message": "☁️ 沙箱验证完成",
                            "data": state_update.get("test_results", {})
                        }

            # 发送完成事件
            self.session_manager.update_session(session_id, {"status": "completed"})
            yield {
                "type": "workflow_complete",
                "session_id": session_id,
                "message": "✅ 任务执行完成",
            }

        except Exception as e:
            logger.error("❌ 继续执行失败", error=str(e))
            yield {
                "type": "error",
                "session_id": session_id,
                "message": str(e)
            }


# ==========================================
# 全局引擎实例
# ==========================================
_engine_instance = None


def get_engine() -> TitanEngine:
    """获取引擎单例"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = TitanEngine()
    return _engine_instance
