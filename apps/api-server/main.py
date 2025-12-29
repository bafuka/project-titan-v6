"""
Project Titan V6 - FastAPI 主应用
这是 AI 软件工厂的网关入口
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pydantic import BaseModel
import structlog
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入 Titan 引擎
from titan_engine_integration import get_engine

# 配置日志
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("🚀 Project Titan V6 启动中...")
    logger.info("📊 初始化系统组件...")

    # 初始化 Titan 引擎
    try:
        engine = get_engine()
        logger.info("✅ Titan V6 引擎已初始化")
    except Exception as e:
        logger.error(f"❌ 引擎初始化失败: {str(e)}")
        raise

    # TODO: 初始化数据库连接池
    # TODO: 初始化 Neo4j 连接
    # TODO: 初始化 ChromaDB 客户端

    logger.info("✅ 系统就绪，等待指令...")

    yield

    # 关闭时
    logger.info("🛑 关闭连接...")
    # TODO: 关闭数据库连接


# 创建 FastAPI 应用
app = FastAPI(
    title="Project Titan V6 API",
    description="AI 软件工程自动化系统",
    version="6.0.0",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")


# ==========================================
# L-1: 治理层 - 健康检查
# ==========================================
@app.get("/health")
async def health_check():
    """系统健康检查"""
    return {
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


@app.get("/")
async def root():
    """根路径 - 返回前端页面"""
    return FileResponse("static/index.html")


# ==========================================
# L0: 人类交互层 - WebSocket 聊天
# ==========================================
class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"👤 新用户连接，当前连接数: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"👋 用户断开，当前连接数: {len(self.active_connections)}")

    async def send_message(self, message: dict, websocket: WebSocket):
        """发送消息到客户端"""
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """广播消息到所有连接"""
        for connection in self.active_connections:
            await connection.send_json(message)


manager = ConnectionManager()


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """
    WebSocket 聊天端点 - L0 人类与 AI 的交互接口

    这里是用户与 Titan V6 对话的入口
    所有需求都通过这个管道进入系统
    """
    await manager.connect(websocket)

    try:
        # 发送欢迎消息
        await manager.send_message({
            "type": "system",
            "content": "🚀 Titan V6 已就绪。请告诉我您想要构建什么软件？",
            "timestamp": None
        }, websocket)

        while True:
            # 接收用户消息
            data = await websocket.receive_json()
            user_message = data.get("message", "")

            logger.info(f"📥 收到用户指令: {user_message}")

            # 回显用户消息
            await manager.send_message({
                "type": "user",
                "content": user_message,
                "timestamp": None
            }, websocket)

            # 获取 Titan 引擎
            engine = get_engine()

            # 流式处理用户请求
            async for event in engine.process_request(user_message):
                event_type = event.get("type")

                if event_type == "error":
                    await manager.send_message({
                        "type": "error",
                        "content": event.get("message"),
                        "session_id": event.get("session_id"),
                        "timestamp": None
                    }, websocket)

                elif event_type == "agent_update":
                    agent_name = event.get("agent", "Unknown")
                    message = event.get("message", "")

                    await manager.send_message({
                        "type": "agent",
                        "agent": agent_name,
                        "content": message,
                        "data": event.get("data"),
                        "session_id": event.get("session_id"),
                        "timestamp": None
                    }, websocket)

                elif event_type == "human_review_required":
                    await manager.send_message({
                        "type": "review_required",
                        "content": "请审核 UI 原型和 BDD 测试剧本",
                        "ui_prototype": event.get("ui_prototype"),
                        "bdd_specs": event.get("bdd_specs"),
                        "task_breakdown": event.get("task_breakdown", []),
                        "session_id": event.get("session_id"),
                        "timestamp": None
                    }, websocket)

                elif event_type == "workflow_complete":
                    await manager.send_message({
                        "type": "system",
                        "content": f"✅ 任务完成! Token 消耗: {event.get('token_count', 0)}",
                        "session_id": event.get("session_id"),
                        "timestamp": None
                    }, websocket)

                else:
                    # 其他事件类型
                    await manager.send_message({
                        "type": "system",
                        "content": event.get("message", ""),
                        "session_id": event.get("session_id"),
                        "timestamp": None
                    }, websocket)

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"❌ WebSocket 错误: {str(e)}")
        manager.disconnect(websocket)


# ==========================================
# L1: 任务管理 API
# ==========================================
@app.post("/api/v1/tasks")
async def create_task(request: dict):
    """创建新任务"""
    # TODO: 实现任务创建逻辑
    return {"task_id": "placeholder", "status": "pending"}


@app.get("/api/v1/tasks/{task_id}")
async def get_task(task_id: str):
    """获取任务状态"""
    # TODO: 从数据库查询任务
    return {"task_id": task_id, "status": "running"}


# ==========================================
# L1.5: 人类审核 API
# ==========================================
class ApprovalRequest(BaseModel):
    """审核请求"""
    approved: bool
    feedback: str = ""


@app.post("/api/v1/approval/{session_id}")
async def approve_task(session_id: str, request: ApprovalRequest):
    """
    L1.5 人类审核关卡
    用户在这里批准或拒绝 UI 原型和 BDD 剧本
    """
    engine = get_engine()

    logger.info(
        "📝 收到审核请求",
        session_id=session_id,
        approved=request.approved
    )

    # 使用 engine 的 continue_after_review 方法继续执行
    # 注意：这里需要处理异步生成器
    results = []
    async for event in engine.continue_after_review(
        session_id,
        request.approved,
        request.feedback
    ):
        results.append(event)
        # 也可以通过 WebSocket 推送事件到前端
        # 这里简化处理，只收集结果

    return {
        "session_id": session_id,
        "approved": request.approved,
        "events": len(results),
        "status": "继续执行中" if request.approved else "已拒绝"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8080)),
        reload=os.getenv("API_RELOAD", "true").lower() == "true"
    )
