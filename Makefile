.PHONY: help init dev stop clean test install-deps start-infra start-api start-web

# ==========================================
# Project Titan V6 - Makefile
# ==========================================

help: ## 显示帮助信息
	@echo "🚀 Project Titan V6 - AI 软件工程自动化系统"
	@echo ""
	@echo "可用命令:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

init: ## 初始化项目 (首次运行)
	@echo "🏗️ 初始化 Project Titan V6..."
	@cp .env.example .env || echo "⚠️ .env 已存在"
	@echo "📝 请编辑 .env 文件，填入你的 API Keys"
	@echo "✅ 初始化完成！请运行 'make dev' 启动系统"

install-deps: ## 安装 Python 依赖
	@echo "📦 安装后端依赖..."
	cd apps/api-server && pip install -r requirements.txt

start-infra: ## 启动基础设施 (Postgres, Neo4j, ChromaDB, MinIO, Redis)
	@echo "🚀 启动基础设施..."
	docker-compose up -d
	@echo "⏳ 等待服务就绪..."
	@sleep 10
	@echo "✅ 基础设施已启动"
	@echo ""
	@echo "📊 服务访问地址:"
	@echo "  - Postgres:  localhost:5432"
	@echo "  - Neo4j:     http://localhost:7474 (用户名: neo4j, 密码: titan_password)"
	@echo "  - ChromaDB:  http://localhost:8000"
	@echo "  - MinIO:     http://localhost:9001 (用户名: titan_minio, 密码: titan_minio_password)"
	@echo "  - Redis:     localhost:6379"

stop-infra: ## 停止基础设施
	@echo "🛑 停止基础设施..."
	docker-compose down

start-api: ## 启动 API 服务器
	@echo "🚀 启动 FastAPI 服务器..."
	cd apps/api-server && PYTHONPATH="$(PWD)/packages:$$PYTHONPATH" python main.py

start-web: ## 启动前端控制台 (需要先初始化 Next.js 项目)
	@echo "🎨 启动 Web 控制台..."
	@echo "⚠️ 请先运行 'make init-web' 初始化前端项目"
	cd apps/web-console && npm run dev

dev: start-infra install-deps ## 🚀 一键启动开发环境 (推荐)
	@echo ""
	@echo "✅ 基础设施已就绪！"
	@echo ""
	@echo "下一步:"
	@echo "  1. 打开新终端，运行: make start-api"
	@echo "  2. 访问 http://localhost:8080/docs 查看 API 文档"
	@echo "  3. 访问 http://localhost:8080/health 检查系统状态"
	@echo ""
	@echo "💡 提示: 使用 Ctrl+C 停止服务，运行 'make stop' 清理资源"

stop: ## 停止所有服务
	@echo "🛑 停止所有服务..."
	docker-compose down
	@pkill -f "uvicorn main:app" || echo "API 服务器未运行"
	@pkill -f "npm run dev" || echo "Web 控制台未运行"
	@echo "✅ 已停止"

clean: stop ## 清理所有数据和容器 (危险操作!)
	@echo "🧹 清理所有数据..."
	docker-compose down -v
	@echo "✅ 清理完成"

test: ## 运行测试
	@echo "🧪 运行测试..."
	cd packages/titan-sandbox && python runner.py
	cd packages/titan-memory && python memory.py
	@echo "✅ 测试完成"

logs: ## 查看基础设施日志
	docker-compose logs -f

status: ## 检查服务状态
	@echo "📊 服务状态:"
	@docker-compose ps

# ==========================================
# 前端相关 (可选)
# ==========================================

init-web: ## 初始化 Next.js 前端项目
	@echo "🎨 初始化前端项目..."
	@echo "⚠️ 这将创建一个新的 Next.js 项目"
	@read -p "确认继续? [y/N] " confirm && [ "$$confirm" = "y" ] || exit 1
	cd apps && npx create-next-app@latest web-console --typescript --tailwind --app --no-src-dir

# ==========================================
# 生产部署 (TODO)
# ==========================================

build: ## 构建生产镜像
	@echo "🏗️ 构建生产镜像..."
	@echo "⚠️ 功能开发中..."

deploy: ## 部署到 Kubernetes
	@echo "🚀 部署到 Kubernetes..."
	@echo "⚠️ 功能开发中..."
