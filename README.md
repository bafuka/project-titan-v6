# 🚀 Project Titan V6: The Sovereign AI Software Factory

**全自主 AI 软件工程航母 - 主权完整版**

这是一个完整的 AI 驱动的软件工程自动化系统，能够从需求到部署，全程自动化生成高质量的软件系统。

> 📋 **最新进度**: 查看 [PROJECT_STATUS.md](./PROJECT_STATUS.md) 了解实现进度、测试结果和待办事项

## ✨ 核心特性


### **Project Titan V6: 全自主软件工程航母**

```mermaid
graph TD
    %% ==========================================
    %% L-1: 治理与安全底座 (The Foundation)
    %% 职责：确保系统活着、合规、不破产
    %% ==========================================
    subgraph "L-1: 治理与底座 (Governance Layer)"
        style FinOps fill:#ffcccc,stroke:#333
        style Sentinel fill:#ffcccc,stroke:#333
        style Firewall fill:#ffcccc,stroke:#333
        style Gardener fill:#e6f3ff,stroke:#333
        
        FinOps(💰 成本熔断器<br>Cost Breaker)
        Sentinel(⚖️ 合规卫士<br>Compliance Check)
        Firewall(🛡️ Prompt 防火墙<br>Input Sanitizer)
        Gardener(🧹 代码园丁<br>Refactoring Agent)
    end

    %% ==========================================
    %% L0: 人类指挥与决策 (The Commander)
    %% 职责：提供原始意图，做高价值决策
    %% ==========================================
    subgraph "L0: 人类层 (Human Layer)"
        User[("👤 你 (Boss)<br>意图输入 & 最终拍板")]
    end

    %% ==========================================
    %% L1.5: 意图对齐与可视化 (Alignment)
    %% 职责：把文字变成图，消除语义鸿沟
    %% ==========================================
    subgraph "L1.5: 意图对齐层 (Visual Alignment)"
        style PM fill:#fff2cc,stroke:#333
        style UX fill:#fff2cc,stroke:#333
        style Review_Gate fill:#fff2cc,stroke:#333

        PM(📝 产品经理 Agent<br>生成 BDD 剧本)
        UX(🎨 UI/UX 专家<br>生成原型/Figma)
        Review_Gate{{"🚦 人类视觉验收关卡"}}
    end

    %% ==========================================
    %% L1: 泰坦中枢 (The Brain)
    %% 职责：任务拆解、记忆检索、策略调度
    %% ==========================================
    subgraph "L1: 泰坦中枢 (Cognitive Layer)"
        style COO fill:#d9ead3,stroke:#333
        
        COO(🧠 COO Agent<br>总指挥 & 策略引擎)
        KG_Agent(🕸️ 知识图谱专家<br>依赖分析)
        Mem_Agent(📚 记忆专家<br>历史经验 RAG)
    end

    %% ==========================================
    %% L2: 生产执行层 (The Factory)
    %% 职责：具体的编码、设计、配置
    %% ==========================================
    subgraph "L2: 分布式专家集群 (Execution Layer)"
        Architect[📐 架构师]
        Coder_FE[前端编码专家]
        Coder_BE[后端编码专家]
        SRE[🛡️ SRE 专家]
    end

    %% ==========================================
    %% L3: 物理仿真与质量 (The Reality)
    %% 职责：在虚拟世界中验证一切
    %% ==========================================
    subgraph "L3: 数字孪生与质量 (Simulation Layer)"
        style Sandbox fill:#f4cccc,stroke:#333
        
        GraphDB[(🕸️ 代码图谱 DB)]
        Sandbox[☁️ K8s 数字孪生沙箱]
        
        subgraph "六边形验证矩阵"
            UnitTest(🧪 单元测试)
            SecurityScan(🔓 安全扫描)
            ChaosMonkey(💥 混沌工程)
            Performance(🚀 性能压测)
            BDD_Test(🤖 业务BDD验收)
            UX_Check(👁️ UI还原度检查)
        end
    end

    %% ==========================================
    %% 核心数据流 (The Flow)
    %% ==========================================

    %% 1. 安全进入
    User -- "1. 需求指令" --> Firewall
    Firewall -- "清洗后指令" --> COO
    
    %% 2. 成本风控
    COO -- "申请 Token/算力预算" --> FinOps
    FinOps -- "批准" --> COO

    %% 3. 意图可视化 (关键闭环)
    COO -- "调度" --> PM & UX
    PM --> Review_Gate
    UX --> Review_Gate
    User -- "2. 视觉/剧本确认" --> Review_Gate
    
    %% 4. 生产调度
    Review_Gate -- "✅ 意图锁定" --> Architect
    Architect --> SRE
    SRE --> Coder_FE & Coder_BE
    
    %% 5. 知识增强
    Coder_BE <--> KG_Agent
    KG_Agent <--> GraphDB
    
    %% 6. 部署与验证
    Coder_BE & Coder_FE -- "代码提交" --> Sentinel
    Sentinel -- "合规通过" --> Sandbox
    Sandbox --> UnitTest & SecurityScan & ChaosMonkey & Performance & BDD_Test & UX_Check
    
    %% 7. 闭环反馈
    UnitTest & SecurityScan & ChaosMonkey & Performance & BDD_Test & UX_Check -- "综合质量报告" --> COO
    
    %% 8. 自我进化
    COO -- "根据 Bug 更新 Prompt" --> Mem_Agent
    
    %% 9. 维护
    Gardener -- "夜间自动重构" --> GraphDB
```

