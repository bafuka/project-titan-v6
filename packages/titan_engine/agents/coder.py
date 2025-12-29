"""
Titan Engine - Coder Agent

L2 生产层 - 编码专家

职责:
1. 根据 UI 原型和 BDD 剧本生成实际代码
2. 生成前端 (React/Next.js) 和后端 (FastAPI) 代码
3. 确保代码质量、可维护性、安全性
4. 生成完整的文件结构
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
packages_dir = current_file.parent.parent.parent
sys.path.insert(0, str(packages_dir))

from titan_engine.state import AgentState

logger = structlog.get_logger()


class CoderAgent:
    """
    Coder Agent - 编码专家

    负责生成生产级别的代码
    """

    SYSTEM_PROMPT = """你是一位顶级的全栈工程师，精通现代 Web 开发技术。

技术栈:
- 前端: React 18, Next.js 14 (App Router), TypeScript, TailwindCSS
- 后端: FastAPI, Python 3.11+, SQLAlchemy, Pydantic
- 数据库: PostgreSQL
- 工具: Docker, pytest, ESLint

你的职责:
1. 根据 UI 原型和 BDD 剧本生成完整的代码
2. 生成前端组件、后端 API、数据模型
3. 确保代码遵循最佳实践
4. 添加错误处理和验证
5. 编写清晰的注释

代码质量要求:
1. 类型安全: 使用 TypeScript 类型和 Pydantic 模型
2. 错误处理: try-catch, HTTP 错误码
3. 验证: 输入验证、边界检查
4. 安全性: 防止 SQL 注入、XSS 攻击
5. 可测试性: 函数单一职责，易于测试
6. 可维护性: 清晰的命名、适当的注释

输出格式 (严格 JSON):
{
  "files": {
    "frontend/components/ShoppingCart.tsx": "// React 组件代码...",
    "frontend/app/cart/page.tsx": "// Next.js 页面代码...",
    "backend/routers/cart.py": "# FastAPI 路由代码...",
    "backend/models/cart.py": "# SQLAlchemy 模型代码...",
    "backend/schemas/cart.py": "# Pydantic Schema 代码..."
  },
  "dependencies": {
    "frontend": ["@types/react", "axios"],
    "backend": ["sqlalchemy", "pydantic"]
  },
  "setup_instructions": "运行步骤..."
}

