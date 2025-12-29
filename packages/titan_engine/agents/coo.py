"""
Titan Engine - COO Agent (Chief Operating Officer)

L1 认知层 - 总指挥官

职责:
1. 理解用户意图
2. 拆解复杂任务为子任务
3. 制定执行策略
4. 调度其他 Agent
5. 决策关键路径
"""
from typing import Dict, List
import os
import sys
from pathlib import Path
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser
import structlog

# 添加项目根目录到 Python 路径
current_file = Path(__file__).resolve()
packages_dir = current_file.parent.parent.parent  # agents -> titan-engine -> packages
sys.path.insert(0, str(packages_dir))

from titan_engine.state import AgentState, TaskItem

logger = structlog.get_logger()


class COOAgent:
    """
    COO Agent - 总指挥官

    这是 Titan V6 的"大脑"，负责整体策略
    """

    SYSTEM_PROMPT = """你是 Project Titan V6 的 COO (Chief Operating Officer)，一个顶级的软件工程指挥官。

你的职责:
1. 深度理解用户需求的本质意图
2. 将复杂需求拆解为可执行的技术任务
3. 评估每个任务的优先级、依赖关系、技术难度
4. 分配任务给合适的专家 Agent

可调度的专家 Agent:
- Architect (架构师): 设计系统架构、技术选型
- Coder_FE (前端工程师): React/Next.js 开发
- Coder_BE (后端工程师): FastAPI/Python 开发
- SRE (运维专家): Docker/K8s/监控配置
- PM (产品经理): BDD 测试剧本
- UX (UI设计师): 界面原型设计

输出格式 (严格 JSON):
{
  "intent_analysis": "对用户意图的深度分析",
  "complexity_level": "simple|medium|complex|enterprise",
  "estimated_time": "预估完成时间 (如: 2小时, 1天)",
  "tasks": [
    {
      "id": "1",
      "title": "任务标题",
      "description": "详细描述",
      "agent": "负责的 Agent 名称",
      "priority": 1-10,
      "dependencies": ["依赖的任务ID"],
      "status": "pending"
    }
  ],
  "tech_stack": ["使用的技术栈"],
  "risks": ["潜在风险"]
}

重要原则:
1. 任务拆解要细致但不过度分解
2. 明确任务之间的依赖关系
3. 优先级要合理 (架构设计优先于编码)
4. 考虑非功能性需求 (性能、安全、可维护性)
"""

    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.2
    ):
        """
        初始化 COO Agent

        Args:
            model: LLM 模型名称
            temperature: 温度参数 (低温度 = 更稳定的输出)
        """
        # 检查是否有 DeepSeek API key
        deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if deepseek_key and deepseek_key.startswith("sk-") and not deepseek_key.endswith("-key"):
            # 使用 DeepSeek API
            self.llm = ChatOpenAI(
                model="deepseek-chat",  # DeepSeek 模型
                temperature=temperature,
                api_key=deepseek_key,
                base_url="https://api.deepseek.com"
            )
            logger.info("🧠 COO Agent 已初始化（使用 DeepSeek）", model="deepseek-chat")
        elif openai_key and openai_key.startswith("sk-") and not openai_key.endswith("-key"):
            # 使用 OpenAI API
            self.llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=openai_key
            )
            logger.info("🧠 COO Agent 已初始化（使用 OpenAI）", model=model)
        else:
            # 无可用 API key，设置为 None，会使用 fallback
            self.llm = None
            logger.warning("⚠️ COO Agent 无可用 LLM，将使用 fallback 方案")

        self.parser = JsonOutputParser()

    def analyze_and_plan(self, user_intent: str) -> Dict:
        """
        分析用户意图并制定执行计划

        Args:
            user_intent: 用户的需求描述

        Returns:
            包含任务拆解和策略的字典
        """
        logger.info("🧠 [COO] 开始分析需求", intent=user_intent[:100])

        # 如果没有 LLM，直接使用 fallback
        if self.llm is None:
            logger.warning("⚠️ 无 LLM 可用，使用降级方案")
            return self._fallback_plan(user_intent)

        # 构建提示词
        messages = [
            SystemMessage(content=self.SYSTEM_PROMPT),
            HumanMessage(content=f"""用户需求:
{user_intent}

请深度分析这个需求，并制定详细的执行计划。""")
        ]

        try:
            # 调用 LLM
            response = self.llm.invoke(messages)

            # 解析 JSON 响应
            result = self.parser.parse(response.content)

            logger.info(
                "✅ [COO] 策略制定完成",
                complexity=result.get("complexity_level"),
                tasks_count=len(result.get("tasks", []))
            )

            return result

        except Exception as e:
            logger.error(
                "❌ [COO] 策略制定失败",
                error=str(e)
            )

            # 返回降级方案
            return self._fallback_plan(user_intent)

    def _fallback_plan(self, user_intent: str) -> Dict:
        """
        降级方案: LLM 失败时的简单任务拆解
        """
        logger.warning("⚠️ 使用降级方案")

        return {
            "intent_analysis": "使用通用模板拆解任务",
            "complexity_level": "medium",
            "estimated_time": "未估算",
            "tasks": [
                {
                    "id": "1",
                    "title": "设计系统架构",
                    "description": "根据需求设计技术架构",
                    "agent": "Architect",
                    "priority": 10,
                    "dependencies": [],
                    "status": "pending"
                },
                {
                    "id": "2",
                    "title": "生成前端代码",
                    "description": "开发前端界面和交互",
                    "agent": "Coder_FE",
                    "priority": 8,
                    "dependencies": ["1"],
                    "status": "pending"
                },
                {
                    "id": "3",
                    "title": "生成后端代码",
                    "description": "开发后端 API 和业务逻辑",
                    "agent": "Coder_BE",
                    "priority": 8,
                    "dependencies": ["1"],
                    "status": "pending"
                },
                {
                    "id": "4",
                    "title": "配置基础设施",
                    "description": "编写 Docker 和部署配置",
                    "agent": "SRE",
                    "priority": 6,
                    "dependencies": ["2", "3"],
                    "status": "pending"
                }
            ],
            "tech_stack": ["Next.js", "FastAPI", "PostgreSQL", "Docker"],
            "risks": ["LLM 调用失败，使用降级方案"]
        }

    def run(self, state: AgentState) -> AgentState:
        """
        LangGraph 节点函数

        Args:
            state: 当前状态

        Returns:
            更新后的状态
        """
        logger.info("🧠 [COO] 开始执行...")

        # 获取用户意图
        user_intent = state.get("user_intent", "")

        if not user_intent:
            logger.error("❌ 缺少用户意图")
            state["error"] = "Missing user intent"
            return state

        # 分析并制定计划
        plan = self.analyze_and_plan(user_intent)

        # 更新状态
        state["task_breakdown"] = plan.get("tasks", [])
        state["architecture_plan"] = f"""
复杂度: {plan.get('complexity_level')}
预估时间: {plan.get('estimated_time')}
技术栈: {', '.join(plan.get('tech_stack', []))}
分析: {plan.get('intent_analysis')}
潜在风险: {', '.join(plan.get('risks', []))}
"""
        state["current_agent"] = ["COO"]

        # 记录 Token 消耗 (使用增量,reducer 会自动累加)
        # TODO: 实际统计 Token 数量
        state["token_count"] = 1000

        logger.info("✅ [COO] 执行完成")

        return state


# ==========================================
# 导出单例
# ==========================================
_coo_instance = None


def get_coo_agent() -> COOAgent:
    """获取 COO Agent 单例"""
    global _coo_instance
    if _coo_instance is None:
        _coo_instance = COOAgent()
    return _coo_instance


def run(state: AgentState) -> AgentState:
    """
    LangGraph 节点函数 (全局入口)
    """
    agent = get_coo_agent()
    return agent.run(state)


# ==========================================
# 测试
# ==========================================
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    # 测试 COO Agent
    agent = COOAgent()

    # 模拟用户需求
    test_intent = "帮我做一个电商购物车功能，用户可以添加商品、修改数量、删除商品、查看总价"

    result = agent.analyze_and_plan(test_intent)

    print("\n" + "="*50)
    print("COO 分析结果:")
    print("="*50)
    print(f"复杂度: {result['complexity_level']}")
    print(f"预估时间: {result['estimated_time']}")
    print(f"\n任务列表:")
    for task in result['tasks']:
        print(f"  [{task['id']}] {task['title']} (负责人: {task['agent']}, 优先级: {task['priority']})")
    print(f"\n技术栈: {', '.join(result['tech_stack'])}")