---

### **核心运作逻辑总结 (The Logic of V6)**

1.  **安全入口 (L-1)**: 你的任何指令首先经过 **Prompt 防火墙**，防止注入攻击；同时 **FinOps** 实时计算这次任务要花多少钱，太贵直接拦截。
2.  **意图锁定 (L1.5)**: 系统**不急着写代码**。它先画图（UI）、先写剧本（BDD）。必须等你点点头（Review Gate），确认“这就是我想要的”，它才开始干活。
3.  **智慧生产 (L1 & L2)**: **COO** 调动 **知识图谱**（看依赖）和 **记忆库**（查错题），指挥 **SRE** 和 **Coder** 生成高可用、符合架构规范的代码。
4.  **合规过滤 (L-1)**: 代码写好后，**合规卫士** 扫描一遍：有没有把用户密码写日志里？有没有算法歧视？有就打回。
5.  **残酷仿真 (L3)**: 代码被丢进 **数字孪生沙箱**。这里有 **混沌猴子** 随机拔网线，有 **虚拟用户** 疯狂点击。只有活下来的代码才能通过。
6.  **自我维护 (L-1)**: 每天凌晨，**代码园丁** 会悄悄醒来，把白天 AI 写得乱七八糟的变量名改得优雅，把重复代码提取成函数，保持系统年轻。


### 🏗️ 六层分层架构

```
L-1: 治理与底座 (Governance Layer)
     ├─ 💰 FinOps - 成本熔断器
     ├─ ⚖️ Sentinel - 合规卫士
     ├─ 🛡️ Firewall - Prompt 防火墙
     └─ 🧹 Gardener - 代码园丁

L0:  人类层 (Human Layer)
     └─ 👤 意图输入 & 最终拍板

L1:  泰坦中枢 (Cognitive Layer)
     ├─ 🧠 COO Agent - 总指挥
     ├─ 🕸️ Knowledge Graph - 依赖分析
     └─ 📚 Memory - 历史经验 RAG

L1.5: 意图对齐层 (Visual Alignment)
     ├─ 📝 PM Agent - 生成 BDD 剧本
     ├─ 🎨 UX Agent - 生成 UI 原型
     └─ 🚦 人类审核关卡

L2:  分布式专家集群 (Execution Layer)
     ├─ 📐 Architect - 架构设计
     ├─ 💻 Coder (FE/BE) - 代码生成
     └─ 🛡️ SRE - 稳定性保障

L3:  数字孪生与质量 (Simulation Layer)
     ├─ 🧪 单元测试
     ├─ 🔓 安全扫描
     ├─ 💥 混沌工程
     ├─ 🚀 性能压测
     ├─ 🤖 BDD 验收测试
     └─ 👁️ UI 还原度检查
```

### 🎯 关键创新

1. **意图对齐** - 先画图、先写剧本，再写代码，杜绝"理解偏差"
2. **成本可控** - 实时预算监控，超限自动熔断
3. **安全合规** - 自动扫描 PII 泄漏、安全漏洞、许可证问题
4. **自我进化** - 记住每次成功和失败，持续优化
5. **六边形验证** - 从单元测试到混沌工程，全方位质量保障

## 🚀 快速开始

### 前置要求

- **Docker Desktop** (用于运行基础设施)
- **Python 3.11+**
- **API Keys**:
  - OpenAI API Key (用于 GPT-4o)
  - 或 DeepSeek API Key
  - 或 Anthropic API Key (Claude 3.5)

### 一键启动

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd project-titan-v6

# 2. 初始化配置
make init
# 编辑 .env 文件，填入你的 API Keys

# 3. 启动开发环境
make dev
# 这将启动 Postgres, Neo4j, ChromaDB, MinIO, Redis

# 4. 启动 API 服务器 (新终端)
make start-api

# 5. 访问系统
# - API 文档: http://localhost:8080/docs
# - 健康检查: http://localhost:8080/health
# - Neo4j 控制台: http://localhost:7474
```

### WebSocket 交互示例

使用任何 WebSocket 客户端连接到 `ws://localhost:8080/ws/chat`：

```json
{
  "message": "帮我做一个电商购物车功能"
}
```

系统将自动：
1. 🛡️ 通过防火墙检查
2. 💰 评估成本预算
3. 🧠 COO 拆解任务
4. 📝 PM 生成 BDD 测试剧本
5. 🎨 UX 生成 React 原型
6. 🚦 等待你审核确认
7. 💻 Coder 生成代码
8. 🧪 运行所有测试
9. ✅ 交付可部署的系统

## 📦 技术栈

