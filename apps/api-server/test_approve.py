#!/usr/bin/env python3
"""
测试审核 API - 直接调用批准
"""
import requests
import json

session_id = "7dbaf027-6cc9-4459-94f5-79800d1e272d"

print("🧪 测试审核 API")
print("=" * 50)
print(f"📋 Session ID: {session_id}")

url = f"http://localhost:8080/api/v1/approval/{session_id}"
payload = {"approved": True, "feedback": ""}

print(f"📤 URL: {url}")
print(f"📦 Payload: {json.dumps(payload, indent=2)}")
print()

try:
    print("⏳ 发送请求...")
    response = requests.post(url, json=payload, timeout=300)

    print(f"📥 状态码: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print(f"📥 响应数据:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print()
        print("✅ 审核 API 调用成功!")
        print(f"   - Session ID: {result.get('session_id')}")
        print(f"   - Approved: {result.get('approved')}")
        print(f"   - Events: {result.get('events')}")
    else:
        print(f"❌ 失败: {response.status_code}")
        print(f"响应: {response.text}")

except Exception as e:
    print(f"❌ 错误: {e}")
