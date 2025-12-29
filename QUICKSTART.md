# 🚀 Project Titan V6 - 快速启动指南

## 第一步：准备工作

### 1.1 确保已安装

- [x] **Docker Desktop** - [下载地址](https://www.docker.com/products/docker-desktop/)
- [x] **Python 3.11+** - 运行 `python --version` 检查
- [x] **Git** - 用于克隆项目

### 1.2 获取 API Keys

至少需要以下一个 API Key：

| 服务 | 用途 | 获取地址 | 推荐理由 |
|------|------|----------|----------|
| **OpenAI** | 通用推理 + UI 生成 | [platform.openai.com](https://platform.openai.com) | GPT-4o 综合能力强 |
| **DeepSeek** | 代码生成专家 | [platform.deepseek.com](https://platform.deepseek.com) | 性价比极高 |
| **Anthropic** | 架构设计 | [console.anthropic.com](https://console.anthropic.com) | Claude 长文本处理优秀 |

**💡 推荐配置**：OpenAI (主力) + DeepSeek (代码生成)

---

## 第二步：初始化项目

```bash
# 1. 克隆项目
cd ~/PycharmProjects  # 或你的项目目录
git clone <your-repo-url> project-titan-v6
cd project-titan-v6

# 2. 初始化配置
make init

# 3. 编辑 .env 文件
nano .env  # 或用你喜欢的编辑器

# 必填项：
OPENAI_API_KEY=sk-your-actual-key-here
```

### 2.1 配置检查清单

打开 `.env` 文件，确保填写了：

```bash
# ✅ 必填
OPENAI_API_KEY=sk-...

# ✅ 可选 (建议填写)
DEEPSEEK_API_KEY=...
ANTHROPIC_API_KEY=...

# ✅ 成本控制 (默认值可用)
MAX_DAILY_COST_USD=100.0
MAX_TASK_COST_USD=10.0
```

---

## 第三步：启动基础设施

```bash
# 一键启动所有基础设施
make dev
```

**这个命令会启动**：
- ✅ PostgreSQL (端口 5432)
- ✅ Neo4j (端口 7474, 7687)
- ✅ ChromaDB (端口 8000)
- ✅ MinIO (端口 9000, 9001)
- ✅ Redis (端口 6379)
- ✅ 安装 Python 依赖

**等待约 30 秒**，直到看到：

```
✅ 基础设施已就绪！

下一步:
  1. 打开新终端，运行: make start-api
  2. 访问 http://localhost:8080/docs 查看 API 文档
  3. 访问 http://localhost:8080/health 检查系统状态
```

### 3.1 验证基础设施

打开浏览器，访问：

| 服务 | URL | 用户名 | 密码 |
|------|-----|--------|------|
| **Neo4j** | http://localhost:7474 | neo4j | titan_password |
| **MinIO** | http://localhost:9001 | titan_minio | titan_minio_password |

---

## 第四步：启动 API 服务器

**打开一个新终端窗口**：

```bash
cd ~/PycharmProjects/project-titan-v6

# 启动 FastAPI 服务器
make start-api
```

**等待看到**：

```
🚀 Project Titan V6 启动中...
📊 连接数据库...
✅ 系统就绪，等待指令...
INFO:     Uvicorn running on http://0.0.0.0:8080
```

### 4.1 验证 API

打开浏览器，访问：

- **API 文档**: http://localhost:8080/docs
- **健康检查**: http://localhost:8080/health

你应该看到类似这样的响应：

```json
{
  "status": "healthy",
  "service": "titan-api-gateway",
  "version": "6.0.0",
  "layers": {
    "L-1": "Governance Layer",
    "L0": "Human Layer",
    "L1": "Cognitive Layer",
    "L1.5": "Alignment Layer",
    "L2": "Execution Layer",
    "L3": "Simulation Layer"
  }
}
```

---

## 第五步：测试 WebSocket 对话

### 5.1 使用 API 文档测试

1. 访问 http://localhost:8080/docs
2. 找到 `/ws/chat` WebSocket 端点
3. 点击 "Try it out"
4. 发送消息：

```json
{
  "message": "帮我做一个简单的购物车功能"
}
```

### 5.2 使用 Python 客户端测试

创建文件 `test_websocket.py`：

```python
import asyncio
import websockets
import json

async def test_titan():
    uri = "ws://localhost:8080/ws/chat"

    async with websockets.connect(uri) as websocket:
        # 接收欢迎消息
        welcome = await websocket.recv()
        print(f"< {welcome}")

        # 发送需求
        message = {
            "message": "帮我做一个用户登录功能"
        }
        await websocket.send(json.dumps(message))
        print(f"> {message['message']}")

        # 接收响应
        while True:
            response = await websocket.recv()
            print(f"< {response}")

asyncio.run(test_titan())
```

运行：

```bash
python test_websocket.py
```

---

## 第六步：查看系统运行

### 6.1 查看日志

```bash
# 查看所有基础设施日志
make logs

# 或查看特定服务
docker logs titan-postgres
docker logs titan-neo4j
```

### 6.2 查看服务状态

```bash
make status
```

### 6.3 监控 Neo4j 知识图谱

1. 访问 http://localhost:7474
2. 登录：用户名 `neo4j`，密码 `titan_password`
3. 运行 Cypher 查询：

```cypher
MATCH (n) RETURN n LIMIT 25
```

---

## 常见问题排查

### ❌ 问题 1：端口被占用

**错误信息**：
```
Error: bind: address already in use
```

**解决方案**：
```bash
# 检查哪个进程占用了端口
lsof -i :5432  # PostgreSQL
lsof -i :7474  # Neo4j
lsof -i :8080  # FastAPI

# 停止冲突的服务
make stop
```

### ❌ 问题 2：Docker 未启动

**错误信息**：
```
Cannot connect to the Docker daemon
```

**解决方案**：
1. 打开 Docker Desktop
2. 等待 Docker 引擎启动 (状态栏显示绿色)
3. 重新运行 `make dev`

### ❌ 问题 3：API Key 无效

**错误信息**：
```
401 Unauthorized
```

**解决方案**：
1. 检查 `.env` 文件中的 API Key 是否正确
2. 确认 API Key 有足够的额度
3. 重启 API 服务器：
   ```bash
   # Ctrl+C 停止当前服务器
   make start-api
   ```

### ❌ 问题 4：依赖安装失败

**解决方案**：
```bash
# 手动安装依赖
cd apps/api-server
pip install -r requirements.txt

# 如果使用虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

---

## 下一步

### 🎯 现在你可以：

1. **探索 API 文档** - http://localhost:8080/docs
2. **测试 WebSocket 对话** - 发送你的第一个需求
3. **查看知识图谱** - http://localhost:7474
4. **阅读架构文档** - 参考 `Titan V6.MD` 和 `工程化方案.MD`

### 🚀 进阶使用：

- **开发前端控制台** - `make init-web` (需要 Node.js)
- **运行测试** - `make test`
- **部署到生产** - 参考 `infrastructure/` 目录

---

## 🛑 关闭系统

```bash
# 停止所有服务
make stop

# 清理所有数据 (慎用!)
make clean
```

---

## 🆘 需要帮助？

- 📖 阅读 [README.md](./README.md)
- 📋 查看 [Issues](https://github.com/your-repo/issues)
- 💬 参与 [Discussions](https://github.com/your-repo/discussions)

---

**祝你使用愉快！🎉**