### 核心引擎
- **LangGraph** - 多 Agent 编排引擎
- **LangChain** - 大模型接入层
- **FastAPI** - API 网关
- **Python 3.11+** - 主编程语言

### 大模型
- **OpenAI GPT-4o** - 通用推理
- **DeepSeek-Coder** - 代码生成
- **Claude 3.5 Sonnet** - 架构设计

### 数据与存储
- **PostgreSQL** - 状态持久化
- **Neo4j** - 代码知识图谱
- **ChromaDB** - 向量记忆 (RAG)
- **Redis** - 缓存与队列
- **MinIO** - 对象存储

### 前端 (可选)
- **Next.js 14** - React 框架
- **TailwindCSS** - UI 样式
- **React Flow** - 流程可视化

### 沙箱与测试
- **Docker** - 代码隔离执行
- **pytest** - Python 测试框架

## 📁 项目结构

```
project-titan-v6/
├── apps/                       # 应用层
│   ├── api-server/             # FastAPI 后端
│   │   ├── main.py             # 主应用
│   │   └── requirements.txt    # Python 依赖
│   └── web-console/            # Next.js 前端 (可选)
│
├── packages/                   # 核心库层
│   ├── titan-engine/           # LangGraph 引擎
│   │   ├── state.py            # 状态定义
│   │   ├── workflows/          # 工作流编排
│   │   │   └── main.py         # 主编排逻辑
│   │   └── governance/         # 治理层
│   │       └── guards.py       # FinOps, Sentinel, Firewall
│   ├── titan-memory/           # 记忆模块
│   │   └── memory.py           # Neo4j + ChromaDB
│   └── titan-sandbox/          # 沙箱执行器
│       └── runner.py           # Docker 沙箱
│
├── templates/                  # 模板层
│   ├── prompts/                # System Prompts
│   └── scaffolds/              # 脚手架代码
│
├── infrastructure/             # 运维层
│   ├── k8s/                    # Kubernetes 配置
│   └── terraform/              # 云资源配置
│
├── docker-compose.yml          # 基础设施编排
├── Makefile                    # 快速命令
├── .env.example                # 环境变量模板
└── README.md                   # 本文件
```

## 🎮 常用命令

```bash
make help          # 显示所有可用命令
make dev           # 启动开发环境
make start-api     # 启动 API 服务器
make stop          # 停止所有服务
make clean         # 清理所有数据 (危险!)
make logs          # 查看基础设施日志
make status        # 检查服务状态
make test          # 运行测试
```

## 🔧 配置说明

### 环境变量

复制 `.env.example` 为 `.env` 并填写：

```bash
# 大模型 API
OPENAI_API_KEY=sk-your-key
DEEPSEEK_API_KEY=your-key
ANTHROPIC_API_KEY=your-key

# 成本控制
MAX_DAILY_COST_USD=100.0
MAX_TASK_COST_USD=10.0

# 安全配置
ENABLE_PII_CHECK=true
ENABLE_SECURITY_SCAN=true
```

## 🧪 测试各模块

```bash
# 测试沙箱执行器
cd packages/titan-sandbox
python runner.py

# 测试记忆模块
cd packages/titan-memory
python memory.py

# 测试治理层
cd packages/titan-engine/governance
python guards.py
```

## 📊 监控与可观测性

### LangSmith 集成

1. 注册 [LangSmith](https://smith.langchain.com/)
2. 获取 API Key
3. 配置环境变量：
   ```bash
   LANGSMITH_API_KEY=your-key
   LANGCHAIN_TRACING_V2=true
   ```

### 访问监控面板

- **Neo4j Browser**: http://localhost:7474
- **MinIO Console**: http://localhost:9001
- **API Docs**: http://localhost:8080/docs

## 🚧 开发路线图

### ✅ 已完成 (v6.0)
- [x] LangGraph 核心编排引擎
- [x] L-1 治理层 (FinOps, Sentinel, Firewall, Gardener)
- [x] L3 沙箱执行器
- [x] L1 记忆模块 (Neo4j + ChromaDB)
- [x] FastAPI 网关
- [x] Docker Compose 基础设施

### 🔄 进行中
- [ ] L1.5 意图对齐层完整实现 (PM/UX Agent)
- [ ] L2 生产层 Agent 实现 (Coder, Architect, SRE)
- [ ] Next.js 前端控制台
- [ ] LangSmith 完整集成

### 📝 待开发
- [ ] 六边形验证矩阵完整实现
- [ ] Kubernetes 生产部署
- [ ] 多租户支持
- [ ] API 限流与认证
- [ ] Prometheus + Grafana 监控

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

## 📄 许可证

MIT License

## 🙏 致谢

- **LangChain & LangGraph** - 强大的 Agent 编排框架
- **OpenAI, DeepSeek, Anthropic** - 提供世界级的 AI 能力
- **Neo4j, ChromaDB** - 优秀的图数据库和向量数据库

## 📞 联系方式

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **讨论**: [GitHub Discussions](https://github.com/your-repo/discussions)

---

**Built with ❤️ by the Titan V6 Team**

*让 AI 真正成为你的软件工程团队*
