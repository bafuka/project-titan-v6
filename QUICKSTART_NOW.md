# 🚀 Project Titan V6 - 快速启动指南

## 当前进度概览

### ✅ 已完成的功能

#### 1. 基础设施层 (100%)
- ✅ Docker Compose 配置 (PostgreSQL, Neo4j, ChromaDB, Redis, MinIO)
- ✅ 环境变量配置模板
- ✅ Makefile 自动化脚本

#### 2. L-1 治理层 (100%)
- ✅ **FinOps 成本熔断器**: 实时成本监控、预算控制
- ✅ **Sentinel 合规卫士**: PII 检查、安全扫描、许可证检查
- ✅ **Prompt 防火墙**: Prompt Injection 防护
- ✅ **CodeGardener 代码园丁**: 代码重构框架

#### 3. L1 认知层 (100%)
- ✅ **COO Agent**: 任务拆解、策略制定、资源调度
  - 使用 GPT-4o 进行深度分析
  - 输出结构化的任务列表和技术栈建议

#### 4. L1.5 意图对齐层 (100%)
- ✅ **PM Agent**: BDD 测试剧本生成 (Gherkin 格式)
  - 使用 GPT-4o-mini 节省成本
  - 生成可执行的验收标准

- ✅ **UX Agent**: UI 原型代码生成 (React + Next.js + TailwindCSS)
  - 使用 GPT-4o 获得高质量代码
  - 生成响应式、可访问性友好的组件

#### 5. L2 生产层 (80%)
- ✅ **Coder Agent**: 全栈代码生成
  - 前端: React 18, Next.js 14, TypeScript
  - 后端: FastAPI, SQLAlchemy, Pydantic
  - 生成完整的文件结构
- ⏳ **SRE Agent**: (待实现)

#### 6. L3 验证层 (50%)
- ✅ 沙箱执行器基础框架
- ⏳ 六边形验证矩阵 (待完善)

#### 7. LangGraph 编排引擎 (100%)
- ✅ 完整的工作流定义
- ✅ 状态管理 (AgentState)
- ✅ 人类审核断点 (Human-in-the-Loop)
- ✅ 条件路由和错误处理

#### 8. FastAPI 后端 (100%)
- ✅ 引擎集成
- ✅ WebSocket 实时通信
- ✅ 健康检查接口
- ✅ 任务管理 API

---

## 🏃 快速启动

### 前置条件

1. **系统要求**:
   - Docker Desktop (用于基础设施)
   - Python 3.11+
   - OpenAI API Key (GPT-4o)

2. **API Keys**:
   - OpenAI API Key (必需)
   - DeepSeek API Key (可选)
   - Anthropic API Key (可选)
   - LangSmith API Key (可选，用于可观测性)

### 步骤 1: 初始化项目

```bash
# 克隆项目
cd /Users/wang/PycharmProjects/project-titan-v6

# 复制环境变量文件
cp .env.example .env

# 编辑 .env 文件，填入你的 API Keys
nano .env  # 或使用其他编辑器
```

**关键配置** (`.env`):
```bash
# OpenAI (必需)
OPENAI_API_KEY=sk-your-openai-api-key

# 成本控制
MAX_DAILY_COST_USD=100.0
MAX_TASK_COST_USD=10.0
```

### 步骤 2: 启动基础设施

```bash
# 启动所有数据库和服务
make start-infra

# 等待服务就绪 (约 10-20 秒)
# 验证服务状态
make status
```

**服务访问地址**:
- PostgreSQL: `localhost:5432`
- Neo4j: `http://localhost:7474` (neo4j / titan_password)
- ChromaDB: `http://localhost:8000`
- MinIO: `http://localhost:9001` (titan_minio / titan_minio_password)
- Redis: `localhost:6379`

### 步骤 3: 安装 Python 依赖

```bash
# 安装后端依赖
make install-deps

# 或手动安装
cd apps/api-server
pip install -r requirements.txt
```

### 步骤 4: 启动 Titan V6 引擎

```bash
# 方式 1: 使用 Makefile (推荐)
make start-api

# 方式 2: 手动启动
cd apps/api-server
python main.py
```

**预期输出**:
```
🚀 Project Titan V6 启动中...
📊 初始化系统组件...
🧠 COO Agent 已初始化...
📝 PM Agent 已初始化...
🎨 UX Agent 已初始化...
💻 Coder Agent 已初始化...
🏛️ L-1 治理层已初始化
✅ Titan V6 引擎已初始化
✅ 系统就绪，等待指令...
INFO:     Uvicorn running on http://0.0.0.0:8080
```

### 步骤 5: 测试系统

#### 方式 1: 使用 API 文档
访问 `http://localhost:8080/docs`，查看 Swagger 文档并测试接口。

#### 方式 2: 使用 curl 测试
```bash
# 健康检查
curl http://localhost:8080/health

# 预期响应
{
  "status": "healthy",
  "service": "titan-api-gateway",
  "version": "6.0.0",
  "layers": {
    "L-1": "Governance Layer",
    "L0": "Human Layer",
    ...
  }
}
```

#### 方式 3: WebSocket 测试 (使用 wscat)
```bash
# 安装 wscat
npm install -g wscat

# 连接到 WebSocket
wscat -c ws://localhost:8080/ws/chat

# 发送消息
{"message": "帮我做一个购物车功能"}
```

---

## 📋 使用示例