重要原则:
1. 代码要完整、可运行
2. 不要使用占位符 (// TODO, pass)
3. 实现完整的 CRUD 逻辑
4. 前后端要对应 (API 路由与前端调用一致)
5. 使用现代化的模式 (async/await, hooks)

现在，根据用户需求、UI 原型、BDD 剧本生成完整的代码。
"""

    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.2
    ):
        """
        初始化 Coder Agent

        Args:
            model: LLM 模型 (使用 GPT-4o 获得更高质量代码)
            temperature: 温度参数 (低温 = 更稳定的代码)
        """
        # 检查是否有 DeepSeek API key
        deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if deepseek_key and deepseek_key.startswith("sk-") and not deepseek_key.endswith("-key"):
            # 使用 DeepSeek API（DeepSeek-Coder 在代码生成方面表现出色）
            self.llm = ChatOpenAI(
                model="deepseek-chat",
                temperature=temperature,
                api_key=deepseek_key,
                base_url="https://api.deepseek.com"
            )
            logger.info("💻 Coder Agent 已初始化（使用 DeepSeek）")
        elif openai_key and openai_key.startswith("sk-") and not openai_key.endswith("-key"):
            # 使用 OpenAI API
            self.llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=openai_key
            )
            logger.info("💻 Coder Agent 已初始化（使用 OpenAI）", model=model)
        else:
            # 无可用 API key
            self.llm = None
            logger.warning("⚠️ Coder Agent 无可用 LLM，将使用 fallback 方案")

        self.parser = JsonOutputParser()

    def generate_code(
        self,
        user_intent: str,
        ui_prototype: str = None,
        bdd_specs: str = None,
        architecture_plan: str = None
    ) -> Dict[str, str]:
        """
        生成代码

        Args:
            user_intent: 用户需求
            ui_prototype: UI 原型代码
            bdd_specs: BDD 测试剧本
            architecture_plan: 架构方案

        Returns:
            {文件路径: 代码内容}
        """
        logger.info("💻 [Coder] 开始生成代码")

        # 如果没有 LLM，直接使用 fallback
        if self.llm is None:
            logger.warning("⚠️ 无 LLM 可用，使用降级方案")
            return self._fallback_code(user_intent)

        # 构建上下文
        context = f"""用户需求:
{user_intent}

"""

        if ui_prototype:
            context += f"""UI 原型:
```tsx
{ui_prototype[:1000]}  # 限制长度
```

"""

        if bdd_specs:
            context += f"""BDD 测试剧本:
```gherkin
{bdd_specs[:800]}  # 限制长度
```

"""

        if architecture_plan:
            context += f"""架构方案:
{architecture_plan[:500]}

"""

        context += """请生成完整的前后端代码，包括:
1. 前端 React 组件和页面
2. 后端 FastAPI 路由和数据模型
3. 必要的依赖列表

以 JSON 格式输出。"""

        # 构建提示词
        messages = [
            SystemMessage(content=self.SYSTEM_PROMPT),
            HumanMessage(content=context)
        ]

        try:
            # 调用 LLM
            response = self.llm.invoke(messages)

            # 解析 JSON 响应
            result = self.parser.parse(response.content)

            files = result.get("files", {})

            logger.info(
                "✅ [Coder] 代码生成完成",
                files_count=len(files)
            )

            return files

        except Exception as e:
            logger.error(
                "❌ [Coder] 代码生成失败",
                error=str(e)
            )

            # 返回降级方案
            return self._fallback_code(user_intent)

    def _fallback_code(self, user_intent: str) -> Dict[str, str]:
        """降级方案: 生成基础代码模板"""
        logger.warning("⚠️ 使用降级代码模板")

        return {
            "frontend/components/Feature.tsx": """'use client'

import { useState } from 'react'

export default function Feature() {
  const [data, setData] = useState([])

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold">Feature</h1>
      <p>实现功能: {user_intent}</p>
    </div>
  )
}
""",
            "backend/routers/feature.py": """from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/feature", tags=["feature"])

class Item(BaseModel):
    name: str
    value: int

@router.get("/")
async def list_items():
    return {"items": []}

@router.post("/")
async def create_item(item: Item):
    return {"message": "Item created", "item": item}
"""
        }

    def run(self, state: AgentState) -> AgentState:
        """
        LangGraph 节点函数

        Args:
            state: 当前状态

        Returns:
            更新后的状态
        """
        logger.info("💻 [Coder] 开始执行...")

        # 获取输入
        user_intent = state.get("user_intent", "")
        ui_prototype = state.get("ui_prototype", "")
        bdd_specs = state.get("bdd_specs", "")
        architecture_plan = state.get("architecture_plan", "")

        # 生成代码
        code_files = self.generate_code(
            user_intent,
            ui_prototype,
            bdd_specs,
            architecture_plan
        )

        # 更新状态
        state["code_files"] = code_files
        state["current_agent"] = ["Coder"]

        # 记录 Token 消耗 (使用增量,reducer 会自动累加)
        state["token_count"] = 3000

        logger.info("✅ [Coder] 执行完成")

        return state


# ==========================================
# 导出单例
# ==========================================
_coder_instance = None


def get_coder_agent() -> CoderAgent:
    """获取 Coder Agent 单例"""
    global _coder_instance
    if _coder_instance is None:
        _coder_instance = CoderAgent()
    return _coder_instance


def run(state: AgentState) -> AgentState:
    """
    LangGraph 节点函数 (全局入口)
    """
    agent = get_coder_agent()
    return agent.run(state)


# ==========================================
# 测试
# ==========================================
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    # 测试 Coder Agent
    agent = CoderAgent()

    test_intent = "实现一个购物车功能，支持添加商品、修改数量、计算总价"

    code_files = agent.generate_code(test_intent)

    print("\n" + "="*50)
    print("生成的代码文件:")
    print("="*50)
    for filepath, code in code_files.items():
        print(f"\n📄 {filepath}:")
        print(code[:200] + "..." if len(code) > 200 else code)
