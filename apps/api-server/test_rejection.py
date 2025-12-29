#!/usr/bin/env python3
"""
场景 1: 拒绝场景测试 - 验证审核拒绝后返回 PM 重新生成
"""
import asyncio
import websockets
import json
import requests
import time

async def test_rejection_workflow():
    """测试拒绝后返回 PM 重新生成"""

    print("=" * 70)
    print("🧪 测试场景 1: 审核拒绝 - 应该返回 PM 重新生成")
    print("=" * 70)

    session_id = None
    uri = "ws://localhost:8080/ws/chat"

    # 第一阶段：运行到审核节点
    print("\n📤 第一阶段: 发送请求并等待审核...")
    print("-" * 70)

    async with websockets.connect(uri) as websocket:
        await websocket.recv()  # 欢迎消息

        # 发送请求
        await websocket.send(json.dumps({"message": "实现文件上传功能"}))

        # 接收到审核节点
        while True:
            try:
                message = await asyncio.wait_for(websocket.recv(), timeout=300.0)
                data = json.loads(message)

                if data.get("session_id") and not session_id:
                    session_id = data["session_id"]
                    print(f"✅ Session ID: {session_id[:16]}...")

                msg_type = data.get("type")
                if msg_type == "agent":
                    agent = data.get("agent", "Unknown")
                    print(f"   🤖 {agent}")
                elif msg_type == "review_required":
                    print(f"   🚦 到达人类审核")
                    break

            except asyncio.TimeoutError:
                print("⏰ 超时")
                return False
            except websockets.exceptions.ConnectionClosed:
                print("🔌 连接关闭")
                return False

    print("-" * 70)

    if not session_id:
        print("❌ 未获取到 session_id")
        return False

    # 第二阶段：拒绝审核
    print("\n❌ 第二阶段: 拒绝审核...")
    print("-" * 70)

    url = f"http://localhost:8080/api/v1/approval/{session_id}"
    payload = {
        "approved": False,
        "feedback": "UI 设计不够简洁，请重新设计更现代化的界面"
    }

    print(f"📤 POST {url}")
    print(f"📦 Feedback: {payload['feedback']}")
    print()

    try:
        start_time = time.time()
        response = requests.post(url, json=payload, timeout=300)
        elapsed = time.time() - start_time

        print(f"📥 状态码: {response.status_code}")
        print(f"⏱️  耗时: {elapsed:.2f}秒")

        if response.status_code == 200:
            result = response.json()
            print(f"📥 响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            print()

            # 验证
            checks = [
                ("Session ID 匹配", result.get("session_id") == session_id),
                ("Approved 为 False", result.get("approved") == False),
                ("Status 正确", result.get("status") == "已拒绝"),
            ]

            all_passed = True
            print("🔍 验证结果:")
            for check_name, passed in checks:
                status = "✅" if passed else "❌"
                print(f"   {status} {check_name}")
                if not passed:
                    all_passed = False

            # 等待看服务器日志
            print("\n⏳ 等待10秒查看服务器日志...")
            time.sleep(10)

            return all_passed
        else:
            print(f"❌ API 调用失败: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_logs_for_rejection():
    """提示检查服务器日志"""
    print("\n" + "=" * 70)
    print("📋 请检查服务器日志，确认拒绝后的执行:")
    print("=" * 70)
    print()
    print("应该看到:")
    print("  1. 📝 收到审核请求 (approved=False)")
    print("  2. 🔄 继续执行工作流")
    print("  3. 📝 [PM] 撰写测试剧本... ← 返回 PM 重新生成！")
    print("  4. 🎨 [UX] 绘制 UI 原型...")
    print("  5. 🚦 [Human Gate] 等待人类审核...")
    print()
    print("验证点:")
    print("  - ✅ 应该重新执行 PM 和 UX")
    print("  - ✅ 应该再次到达审核节点")
    print("  - ❌ 不应该执行 Architect、Coder 等后续节点")
    print("=" * 70)

if __name__ == "__main__":
    print("🚀 拒绝场景测试")
    result = asyncio.run(test_rejection_workflow())

    print("\n" + "=" * 70)
    if result:
        print("✅ 拒绝场景测试通过")
    else:
        print("❌ 拒绝场景测试失败")
    print("=" * 70)

    check_logs_for_rejection()
