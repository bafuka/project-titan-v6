#!/usr/bin/env python3
"""
完整工作流测试 - 从用户输入到审核批准
"""
import asyncio
import websockets
import json
import requests
import time

async def test_workflow():
    """测试完整工作流"""

    print("🧪 开始测试完整工作流")
    print("=" * 50)

    session_id = None
    review_received = False

    # 连接 WebSocket
    uri = "ws://localhost:8080/ws/chat"
    print(f"📡 连接到: {uri}")

    async with websockets.connect(uri) as websocket:
        # 接收欢迎消息
        welcome = await websocket.recv()
        print(f"📥 欢迎消息: {json.loads(welcome)}")

        # 发送用户请求
        user_message = "实现用户登录功能"
        print(f"\n📤 发送用户请求: {user_message}")
        await websocket.send(json.dumps({"message": user_message}))

        # 接收消息直到人类审核
        print("\n📊 接收工作流事件:")
        print("-" * 50)

        while True:
            try:
                message = await asyncio.wait_for(websocket.recv(), timeout=120.0)
                data = json.loads(message)

                msg_type = data.get("type")
                content = data.get("content") or data.get("message", "")

                # 保存 session_id
                if data.get("session_id"):
                    session_id = data["session_id"]
                    print(f"✅ Session ID: {session_id}")

                # 打印事件
                if msg_type == "agent":
                    agent = data.get("agent", "Unknown")
                    print(f"🤖 {agent}: {content}")
                elif msg_type == "review_required":
                    print(f"🚦 {content}")
                    review_received = True
                    break
                elif msg_type == "system":
                    print(f"📢 系统: {content}")
                elif msg_type == "error":
                    print(f"❌ 错误: {content}")
                    return

            except asyncio.TimeoutError:
                print("⏰ 等待超时")
                break
            except websockets.exceptions.ConnectionClosed:
                print("🔌 连接已关闭")
                break

        print("-" * 50)

        if not review_received:
            print("❌ 未收到审核请求")
            return

        if not session_id:
            print("❌ 未获取到 session_id")
            return

        # 等待 2 秒
        print("\n⏳ 等待 2 秒后批准...")
        time.sleep(2)

        # 调用审核 API
        print(f"\n📤 调用审核 API (批准)")
        url = f"http://localhost:8080/api/v1/approval/{session_id}"
        payload = {"approved": True, "feedback": ""}

        print(f"   URL: {url}")
        print(f"   Payload: {payload}")

        response = requests.post(url, json=payload, timeout=300)

        print(f"📥 响应状态: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"📥 响应数据: {result}")
            print(f"\n✅ 审核 API 调用成功")
            print(f"   - Session ID: {result.get('session_id')}")
            print(f"   - Approved: {result.get('approved')}")
            print(f"   - Events: {result.get('events')}")
        else:
            print(f"❌ 审核 API 失败: {response.status_code}")
            print(f"   响应: {response.text}")

if __name__ == "__main__":
    print("🚀 Titan V6 完整工作流测试")
    print("=" * 50)
    asyncio.run(test_workflow())
    print("\n✅ 测试完成")
