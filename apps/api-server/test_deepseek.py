"""
直接测试 DeepSeek API 调用
"""
import sys
from pathlib import Path

# 添加 packages 到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "packages"))

# 从项目根目录加载 .env 文件
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

print("=" * 60)
print("🧪 测试 DeepSeek API")
print("=" * 60)

# 检查 API key
deepseek_key = os.getenv("DEEPSEEK_API_KEY", "")
print(f"\n✓ DEEPSEEK_API_KEY: {deepseek_key[:20]}... (长度: {len(deepseek_key)})")

# 创建 LLM 客户端
print("\n📡 连接 DeepSeek API...")
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0.7,
    api_key=deepseek_key,
    base_url="https://api.deepseek.com"
)

# 测试调用
print("💬 发送测试消息...")
try:
    response = llm.invoke([
        HumanMessage(content="请用一句话介绍你自己")
    ])

    print("\n✅ DeepSeek API 调用成功！")
    print(f"\n回复: {response.content}")
    print("\n" + "=" * 60)

except Exception as e:
    print(f"\n❌ 调用失败: {str(e)}")
    import traceback
    traceback.print_exc()
