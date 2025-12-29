#!/usr/bin/env python3
"""
审核恢复逻辑验证 - 直接测试 API
"""
import requests
import json
import time

def test_approval_recovery():
    """测试批准后的恢复逻辑"""

    # 当前等待审核的 session
    session_id = "cd58b491-b1e5-42cd-9ae5-86d76eb82c43"

    print("🧪 测试审核恢复逻辑")
    print("=" * 60)
    print(f"📋 Session ID: {session_id}")
    print()

    # 测试批准
    print("✅ 场景 1: 批准审核")
    print("-" * 60)

    url = f"http://localhost:8080/api/v1/approval/{session_id}"
    payload = {"approved": True, "feedback": ""}

    print(f"📤 POST {url}")
    print(f"📦 Payload: {json.dumps(payload, indent=2)}")
    print()

    try:
        start_time = time.time()
        response = requests.post(url, json=payload, timeout=300)
        elapsed = time.time() - start_time

        print(f"📥 状态码: {response.status_code}")
        print(f"⏱️  耗时: {elapsed:.2f}秒")

        if response.status_code == 200:
            result = response.json()
            print(f"📥 响应数据:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            print()

            # 验证关键字段
            print("🔍 验证结果:")
            checks = [
                ("Session ID 匹配", result.get("session_id") == session_id),
                ("Approved 为 True", result.get("approved") == True),
                ("Events > 0", result.get("events", 0) > 0),
                ("Status 正确", result.get("status") == "继续执行中")
            ]

            all_passed = True
            for check_name, passed in checks:
                status = "✅" if passed else "❌"
                print(f"   {status} {check_name}")
                if not passed:
                    all_passed = False

            print()
            if all_passed:
                print("🎉 批准测试通过！")
            else:
                print("⚠️  批准测试部分失败")

            # 等待5秒看服务器日志
            print("\n⏳ 等待5秒查看服务器执行情况...")
            time.sleep(5)

            return all_passed

        else:
            print(f"❌ API 调用失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_server_logs():
    """提示检查服务器日志"""
    print("\n" + "=" * 60)
    print("📋 请检查服务器日志，确认以下内容:")
    print("=" * 60)
    print()
    print("应该看到的执行顺序:")
    print("  1. 📝 收到审核请求")
    print("  2. 🔄 继续执行工作流")
    print("  3. 📐 [Architect] 设计系统架构...")
    print("  4. 💻 [Coder] 开始编码...")
    print("  5. 🛡️ [SRE] 配置基础设施...")
    print("  6. ⚖️ [Sentinel] 合规扫描...")
    print("  7. ☁️ [Sandbox] 运行测试...")
    print()
    print("❌ 不应该看到:")
    print("  - 🛡️ [Firewall] 扫描用户输入...")
    print("  - 💰 [FinOps] 计算预算...")
    print("  - 🧠 [COO] 分析需求并制定策略...")
    print()
    print("这说明工作流从 Architect 恢复，而不是从头开始")
    print("=" * 60)

if __name__ == "__main__":
    result = test_approval_recovery()

    print("\n" + "=" * 60)
    if result:
        print("✅ 测试通过")
    else:
        print("❌ 测试失败")
    print("=" * 60)

    check_server_logs()
