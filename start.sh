#!/bin/bash

#===============================================
# Titan V6 - 启动脚本
# 一键启动 AI 软件工厂
#===============================================

echo "=============================================="
echo "🚀 启动 Titan V6 - AI 软件工厂"
echo "=============================================="
echo ""

# 检查环境变量
echo "📋 检查环境配置..."
if [ ! -f ".env" ]; then
    echo "❌ 错误: .env 文件不存在"
    echo "请从 .env.example 复制并配置API密钥"
    exit 1
fi

# 检查 API key
if grep -q "sk-your-" ".env"; then
    echo "⚠️  警告: 检测到示例 API key，请配置真实密钥"
fi

echo "✅ 环境配置检查完成"
echo ""

# 设置 Python 路径
export PYTHONPATH="/Users/wang/PycharmProjects/project-titan-v6/packages:$PYTHONPATH"

# 切换到 API 服务器目录
cd /Users/wang/PycharmProjects/project-titan-v6/apps/api-server

echo "🔧 启动服务器..."
echo "================================================"
echo ""
echo "📡 WebSocket URL: ws://localhost:8080/ws/chat"
echo "🌐 Web UI: http://localhost:8080"
echo "📚 API Docs: http://localhost:8080/docs"
echo ""
echo "================================================"
echo "按 Ctrl+C 停止服务器"
echo "================================================"
echo ""

# 启动服务器
python main.py