### 示例 1: 生成购物车功能

**用户输入**:
```
帮我做一个电商购物车功能，支持添加商品、修改数量、删除商品、计算总价
```

**Titan V6 执行流程**:

1. **L-1 治理层**:
   - Firewall: ✅ 输入安全检查通过
   - FinOps: ✅ 预算检查通过

2. **L1 认知层 (COO)**:
   ```json
   {
     "complexity_level": "medium",
     "estimated_time": "2-3小时",
     "tasks": [
       {"id": "1", "title": "设计购物车数据模型", "agent": "Architect"},
       {"id": "2", "title": "生成前端组件", "agent": "Coder_FE"},
       {"id": "3", "title": "生成后端 API", "agent": "Coder_BE"},
       {"id": "4", "title": "配置数据库迁移", "agent": "SRE"}
     ],
     "tech_stack": ["Next.js", "FastAPI", "PostgreSQL", "TailwindCSS"]
   }
   ```

3. **L1.5 意图对齐层**:
   - **PM Agent** 生成 BDD 剧本:
     ```gherkin
     Feature: 购物车管理
       作为一个在线购物用户
       我想要管理购物车
       以便选择想购买的商品

       Scenario: 添加商品到购物车
         Given 我在商品详情页
         When 我点击 "加入购物车" 按钮
         Then 购物车数量应该增加 1
         And 我应该看到成功提示
     ```

   - **UX Agent** 生成 UI 原型:
     ```tsx
     'use client'

     import { useState } from 'react'

     export default function ShoppingCart() {
       const [items, setItems] = useState([])
       // ... 完整的 React 组件代码
     }
     ```

4. **L0 人类审核**:
   - 系统暂停，等待你审核 UI 和 BDD
   - 你可以批准 ✅ 或拒绝 ❌

5. **L2 生产层 (批准后)**:
   - **Coder Agent** 生成:
     - `frontend/components/ShoppingCart.tsx`
     - `backend/routers/cart.py`
     - `backend/models/cart.py`
     - `backend/schemas/cart.py`

6. **L-1 合规检查**:
   - Sentinel 扫描代码安全性
   - 检查 PII 泄漏、SQL 注入等

7. **L3 验证层**:
   - 在 Docker 沙箱中运行测试
   - 六边形验证矩阵

---

## 📊 系统监控

### 查看日志
```bash
# 查看基础设施日志
make logs

# 查看 API 服务器日志
# (在运行 make start-api 的终端查看)
```

### 成本监控
系统会实时记录 Token 消耗和成本:
```json
{
  "token_count": 5000,
  "budget_usage": 0.075,  // $0.075
  "daily_remaining": 99.925
}
```

### 任务状态查询
```bash
# 查看任务状态
curl http://localhost:8080/api/v1/tasks/{task_id}
```

---

## 🛑 停止系统

```bash
# 停止所有服务
make stop

# 或分别停止
make stop-infra  # 停止基础设施
# Ctrl+C         # 停止 API 服务器
```

---

## 🧹 清理数据 (危险操作!)

```bash
# 清理所有数据和容器
make clean

# 警告: 这会删除所有数据库数据!
```

---

## 🔧 故障排查

### 问题 1: 引擎初始化失败
**症状**: `❌ 引擎初始化失败: No module named 'packages'`

**解决方案**:
```bash
# 确保项目根目录在 Python 路径中
export PYTHONPATH=/Users/wang/PycharmProjects/project-titan-v6:$PYTHONPATH
cd apps/api-server
python main.py
```

### 问题 2: 数据库连接失败
**症状**: `Connection refused to localhost:5432`

**解决方案**:
```bash
# 检查 Docker 服务是否启动
make status

# 重启基础设施
make stop-infra
make start-infra
```

### 问题 3: OpenAI API 错误
**症状**: `AuthenticationError: Invalid API Key`

**解决方案**:
```bash
# 检查 .env 文件中的 API Key
cat .env | grep OPENAI_API_KEY

# 确保没有额外的空格或引号
OPENAI_API_KEY=sk-...  # ✅ 正确
OPENAI_API_KEY="sk-..." # ❌ 错误
```

---

## 📝 下一步计划

### 短期任务 (本周)
- [ ] 实现 SRE Agent (生成 Docker、K8s 配置)
- [ ] 完善 L3 沙箱验证矩阵
- [ ] 初始化 Next.js 前端控制台
- [ ] 集成 Neo4j 知识图谱

### 中期任务 (本月)
- [ ] 实现完整的人类审核工作流
- [ ] 集成 LangSmith 可观测性
- [ ] 添加代码生成的迭代优化
- [ ] 实现代码园丁的自动重构

### 长期任务 (下季度)
- [ ] 生产环境部署 (Kubernetes)
- [ ] 多租户支持
- [ ] 自定义 Agent 插件系统
- [ ] 可视化编排界面

---

## 🤝 贡献指南

欢迎贡献代码! 请遵循以下步骤:

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

---

## 🙏 致谢

- LangChain 团队提供强大的 LLM 编排框架
- Anthropic 提供 Claude 模型
- OpenAI 提供 GPT 系列模型
- DeepSeek 提供高性价比的编码模型

---

**🎉 恭喜! 你的 AI 软件工厂已经启动!**

有问题? 请查看:
- 技术架构: `Titan V6.MD`
- 工程化方案: `工程化方案.MD`
- API 文档: `http://localhost:8080/docs`
