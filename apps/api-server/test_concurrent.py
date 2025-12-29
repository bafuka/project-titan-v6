#!/usr/bin/env python3
"""
场景 2: 并发场景测试 - 测试多个会话同时审核
"""
import asyncio
import websockets
import json
import requests
from typing import List, Dict

class ConcurrentWorkflowTester:
    """并发工作流测试器"""

    def __init__(self):
        self.ws_uri = "ws://localhost:8080/ws/chat"
        self.api_base = "http://localhost:8080"

    async def create_workflow_to_review(self, request: str, index: int) -> Dict:
        """创建一个工作流并运行到审核节点"""
        print(f"\n[会话 {index}] 启动: {request}")

        session_id = None

        try:
            async with websockets.connect(self.ws_uri) as websocket:
                await websocket.recv()  # 欢迎消息

                # 发送请求
                await websocket.send(json.dumps({"message": request}))

                # 接收到审核节点
                while True:
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=300.0)
                        data = json.loads(message)

                        if data.get("session_id") and not session_id:
                            session_id = data["session_id"]
                            print(f"[会话 {index}] Session ID: {session_id[:16]}...")

                        msg_type = data.get("type")
                        if msg_type == "review_required":
                            print(f"[会话 {index}] ✅ 到达审核节点")
                            return {
                                "index": index,
                                "request": request,
                                "session_id": session_id,
                                "status": "review_ready"
                            }

                    except asyncio.TimeoutError:
                        print(f"[会话 {index}] ⏰ 超时")
                        return None
                    except websockets.exceptions.ConnectionClosed:
                        print(f"[会话 {index}] 🔌 连接关闭")
                        return None

        except Exception as e:
            print(f"[会话 {index}] ❌ 错误: {e}")
            return None

    async def approve_workflow(self, session_id: str, index: int, approved: bool) -> Dict:
        """审核工作流"""
        url = f"{self.api_base}/api/v1/approval/{session_id}"
        payload = {"approved": approved, "feedback": ""}

        print(f"[会话 {index}] {'✅ 批准' if approved else '❌ 拒绝'} - 调用 API...")

        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: requests.post(url, json=payload, timeout=300)
            )

            if response.status_code == 200:
                result = response.json()
                print(f"[会话 {index}] API 响应: events={result.get('events')}")
                return result
            else:
                print(f"[会话 {index}] API 失败: {response.status_code}")
                return None

        except Exception as e:
            print(f"[会话 {index}] 错误: {e}")
            return None

async def test_concurrent_workflows():
    """测试并发工作流"""

    print("=" * 70)
    print("🧪 测试场景 2: 并发场景 - 多个会话同时审核")
    print("=" * 70)

    tester = ConcurrentWorkflowTester()

    # 第一阶段：并发创建3个工作流
    print("\n📤 第一阶段: 并发创建 3 个工作流...")
    print("-" * 70)

    requests_list = [
        "实现用户个人中心",
        "实现订单管理系统",
        "实现评论功能"
    ]

    # 并发启动3个工作流
    tasks = [
        tester.create_workflow_to_review(req, i)
        for i, req in enumerate(requests_list, 1)
    ]

    workflows = await asyncio.gather(*tasks)

    # 过滤成功的工作流
    successful_workflows = [w for w in workflows if w is not None and w.get("session_id")]

    print(f"\n✅ 成功创建 {len(successful_workflows)}/{len(requests_list)} 个工作流")
    print("-" * 70)

    if len(successful_workflows) == 0:
        print("❌ 没有成功的工作流")
        return False

    # 第二阶段：同时审核所有工作流
    print("\n📤 第二阶段: 并发审核所有工作流...")
    print("-" * 70)

    approval_tasks = [
        tester.approve_workflow(
            w["session_id"],
            w["index"],
            i % 2 == 0  # 交替批准/拒绝
        )
        for i, w in enumerate(successful_workflows)
    ]

    results = await asyncio.gather(*approval_tasks)

    # 验证结果
    print("\n🔍 验证结果:")
    print("-" * 70)

    success_count = sum(1 for r in results if r is not None)

    for i, (workflow, result) in enumerate(zip(successful_workflows, results), 1):
        if result:
            status = "✅" if result.get("approved") else "❌"
            print(f"   [{workflow['index']}] {status} {workflow['request'][:30]}... - events={result.get('events')}")
        else:
            print(f"   [{workflow['index']}] ❌ {workflow['request'][:30]}... - 审核失败")

    print("-" * 70)
    print(f"✅ 成功审核: {success_count}/{len(successful_workflows)}")

    # 等待服务器处理
    print("\n⏳ 等待10秒查看服务器日志...")
    await asyncio.sleep(10)

    return success_count == len(successful_workflows)

async def main():
    """主函数"""
    print("🚀 并发场景测试")

    try:
        result = await test_concurrent_workflows()

        print("\n" + "=" * 70)
        if result:
            print("✅ 并发测试通过")
        else:
            print("❌ 并发测试失败")
        print("=" * 70)

        # 提示
        print("\n📋 请检查服务器日志:")
        print("-" * 70)
        print("应该看到:")
        print("  - 多个会话的 Session ID")
        print("  - 多个审核请求同时处理")
        print("  - 每个会话独立执行后续节点")
        print("  - 没有会话状态混淆")
        print("=" * 70)

    except Exception as e:
        print(f"❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
