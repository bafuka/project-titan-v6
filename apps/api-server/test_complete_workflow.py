#!/usr/bin/env python3
"""
完整的审核流程测试 - 包括批准和拒绝场景
"""
import asyncio
import websockets
import json
import requests
import time
from typing import Dict, List

class WorkflowTester:
    def __init__(self):
        self.ws_uri = "ws://localhost:8080/ws/chat"
        self.api_base = "http://localhost:8080"
        self.session_id = None
        self.events = []

    async def test_approve_workflow(self):
        """测试批准场景"""
        print("\n" + "=" * 60)
        print("🧪 测试场景 1: 审核批准")
        print("=" * 60)

        await self._run_to_review("实现一个待办事项列表")

        if not self.session_id:
            print("❌ 未获取到 session_id")
            return False

        # 批准
        print(f"\n✅ 批准审核...")
        result = await self._approve(True, "")

        if not result:
            return False

        print(f"\n📊 审核后执行的节点:")
        print(f"   - Events: {result.get('events')}")
        print(f"   - Status: {result.get('status')}")

        # 等待一下看服务器日志
        await asyncio.sleep(5)

        return True

    async def test_reject_workflow(self):
        """测试拒绝场景"""
        print("\n" + "=" * 60)
        print("🧪 测试场景 2: 审核拒绝")
        print("=" * 60)

        await self._run_to_review("实现用户注册功能")

        if not self.session_id:
            print("❌ 未获取到 session_id")
            return False

        # 拒绝并提供反馈
        print(f"\n❌ 拒绝审核（要求重新生成）...")
        result = await self._approve(False, "UI 设计需要更简洁，请重新生成")

        if not result:
            return False

        print(f"\n📊 拒绝后的执行:")
        print(f"   - Events: {result.get('events')}")
        print(f"   - Status: {result.get('status')}")

        await asyncio.sleep(5)

        return True

    async def _run_to_review(self, user_message: str):
        """运行工作流直到人类审核节点"""
        self.session_id = None
        self.events = []

        print(f"\n📤 发送请求: {user_message}")
        print("-" * 60)

        async with websockets.connect(self.ws_uri) as websocket:
            # 接收欢迎消息
            await websocket.recv()

            # 发送请求
            await websocket.send(json.dumps({"message": user_message}))

            # 接收事件直到人类审核
            while True:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=300.0)  # 5分钟超时
                    data = json.loads(message)

                    self.events.append(data)

                    # 提取 session_id
                    if data.get("session_id") and not self.session_id:
                        self.session_id = data["session_id"]
                        print(f"✅ Session ID: {self.session_id[:16]}...")

                    # 打印事件
                    msg_type = data.get("type")
                    if msg_type == "agent":
                        agent = data.get("agent", "Unknown")
                        print(f"   🤖 {agent}")
                    elif msg_type == "review_required":
                        print(f"   🚦 到达人类审核")
                        break
                    elif msg_type == "error":
                        print(f"   ❌ 错误: {data.get('content')}")
                        return

                except asyncio.TimeoutError:
                    print("⏰ 等待超时")
                    break
                except websockets.exceptions.ConnectionClosed:
                    print("🔌 连接已关闭")
                    break

        print("-" * 60)

    async def _approve(self, approved: bool, feedback: str) -> Dict:
        """调用审核 API"""
        url = f"{self.api_base}/api/v1/approval/{self.session_id}"
        payload = {"approved": approved, "feedback": feedback}

        try:
            response = requests.post(url, json=payload, timeout=300)

            if response.status_code == 200:
                result = response.json()
                status = "✅ 批准" if approved else "❌ 拒绝"
                print(f"{status} API 调用成功")
                return result
            else:
                print(f"❌ API 调用失败: {response.status_code}")
                return None

        except Exception as e:
            print(f"❌ 错误: {e}")
            return None

    async def verify_session_continuity(self):
        """验证会话连续性 - 确保 session_id 在所有事件中存在"""
        print("\n" + "=" * 60)
        print("🧪 测试场景 3: Session ID 连续性验证")
        print("=" * 60)

        await self._run_to_review("实现搜索功能")

        # 检查所有重要事件是否包含 session_id
        important_types = ["agent", "review_required", "workflow_complete"]
        missing_session = []

        for event in self.events:
            event_type = event.get("type")
            if event_type in important_types and not event.get("session_id"):
                missing_session.append(event)

        if missing_session:
            print(f"\n❌ 发现 {len(missing_session)} 个事件缺少 session_id:")
            for event in missing_session:
                print(f"   - Type: {event.get('type')}")
            return False
        else:
            print(f"\n✅ 所有重要事件都包含 session_id")
            return True

async def main():
    """运行所有测试"""
    print("🚀 Titan V6 审核流程完整测试")
    print("=" * 60)

    tester = WorkflowTester()

    results = []

    # 测试 1: 批准场景
    try:
        result = await tester.test_approve_workflow()
        results.append(("批准场景", result))
    except Exception as e:
        print(f"❌ 批准场景测试失败: {e}")
        results.append(("批准场景", False))

    # 等待
    await asyncio.sleep(3)

    # 测试 2: 拒绝场景
    try:
        result = await tester.test_reject_workflow()
        results.append(("拒绝场景", result))
    except Exception as e:
        print(f"❌ 拒绝场景测试失败: {e}")
        results.append(("拒绝场景", False))

    # 等待
    await asyncio.sleep(3)

    # 测试 3: Session 连续性
    try:
        result = await tester.verify_session_continuity()
        results.append(("Session 连续性", result))
    except Exception as e:
        print(f"❌ Session 连续性测试失败: {e}")
        results.append(("Session 连续性", False))

    # 输出测试结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)

    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status}  {test_name}")

    all_passed = all(result for _, result in results)

    print("=" * 60)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败，请检查日志")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
