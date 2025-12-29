"""
Titan Engine - PM Agent (Product Manager)

L1.5 意图对齐层 - 产品经理

职责:
1. 根据用户需求生成 BDD 测试剧本
2. 使用 Gherkin 语法 (Given-When-Then)
3. 覆盖核心业务场景
4. 提供可执行的验收标准
"""
from typing import List, Dict
import os
import sys
from pathlib import Path
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import structlog

# 添加项目根目录到 Python 路径
current_file = Path(__file__).resolve()
packages_dir = current_file.parent.parent.parent
sys.path.insert(0, str(packages_dir))

from titan_engine.state import AgentState

logger = structlog.get_logger()


class PMAgent:
    """
    PM Agent - 产品经理

    负责将需求转化为 BDD 测试剧本 (业务验收标准)
    """

    SYSTEM_PROMPT = """你是一位精通 BDD (行为驱动开发) 的产品经理。

你的职责:
1. 将用户需求转化为 Gherkin 格式的测试场景
2. 覆盖正常流程、异常流程、边界条件
3. 确保场景可测试、可验证

Gherkin 语法规则:
```gherkin
Feature: 功能名称
  作为 [角色]
  我想要 [功能]
  以便 [价值]

  Scenario: 场景名称
    Given [前置条件]
    When [用户操作]
    Then [预期结果]
    And [额外断言]

  Scenario Outline: 参数化场景
    Given 我有 <数量> 个商品
    When 我购买
    Then 总价应该是 <总价>

    Examples:
      | 数量 | 总价 |
      | 2    | 100  |
      | 3    | 150  |
```

重要原则:
1. 每个 Feature 聚焦一个核心功能
2. Scenario 要具体、可验证
3. 使用用户语言，不要技术术语
4. 覆盖快乐路径和异常情况
5. Given 描述初始状态，When 描述动作，Then 描述结果

示例:
用户需求: "购物车功能"
输出:
```gherkin
Feature: 购物车管理
  作为一个在线购物用户
  我想要管理购物车
  以便选择想购买的商品

  Scenario: 添加商品到购物车
    Given 我在商品详情页
    And 商品 "iPhone 15" 有库存
    When 我点击 "加入购物车" 按钮
    Then 购物车数量应该增加 1
    And 我应该看到成功提示 "已添加到购物车"
    And 购物车图标应该显示数字 1

  Scenario: 购物车数量为空时
    Given 我的购物车是空的
    When 我打开购物车页面
    Then 我应该看到 "购物车为空" 的提示
    And 我应该看到 "去逛逛" 按钮
```

现在，根据用户需求生成完整的 BDD 测试剧本。
"""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.3
    ):
        """
        初始化 PM Agent

        Args:
            model: LLM 模型 (使用 mini 版本节省成本)
            temperature: 温度参数
        """
        # 检查是否有 DeepSeek API key
        deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if deepseek_key and deepseek_key.startswith("sk-") and not deepseek_key.endswith("-key"):
            # 使用 DeepSeek API
            self.llm = ChatOpenAI(
                model="deepseek-chat",
                temperature=temperature,
                api_key=deepseek_key,
                base_url="https://api.deepseek.com"
            )
            logger.info("📝 PM Agent 已初始化（使用 DeepSeek）")
        elif openai_key and openai_key.startswith("sk-") and not openai_key.endswith("-key"):
            # 使用 OpenAI API
            self.llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=openai_key
            )
            logger.info("📝 PM Agent 已初始化（使用 OpenAI）", model=model)
        else:
            # 无可用 API key
            self.llm = None
            logger.warning("⚠️ PM Agent 无可用 LLM，将使用 fallback 方案")

    def generate_bdd_spec(
        self,
        user_intent: str,
        task_breakdown: List[Dict] = None
    ) -> str:
        """
        生成 BDD 测试剧本

        Args:
            user_intent: 用户需求
            task_breakdown: COO 拆解的任务列表 (可选，提供更多上下文)

        Returns:
            Gherkin 格式的测试剧本
        """
        logger.info("📝 [PM] 开始生成 BDD 剧本")

        # 如果没有 LLM，直接使用 fallback
        if self.llm is None:
            logger.warning("⚠️ 无 LLM 可用，使用降级方案")
            return self._fallback_spec(user_intent)

        # 构建上下文
        context = f"用户需求:\n{user_intent}\n"

        if task_breakdown:
            context += "\n任务拆解:\n"
            for task in task_breakdown[:5]:  # 只取前5个任务
                context += f"- {task.get('title')}: {task.get('description', '')}\n"

        # 构建提示词
        messages = [
            SystemMessage(content=self.SYSTEM_PROMPT),
            HumanMessage(content=context)
        ]

        try:
            # 调用 LLM
            response = self.llm.invoke(messages)
            bdd_spec = response.content

            # 提取 Gherkin 代码块 (如果被包裹在 ```gherkin ... ```)
            if "```gherkin" in bdd_spec:
                bdd_spec = bdd_spec.split("```gherkin")[1].split("```")[0].strip()
            elif "```" in bdd_spec:
                bdd_spec = bdd_spec.split("```")[1].split("```")[0].strip()

            logger.info(
                "✅ [PM] BDD 剧本生成完成",
                scenarios_count=bdd_spec.count("Scenario:")
            )

            return bdd_spec

        except Exception as e:
            logger.error(
                "❌ [PM] BDD 剧本生成失败",
                error=str(e)
            )

            # 返回降级方案
            return self._fallback_spec(user_intent)

    def _fallback_spec(self, user_intent: str) -> str:
        """降级方案: 生成通用模板"""
        logger.warning("⚠️ 使用降级 BDD 模板")

        return f"""Feature: {user_intent[:50]}
  作为一个用户
  我想要使用这个功能
  以便完成我的目标

  Scenario: 基本功能测试
    Given 系统已就绪
    When 我执行核心操作
    Then 我应该看到成功结果

  Scenario: 异常情况处理
    Given 系统已就绪
    When 我输入无效数据
    Then 我应该看到错误提示
"""

    def run(self, state: AgentState) -> AgentState:
        """
        LangGraph 节点函数

        Args:
            state: 当前状态

        Returns:
            更新后的状态
        """
        logger.info("📝 [PM] 开始执行...")

        # 获取输入
        user_intent = state.get("user_intent", "")
        task_breakdown = state.get("task_breakdown", [])

        # 生成 BDD 剧本
        bdd_spec = self.generate_bdd_spec(user_intent, task_breakdown)

        # 更新状态
        state["bdd_specs"] = bdd_spec
        state["current_agent"] = ["PM"]  # 使用列表格式,支持并行执行

        # 记录 Token 消耗 (使用增量,reducer 会自动累加)
        state["token_count"] = 800

        logger.info("✅ [PM] 执行完成")

        return state


# ==========================================
# 导出单例
# ==========================================
_pm_instance = None


def get_pm_agent() -> PMAgent:
    """获取 PM Agent 单例"""
    global _pm_instance
    if _pm_instance is None:
        _pm_instance = PMAgent()
    return _pm_instance


def run(state: AgentState) -> AgentState:
    """
    LangGraph 节点函数 (全局入口)
    """
    agent = get_pm_agent()
    return agent.run(state)


# ==========================================
# 测试
# ==========================================
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    # 测试 PM Agent
    agent = PMAgent()

    test_intent = "实现一个电商购物车功能，支持添加商品、修改数量、删除商品、计算总价"

    bdd_spec = agent.generate_bdd_spec(test_intent)

    print("\n" + "="*50)
    print("BDD 测试剧本:")
    print("="*50)
    print(bdd_spec)
