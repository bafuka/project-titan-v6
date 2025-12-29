"""
测试 Titan V6 工作流
"""
import asyncio
import sys
from pathlib import Path

# 添加 packages 到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "packages"))

# 从项目根目录加载 .env 文件
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

from titan_engine_integration import get_engine


async def test_workflow():
    """测试完整工作流"""
    print("\n" + "="*60)
    print("🧪 测试 Titan V6 工作流")
    print("="*60 + "\n")

    engine = get_engine()

    # 测试请求
    user_request = "帮我做一个购物车功能"
    print(f"📥 用户请求: {user_request}\n")

    try:
        async for event in engine.process_request(user_request):
            event_type = event.get("type")
            message = event.get("message", "")

            if event_type == "workflow_start":
                print(f"\n🚀 {message}")

            elif event_type == "agent_update":
                agent = event.get("agent", "Unknown")
                print(f"\n{message}")

                # 打印数据（如果有）
                data = event.get("data")
                if data:
                    if isinstance(data, str):
                        # 对于长字符串，只显示前200字符
                        if len(data) > 200:
                            print(f"   数据预览: {data[:200]}...")
                        else:
                            print(f"   数据: {data}")
                    elif isinstance(data, list):
                        print(f"   数据: {len(data)} 项")
                        if data:
                            print(f"   示例: {data[0] if len(data) > 0 else 'N/A'}")
                    else:
                        print(f"   数据: {data}")

            elif event_type == "human_review_required":
                print(f"\n🚦 {message}")
                print("\n" + "-"*60)
                print("📋 任务拆解:")
                for task in event.get("task_breakdown", []):
                    print(f"   • [{task.get('id')}] {task.get('title')}")

                print("\n📝 BDD 剧本:")
                bdd = event.get("bdd_specs", "")
                print(f"   {bdd[:300]}..." if len(bdd) > 300 else f"   {bdd}")

                print("\n🎨 UI 原型:")
                ui = event.get("ui_prototype", "")
                print(f"   {ui[:300]}..." if len(ui) > 300 else f"   {ui}")
                print("-"*60)

            elif event_type == "workflow_complete":
                print(f"\n✅ {message}")

            elif event_type == "error":
                print(f"\n❌ 错误: {message}")

        print("\n" + "="*60)
        print("✅ 测试完成")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_workflow())
