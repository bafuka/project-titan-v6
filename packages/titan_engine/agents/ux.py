"""
Titan Engine - UX Agent (UI/UX Designer)

L1.5 意图对齐层 - UI/UX 专家

职责:
1. 根据用户需求生成 UI 原型代码
2. 使用 React + Next.js 14 + TailwindCSS
3. 生成可视化、可交互的原型
4. 提供响应式设计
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


class UXAgent:
    """
    UX Agent - UI/UX 设计师

    负责生成 React 原型代码 (用于人类视觉验收)
    """

    SYSTEM_PROMPT = """你是一位精通现代前端技术的 UI/UX 设计师。

技术栈:
- React 18 + Next.js 14 (App Router)
- TailwindCSS (原子化 CSS)
- TypeScript
- Shadcn/ui (可选组件库)

你的职责:
1. 根据用户需求生成 React 组件原型代码
2. 代码要清晰、简洁、美观
3. 使用 TailwindCSS 实现响应式设计
4. 包含必要的交互逻辑 (useState)
5. 确保可访问性 (a11y)

设计原则:
1. 简洁至上: 不要过度设计
2. 响应式: 支持手机、平板、桌面
3. 可访问性: 使用语义化 HTML
4. 交互反馈: 按钮要有 hover、loading 状态
5. 错误处理: 显示错误信息

代码规范:
```tsx
'use client'

import { useState } from 'react'

export default function ComponentName() {
  const [state, setState] = useState()

  const handleAction = () => {
    // 业务逻辑
  }

  return (
    <div className="container mx-auto p-4 max-w-4xl">
      {/* 主要内容 */}
      <h1 className="text-3xl font-bold mb-6">标题</h1>

      {/* 卡片布局 */}
      <div className="bg-white rounded-lg shadow-md p-6">
        {/* 内容 */}
      </div>

      {/* 按钮 */}
      <button className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition">
        操作
      </button>
    </div>
  )
}
```

重要:
1. 只生成单个组件的代码，不要生成完整项目结构
2. 使用 'use client' 指令 (因为有交互)
3. 代码要完整、可运行
4. 添加必要的注释
5. 使用现代化的 UI 模式 (卡片、网格、Flex)

现在，根据用户需求生成 UI 原型代码。
"""

    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.4
    ):
        """
        初始化 UX Agent

        Args:
            model: LLM 模型 (使用 GPT-4o 获得更好的代码质量)
            temperature: 温度参数 (稍高以获得创造性)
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
            logger.info("🎨 UX Agent 已初始化（使用 DeepSeek）")
        elif openai_key and openai_key.startswith("sk-") and not openai_key.endswith("-key"):
            # 使用 OpenAI API
            self.llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=openai_key
            )
            logger.info("🎨 UX Agent 已初始化（使用 OpenAI）", model=model)
        else:
            # 无可用 API key
            self.llm = None
            logger.warning("⚠️ UX Agent 无可用 LLM，将使用 fallback 方案")

    def generate_ui_prototype(
        self,
        user_intent: str,
        bdd_specs: str = None
    ) -> str:
        """
        生成 UI 原型代码

        Args:
            user_intent: 用户需求
            bdd_specs: BDD 测试剧本 (可选，提供更多上下文)

        Returns:
            React/TSX 代码
        """
        logger.info("🎨 [UX] 开始生成 UI 原型")

        # 如果没有 LLM，直接使用 fallback
        if self.llm is None:
            logger.warning("⚠️ 无 LLM 可用，使用降级方案")
            return self._fallback_ui(user_intent)

        # 构建上下文
        context = f"用户需求:\n{user_intent}\n"

        if bdd_specs:
            # 提取关键场景 (避免上下文过长)
            scenarios = []
            for line in bdd_specs.split('\n'):
                if 'Scenario:' in line:
                    scenarios.append(line.strip())

            if scenarios:
                context += "\n核心场景:\n" + "\n".join(scenarios[:5])

        context += "\n\n请生成对应的 React 组件代码。"

        # 构建提示词
        messages = [
            SystemMessage(content=self.SYSTEM_PROMPT),
            HumanMessage(content=context)
        ]

        try:
            # 调用 LLM
            response = self.llm.invoke(messages)
            ui_code = response.content

            # 提取代码块 (如果被包裹在 ```tsx ... ```)
            if "```tsx" in ui_code:
                ui_code = ui_code.split("```tsx")[1].split("```")[0].strip()
            elif "```typescript" in ui_code:
                ui_code = ui_code.split("```typescript")[1].split("```")[0].strip()
            elif "```" in ui_code:
                ui_code = ui_code.split("```")[1].split("```")[0].strip()

            logger.info(
                "✅ [UX] UI 原型生成完成",
                lines=len(ui_code.split('\n'))
            )

            return ui_code

        except Exception as e:
            logger.error(
                "❌ [UX] UI 原型生成失败",
                error=str(e)
            )

            # 返回降级方案
            return self._fallback_ui(user_intent)

    def _fallback_ui(self, user_intent: str) -> str:
        """降级方案: 生成通用模板"""
        logger.warning("⚠️ 使用降级 UI 模板")

        component_name = "FeatureComponent"

        return f"""'use client'

import {{ useState }} from 'react'

export default function {component_name}() {{
  const [loading, setLoading] = useState(false)

  const handleAction = () => {{
    setLoading(true)
    // TODO: 实现业务逻辑
    setTimeout(() => setLoading(false), 1000)
  }}

  return (
    <div className="container mx-auto p-4 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">
        {user_intent[:50]}
      </h1>

      <div className="bg-white rounded-lg shadow-md p-6">
        <p className="text-gray-600 mb-4">
          这是一个自动生成的原型组件。
        </p>

        <button
          onClick={{handleAction}}
          disabled={{loading}}
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition"
        >
          {{loading ? '处理中...' : '执行操作'}}
        </button>
      </div>
    </div>
  )
}}
"""

    def run(self, state: AgentState) -> AgentState:
        """
        LangGraph 节点函数

        Args:
            state: 当前状态

        Returns:
            更新后的状态
        """
        logger.info("🎨 [UX] 开始执行...")

        # 获取输入
        user_intent = state.get("user_intent", "")
        bdd_specs = state.get("bdd_specs", "")

        # 生成 UI 原型
        ui_prototype = self.generate_ui_prototype(user_intent, bdd_specs)

        # 更新状态
        state["ui_prototype"] = ui_prototype
        state["current_agent"] = ["UX"]  # 使用列表格式,支持并行执行

        # 记录 Token 消耗 (使用增量,reducer 会自动累加)
        state["token_count"] = 1500

        logger.info("✅ [UX] 执行完成")

        return state


# ==========================================
# 导出单例
# ==========================================
_ux_instance = None


def get_ux_agent() -> UXAgent:
    """获取 UX Agent 单例"""
    global _ux_instance
    if _ux_instance is None:
        _ux_instance = UXAgent()
    return _ux_instance


def run(state: AgentState) -> AgentState:
    """
    LangGraph 节点函数 (全局入口)
    """
    agent = get_ux_agent()
    return agent.run(state)


# ==========================================
# 测试
# ==========================================
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    # 测试 UX Agent
    agent = UXAgent()

    test_intent = "实现一个电商购物车页面，显示商品列表、数量调整、总价计算"

    ui_code = agent.generate_ui_prototype(test_intent)

    print("\n" + "="*50)
    print("UI 原型代码:")
    print("="*50)
    print(ui_code)
