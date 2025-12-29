#!/usr/bin/env python3
"""
测试审核流程
"""
import asyncio
import requests
import json

async def test_approval_api():
    """测试审核 API"""

    # 模拟一个会话 ID
    test_session_id = "85024e4f-742a-445f-9e63-064ff608e578"

    print(f"🧪 测试审核 API")
    print(f"📋 Session ID: {test_session_id}")

    # 发送审核请求
    url = f"http://localhost:8080/api/v1/approval/{test_session_id}"
    payload = {
        "approved": True,
        "feedback": ""
    }

    print(f"📤 发送审核请求: {url}")
    print(f"📦 Payload: {payload}")

    try:
        response = requests.post(url, json=payload, timeout=30)
        print(f"📥 响应状态: {response.status_code}")
        print(f"📥 响应内容: {response.json()}")

        if response.status_code == 200:
            print("✅ 审核 API 调用成功")
        else:
            print(f"❌ 审核 API 调用失败: {response.status_code}")

    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    asyncio.run(test_approval_api())
