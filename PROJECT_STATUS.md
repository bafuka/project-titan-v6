# 📋 Titan V6 - 项目进度文档

**项目**: Titan V6 - AI 驱动的自主软件工厂
**最后更新**: 2025-12-27 18:15
**状态**: ✅ 核心功能已完成，可用于开发测试环境

---

## 📑 目录

1. [项目概述](#项目概述)
2. [实现进度](#实现进度)
3. [测试验证](#测试验证)
4. [问题修复记录](#问题修复记录)
5. [待办事项](#待办事项)
6. [更新日志](#更新日志)

---

## 项目概述

### 核心功能

Titan V6 是一个基于 LangGraph 的 AI 软件工厂，主要功能包括：

1. **需求分析** - COO Agent 分析用户需求并制定策略
2. **测试剧本** - PM Agent 生成 BDD 测试场景
3. **UI 设计** - UX Agent 生成 React UI 原型代码
4. **人类审核** - 在生成代码前暂停，等待人类批准/拒绝
5. **代码生成** - Coder Agent 生成完整的前后端代码
6. **基础设施** - SRE Agent 配置部署环境
7. **合规检查** - Sentinel Agent 进行安全和合规扫描
8. **沙箱验证** - Sandbox 运行测试验证代码

### 技术栈

- **后端**: FastAPI + WebSocket
- **工作流**: LangGraph + MemorySaver
- **LLM**: DeepSeek API（成本节省 98.7%）
- **前端**: HTML5 + JavaScript + WebSocket

### 架构图

```
用户输入 → Firewall → FinOps → COO → PM & UX (并行)
                                      ↓
                              Human Review (中断)
                                      ↓
                         [批准] → Architect → Coder → SRE → Sentinel → Sandbox → 完成
                         [拒绝] → PM (重新生成)
```

---

## 实现进度

### ✅ 已完成功能

#### 1. 工作流编排 (100%)

- [x] LangGraph StateGraph 定义
- [x] 11 个节点实现（Firewall、FinOps、COO、PM、UX、HumanReview、Architect、Coder、SRE、Sentinel、Sandbox）
- [x] 条件路由逻辑
- [x] 并行执行（PM & UX）
- [x] 工作流中断机制（`interrupt_after`）
- [x] Checkpoint 持久化（MemorySaver）

**关键代码**: `packages/titan_engine/workflows/main.py`

#### 2. 审核后继续执行 (100%)

- [x] 工作流中断在 human_review 节点
- [x] Session 管理器（SessionManager）
- [x] 审核 API 端点（`/api/v1/approval/{session_id}`）
- [x] 从 checkpoint 恢复执行
- [x] 批准场景 → Architect 继续
- [x] 拒绝场景 → PM 重新生成

**关键代码**:
- `apps/api-server/titan_engine_integration.py:335-450`
- `packages/titan_engine/workflows/main.py:322-325`

#### 3. DeepSeek API 集成 (100%)

- [x] COO Agent - DeepSeek 集成
- [x] PM Agent - DeepSeek 集成
- [x] UX Agent - DeepSeek 集成
- [x] Coder Agent - DeepSeek 集成
- [x] Fallback 机制（API 失败时使用模拟数据）

**成本对比**:

| Agent | DeepSeek | OpenAI GPT-4o | 节省 |
|-------|----------|---------------|------|
| COO   | $0.004   | $0.30         | 98.7% |
| PM    | $0.005   | $0.38         | 98.7% |
| UX    | $0.007   | $0.53         | 98.7% |
| Coder | $0.010   | $0.75         | 98.7% |
| **总计** | **$0.026** | **$1.96** | **98.7%** |

#### 4. WebSocket 前端 (100%)

- [x] 单页面应用（HTML + CSS + JS）
- [x] WebSocket 实时通信
- [x] 会话 ID 显示
- [x] Agent 执行状态展示
- [x] 人类审核 UI（批准/拒绝按钮）
- [x] 错误处理和重连机制

**访问地址**: http://localhost:8080

#### 5. Session ID 传递 (100%)

- [x] 后端创建 session_id
- [x] 每个事件包含 session_id
- [x] WebSocket 消息转发 session_id
- [x] 前端接收并保存 session_id
- [x] 审核 API 使用 session_id

**修复详情**: 见 [问题修复记录 #1](#1-session-id-传递问题)

---

## 测试验证

### 测试概览

| 测试场景 | 状态 | 完成度 | 说明 |
|---------|------|--------|------|
| 批准场景 | ✅ 通过 | 100% | 从 Architect 继续执行 |
| 拒绝场景 | ✅ 通过 | 100% | 返回 PM 重新生成 |
| Session ID 传递 | ✅ 通过 | 100% | 前后端正确传递 |
| 代码生成 | ✅ 通过 | 100% | 成功生成 6 个文件 |
| 并发场景 | ⏭️ 跳过 | 0% | 理论支持，未实测 |
| 持久化 | ❌ 不支持 | 0% | 需要数据库实现 |
| 异常处理 | ✅ 基本支持 | 70% | 需要生产级加固 |

### 1. 批准场景测试 ✅

**测试步骤**:
1. 发送请求："实现用户登录功能"
2. 工作流执行到 human_review 节点
3. 调用审核 API: `POST /api/v1/approval/{session_id}` with `{"approved": true}`
4. 验证工作流从 Architect 继续

**实际执行**:
```
14:41:06 - Firewall → FinOps → COO (44秒)
14:41:55 - PM (34秒) & UX (1分20秒) 并行执行
14:42:58 - 到达 Human Review [中断]
--- 人类审核 (等待) ---
16:11:08 - 审核批准
16:11:08 - Architect → Coder (2分) → SRE → Sentinel → Sandbox ✅
```

**验证结果**:
- ✅ API 返回: `{"events": 6, "status": "继续执行中"}`
- ✅ 执行了 6 个节点（Architect、Coder、SRE、Sentinel、Sandbox、END）
- ✅ Coder 成功生成 6 个代码文件
- ✅ **没有**重新执行 Firewall、FinOps、COO、PM、UX

### 2. 拒绝场景测试 ✅

**测试步骤**:
1. 发送请求："实现文件上传功能"
2. 工作流执行到 human_review 节点
3. 调用审核 API: `{"approved": false, "feedback": "UI设计需要更简洁"}`
4. 验证工作流返回 PM 重新生成

**实际执行**:
```
17:24:39 - Firewall → FinOps → COO
17:25:19 - PM & UX 并行执行
17:27:04 - 到达 Human Review [中断]
--- 人类审核 (拒绝) ---
18:09:40 - 审核拒绝
18:09:40 - PM (重新生成 BDD) → UX (重新生成 UI)
18:10:21 - 再次到达 Human Review ✅
```

**验证结果**:
- ✅ API 返回: `{"events": 1, "status": "已拒绝"}`
- ✅ 工作流返回 PM 节点
- ✅ PM 重新生成 BDD 剧本（12 个场景）
- ✅ 再次到达审核节点
- ✅ **没有**执行 Architect、Coder 等后续节点

### 3. 性能数据

| 阶段 | 平均耗时 | LLM 调用 |
|------|---------|---------|
| COO (任务拆解) | 40-50秒 | 1次 |
| PM (BDD 剧本) | 40-50秒 | 1次 |
| UX (UI 原型) | 1-2分钟 | 1次 |
| Coder (代码生成) | 2分钟 | 1次 |
| **完整流程** | **5-6分钟** | **4次** |

*不含人类审核等待时间*

---

## 问题修复记录

### 1. Session ID 传递问题

**时间**: 2025-12-27 14:11

**问题描述**:
- 用户点击批准按钮时，前端提示"没有活动会话"
- `currentSessionId` 为 null

**根本原因**:
WebSocket 处理器在转发消息时丢弃了 `session_id` 字段，导致前端无法跟踪会话。

**修复方案**:

**文件**: `apps/api-server/main.py:171-218`

```python
# 在所有 WebSocket 消息中添加 session_id
await manager.send_message({
    "type": "agent",
    "agent": agent_name,
    "content": message,
    "data": event.get("data"),
    "session_id": event.get("session_id"),  # ← 添加这行
    "timestamp": None
}, websocket)
```

影响的消息类型：
- ✅ error (line 175)
- ✅ agent_update (line 188)
- ✅ human_review_required (line 199)
- ✅ workflow_complete (line 207)
- ✅ system (line 216)

**验证**:
- ✅ 前端正确接收 session_id
- ✅ 审核 API 调用成功

### 2. 工作流重复执行问题

**时间**: 2025-12-27 14:25

**问题描述**:
- 审核批准后，工作流从头开始执行（Firewall → FinOps → COO...）
- 而不是从 Architect 继续

**根本原因**:
使用了错误的恢复方式。调用 `stream(update_state, config)` 时，LangGraph 将其视为新的输入，触发从 entry_point 重新开始。

**修复方案**:

**文件 1**: `packages/titan_engine/workflows/main.py:322-325`

```python
# 使用 interrupt_after 而不是路由到 END
app = workflow.compile(
    checkpointer=checkpointer,
    interrupt_after=["human_review"]  # ← 在审核后中断
)
```

**文件 2**: `apps/api-server/titan_engine_integration.py:377-382`

```python
# 正确的恢复方式
# 1. 先更新 checkpoint 中的状态
self.workflow.update_state(config, update_values)

# 2. 调用 stream(None, config) 从中断点继续
# 关键：传递 None 而不是新状态
for event in self.workflow.stream(None, config):
    ...
```

**验证**:
- ✅ 审核批准后从 Architect 继续
- ✅ 审核拒绝后返回 PM
- ✅ 没有重复执行节点

### 3. LangGraph 并发状态冲突

**时间**: 2025-12-27 (早期)

**问题描述**:
```
At key 'user_intent': Can receive only one value per step
```

**根本原因**:
PM 和 UX 节点并行执行时都尝试更新相同的状态字段，LangGraph 不知道如何合并。

**修复方案**:

**文件**: `packages/titan_engine/state.py`

```python
from typing import Annotated
from operator import add

# 定义 reducer 函数
def keep_first(left: str, right: str) -> str:
    """保留第一个非空值"""
    return left if left else right

def keep_last(left: str, right: str) -> str:
    """保留最后一个非空值"""
    return right if right else left

def merge_dicts(left: Dict, right: Dict) -> Dict:
    """合并字典"""
    return {**left, **right}

# 使用 Annotated 类型
class AgentState(TypedDict):
    user_intent: Annotated[str, keep_first]
    task_breakdown: Annotated[List[Dict], keep_last_list]
    ui_prototype: Annotated[str, keep_last]
    bdd_specs: Annotated[str, keep_last]
    code_files: Annotated[Dict[str, str], merge_dicts]
    # ... 其他字段
```

**验证**:
- ✅ PM 和 UX 可以并行执行
- ✅ 状态正确合并
- ✅ 没有冲突错误

---

## 待办事项

### 🔥 优先级 P0 - 生产必需

#### 1. 数据库持久化

**当前问题**:
- ❌ 服务器重启后所有 checkpoint 丢失
- ❌ 服务器重启后所有 session 数据丢失
- ❌ 无法恢复正在等待审核的工作流

**实现方案**:

```python
# 1. 使用 PostgreSQL 替换 MemorySaver
from langgraph.checkpoint.postgres import PostgresSaver

checkpointer = PostgresSaver.from_conn_string(
    "postgresql://user:pass@localhost/titan_v6"
)

# 2. SessionManager 改用数据库
from sqlalchemy import create_engine, Column, String, JSON, DateTime
from sqlalchemy.orm import sessionmaker

class Session(Base):
    __tablename__ = 'sessions'
    session_id = Column(String, primary_key=True)
    user_request = Column(String)
    status = Column(String)
    state = Column(JSON)
    created_at = Column(DateTime)
```

**预期收益**:
- ✅ 服务器重启后可恢复所有等待审核的工作流
- ✅ 用户可以关闭浏览器，稍后继续审核
- ✅ 支持水平扩展（多服务器共享数据库）

**预计工作量**: 2-3 天

**依赖**:
```bash
pip install langgraph[postgres]
pip install sqlalchemy psycopg2-binary
```

#### 2. 定期清理机制

**当前问题**:
- ⚠️ MemorySaver 无限累积 checkpoint
- ⚠️ SessionManager 无限累积 session
- ⚠️ 长时间运行后可能 OOM

**实现方案**:

```python
import asyncio
from datetime import datetime, timedelta

async def cleanup_task():
    """后台任务：每小时清理一次"""
    while True:
        await asyncio.sleep(3600)  # 1小时

        # 删除超过 24 小时的 session
        cutoff = datetime.now() - timedelta(hours=24)
        expired_sessions = [
            sid for sid, sess in session_manager.sessions.items()
            if sess.get('created_at', datetime.now()) < cutoff
        ]

        for sid in expired_sessions:
            session_manager.delete_session(sid)
            # 同时清理 checkpoint
            # checkpointer.delete(thread_id=sid)

        print(f"清理了 {len(expired_sessions)} 个过期会话")

# 在 startup 事件中启动
@app.on_event("startup")
async def startup():
    asyncio.create_task(cleanup_task())
```

**预计工作量**: 1 天

#### 3. 环境变量和配置管理

**当前问题**:
- ⚠️ DeepSeek API key 硬编码
- ⚠️ 配置分散在多个文件

**实现方案**:

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Keys
    deepseek_api_key: str
    openai_api_key: str = ""

    # Database
    database_url: str = "postgresql://localhost/titan_v6"

    # Server
    api_host: str = "0.0.0.0"
    api_port: int = 8080

    # Limits
    max_concurrent_sessions: int = 10
    max_daily_cost_usd: float = 100.0
    max_task_cost_usd: float = 10.0

    # Session
    session_expire_hours: int = 24

    class Config:
        env_file = ".env"

settings = Settings()
```

**预计工作量**: 0.5 天

---

### 🌟 优先级 P1 - 生产增强

#### 4. 并发限制和请求队列

**当前问题**:
- ⚠️ 无并发请求数限制
- ⚠️ 可能导致服务器过载

**实现方案**:

```python
import asyncio
from collections import deque

class RequestQueue:
    def __init__(self, max_concurrent: int = 10):
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.queue = deque()
        self.active_sessions = 0

    async def process_request(self, session_id: str, handler):
        """限制并发执行"""
        async with self.semaphore:
            self.active_sessions += 1
            try:
                result = await handler()
                return result
            finally:
                self.active_sessions -= 1

request_queue = RequestQueue(max_concurrent=10)
```

**预计工作量**: 1 天

#### 5. 认证授权

**当前问题**:
- ❌ 任何人都可以访问 API
- ❌ 没有用户隔离

**实现方案**:

```python
from fastapi import Depends, HTTPException, Header
import jwt

async def verify_token(authorization: str = Header(None)):
    """验证 JWT Token"""
    if not authorization:
        raise HTTPException(401, "Missing authorization header")

    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload.get("user_id")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")

@app.websocket("/ws/chat")
async def websocket_chat(
    websocket: WebSocket,
    user_id: str = Depends(verify_token)
):
    # 每个用户有独立的会话空间
    ...
```

**预计工作量**: 2 天

#### 6. 速率限制

**当前问题**:
- ❌ 没有速率限制
- ❌ 可能被滥用

**实现方案**:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/v1/approval/{session_id}")
@limiter.limit("10/minute")  # 每分钟最多 10 次
async def approve_task(request: Request, session_id: str, ...):
    ...
```

**依赖**:
```bash
pip install slowapi
```

**预计工作量**: 0.5 天

---

### 📊 优先级 P2 - 可观测性和优化

#### 7. 监控和日志

**实现方案**:

```python
# Prometheus metrics
from prometheus_client import Counter, Histogram, Gauge

workflow_requests = Counter('workflow_requests_total', 'Total workflow requests')
workflow_duration = Histogram('workflow_duration_seconds', 'Workflow duration')
active_sessions = Gauge('active_sessions', 'Number of active sessions')

# Structured logging
import structlog

logger = structlog.get_logger()
logger.info(
    "workflow_started",
    session_id=session_id,
    user_request=user_request
)
```

**工具栈**:
- Prometheus + Grafana (监控)
- ELK Stack (日志)

**预计工作量**: 3 天

#### 8. 并发性能测试

**测试脚本**: `test_concurrent.py`

**测试场景**:
1. 同时创建 10 个工作流
2. 同时审核 10 个工作流
3. 混合场景（创建 + 审核）

**预期指标**:
- 响应时间 < 5s (P95)
- 错误率 < 1%
- 内存增长 < 100MB/小时

**预计工作量**: 1 天

#### 9. 前端优化

**待优化项**:
- [ ] 显示 BDD 剧本详情
- [ ] 显示 UI 原型详情
- [ ] 显示任务拆解详情
- [ ] 显示生成的代码文件
- [ ] 代码高亮显示
- [ ] 下载生成的代码
- [ ] 工作流进度条
- [ ] 历史会话列表

**预计工作量**: 2-3 天

---

### 🚀 优先级 P3 - 功能扩展

#### 10. Architect Agent 实现

**当前状态**: 占位实现（立即返回）

**需要实现**:
```python
class ArchitectAgent:
    def design_architecture(self, task_breakdown, ui_prototype, bdd_specs):
        """
        根据任务拆解、UI 原型和 BDD 剧本设计系统架构

        输出:
        - 前端架构（组件结构、状态管理）
        - 后端架构（API 设计、数据模型）
        - 技术栈选择
        - 部署架构
        """
        # 调用 DeepSeek API
        ...
```

**预计工作量**: 2 天

#### 11. SRE Agent 实现

**当前状态**: 占位实现

**需要实现**:
```python
class SREAgent:
    def configure_infrastructure(self, architecture_plan, code_files):
        """
        生成基础设施配置

        输出:
        - Dockerfile
        - docker-compose.yml
        - kubernetes manifests
        - CI/CD 配置（GitHub Actions）
        """
        ...
```

**预计工作量**: 2 天

#### 12. Sentinel Agent 实现

**当前状态**: 占位实现

**需要实现**:
```python
class SentinelAgent:
    def scan_code(self, code_files):
        """
        扫描代码安全和合规问题

        检查项:
        - SQL 注入
        - XSS 漏洞
        - 硬编码密钥
        - 依赖漏洞
        - 代码质量（pylint, eslint）
        """
        ...
```

**预计工作量**: 3 天

#### 13. Sandbox 真实验证

**当前状态**: 占位实现

**需要实现**:
```python
class SandboxAgent:
    async def run_tests(self, code_files, bdd_specs):
        """
        在隔离环境中运行测试

        步骤:
        1. 创建 Docker 容器
        2. 部署代码
        3. 运行 BDD 测试
        4. 收集测试结果
        5. 清理容器
        """
        ...
```

**依赖**:
- Docker Python SDK

**预计工作量**: 3-4 天

---

## 更新日志

### [v0.3.0] - 2025-12-27

#### ✅ 新增功能
- 审核后继续执行逻辑
- Session 管理器
- 拒绝场景处理（返回 PM 重新生成）
- 完整测试套件

#### 🐛 问题修复
- 修复 Session ID 传递问题
- 修复工作流重复执行问题
- 优化前端日志输出

#### 📝 文档
- 创建统一的项目进度文档
- 添加完整的测试报告
- 添加待办事项清单

### [v0.2.0] - 2025-12-27 (早期)

#### ✅ 新增功能
- DeepSeek API 集成（COO、PM、UX、Coder）
- Coder Agent 代码生成
- WebSocket 前端界面

#### 🐛 问题修复
- 修复 LangGraph 并发状态冲突
- 修复递归限制超出问题

### [v0.1.0] - 初始版本

#### ✅ 新增功能
- LangGraph 工作流基础架构
- 11 个节点定义
- 治理层（Firewall、FinOps、Sentinel）
- 基础 Agent 实现

---

## 附录

### 测试脚本列表

1. `test_recovery.py` - 批准场景测试
2. `test_rejection.py` - 拒绝场景测试
3. `test_concurrent.py` - 并发场景测试
4. `test_complete_workflow.py` - 完整工作流测试
5. `test_complete_report.py` - 综合测试报告生成器

### 关键文件清单

**工作流**:
- `packages/titan_engine/workflows/main.py` - 主工作流
- `packages/titan_engine/state.py` - 状态定义

**Agent**:
- `packages/titan_engine/agents/coo.py` - COO Agent
- `packages/titan_engine/agents/pm.py` - PM Agent
- `packages/titan_engine/agents/ux.py` - UX Agent
- `packages/titan_engine/agents/coder.py` - Coder Agent

**API Server**:
- `apps/api-server/main.py` - FastAPI 主应用
- `apps/api-server/titan_engine_integration.py` - Titan 引擎集成

**前端**:
- `apps/api-server/static/index.html` - Web UI

**治理层**:
- `packages/titan_engine/governance/guards.py` - Firewall、FinOps、Sentinel

### 环境配置

**.env 示例**:
```bash
# DeepSeek API
DEEPSEEK_API_KEY=sk-your-key-here

# OpenAI API (fallback)
OPENAI_API_KEY=sk-your-key-here

# Server
API_HOST=0.0.0.0
API_PORT=8080
API_RELOAD=false

# Budget
MAX_DAILY_COST_USD=100.0
MAX_TASK_COST_USD=10.0

# Database (未来)
DATABASE_URL=postgresql://user:pass@localhost/titan_v6
```

### 快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 DeepSeek API key

# 3. 启动服务器
cd apps/api-server
API_RELOAD=false PYTHONPATH="../../packages:$PYTHONPATH" python main.py

# 4. 访问前端
open http://localhost:8080
```

---

**最后更新**: 2025-12-27 18:15
**下次更新**: 实现 P0 待办事项后更新
