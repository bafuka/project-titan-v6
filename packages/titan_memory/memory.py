"""
Titan Memory - L1 记忆与知识图谱模块

包含两个核心组件:
1. Neo4j 知识图谱 - 存储代码依赖关系、架构拓扑
2. ChromaDB 向量记忆 - 存储历史经验、错误案例
"""
from neo4j import GraphDatabase
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import structlog

logger = structlog.get_logger()


# ==========================================
# Neo4j 知识图谱管理器
# ==========================================
class CodeKnowledgeGraph:
    """
    代码知识图谱

    存储:
    - 类/函数/模块之间的依赖关系
    - API 调用链路
    - 数据库 schema 关系
    - 服务间调用拓扑
    """

    def __init__(self, uri: str, user: str, password: str):
        """
        初始化 Neo4j 连接

        Args:
            uri: Neo4j URI (bolt://localhost:7687)
            user: 用户名
            password: 密码
        """
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        logger.info("🕸️ Neo4j 知识图谱已连接", uri=uri)

    def close(self):
        """关闭连接"""
        self.driver.close()

    def create_code_node(
        self,
        node_type: str,
        name: str,
        properties: Dict = None
    ):
        """
        创建代码节点

        Args:
            node_type: 节点类型 (Class, Function, Module, Service)
            name: 节点名称
            properties: 附加属性
        """
        properties = properties or {}

        with self.driver.session() as session:
            query = f"""
            MERGE (n:{node_type} {{name: $name}})
            SET n += $properties
            RETURN n
            """
            result = session.run(query, name=name, properties=properties)
            logger.debug(f"📝 创建节点: {node_type}:{name}")
            return result.single()

    def create_dependency(
        self,
        from_type: str,
        from_name: str,
        to_type: str,
        to_name: str,
        relation: str = "DEPENDS_ON"
    ):
        """
        创建依赖关系

        Args:
            from_type: 源节点类型
            from_name: 源节点名称
            to_type: 目标节点类型
            to_name: 目标节点名称
            relation: 关系类型
        """
        with self.driver.session() as session:
            query = f"""
            MATCH (a:{from_type} {{name: $from_name}})
            MATCH (b:{to_type} {{name: $to_name}})
            MERGE (a)-[r:{relation}]->(b)
            RETURN r
            """
            session.run(query, from_name=from_name, to_name=to_name)
            logger.debug(f"🔗 创建关系: {from_name} -> {to_name}")

    def find_dependencies(self, node_type: str, node_name: str) -> List[str]:
        """
        查找某个节点的所有依赖

        Args:
            node_type: 节点类型
            node_name: 节点名称

        Returns:
            依赖节点名称列表
        """
        with self.driver.session() as session:
            query = f"""
            MATCH (n:{node_type} {{name: $name}})-[:DEPENDS_ON]->(dep)
            RETURN dep.name as dependency
            """
            result = session.run(query, name=node_name)
            dependencies = [record["dependency"] for record in result]
            logger.info(f"🔍 查询依赖: {node_name} -> {dependencies}")
            return dependencies

    def find_reverse_dependencies(
        self,
        node_type: str,
        node_name: str
    ) -> List[str]:
        """
        查找谁依赖了这个节点 (反向查询)

        用于影响分析: 如果修改这个模块，会影响哪些上游?
        """
        with self.driver.session() as session:
            query = f"""
            MATCH (n:{node_type} {{name: $name}})<-[:DEPENDS_ON]-(dependent)
            RETURN dependent.name as reverse_dependency
            """
            result = session.run(query, name=node_name)
            dependents = [record["reverse_dependency"] for record in result]
            logger.info(f"🔍 反向依赖: {dependents} -> {node_name}")
            return dependents

    def analyze_code_from_ast(self, code: str, language: str = "python"):
        """
        从代码中提取依赖关系

        使用 tree-sitter 解析 AST，提取:
        - import 语句
        - 函数调用
        - 类继承关系

        Args:
            code: 源代码
            language: 编程语言
        """
        # TODO: 使用 tree-sitter 解析 AST
        # - 提取 import 语句
        # - 提取函数调用
        # - 写入 Neo4j

        logger.info("🌲 AST 解析 (占位符)")
        pass

    def get_system_architecture(self) -> Dict:
        """
        获取整个系统的架构拓扑

        返回所有服务、模块、依赖关系的完整视图
        """
        with self.driver.session() as session:
            query = """
            MATCH (n)-[r]->(m)
            RETURN n.name as from, type(r) as relation, m.name as to
            LIMIT 100
            """
            result = session.run(query)

            edges = [
                {
                    "from": record["from"],
                    "relation": record["relation"],
                    "to": record["to"]
                }
                for record in result
            ]

            return {"edges": edges}


# ==========================================
# ChromaDB 向量记忆管理器
# ==========================================
class VectorMemory:
    """
    向量记忆库

    存储:
    - 历史成功案例 (RAG 检索)
    - 历史失败案例 (错题本)
    - 设计模式库
    - 常见问题解决方案
    """

    def __init__(self, host: str = "localhost", port: int = 8000):
        """
        初始化 ChromaDB 客户端

        Args:
            host: ChromaDB 主机
            port: ChromaDB 端口
        """
        self.client = chromadb.HttpClient(
            host=host,
            port=port,
            settings=Settings(anonymized_telemetry=False)
        )

        # 创建集合
        self.success_cases = self.client.get_or_create_collection(
            name="success_cases",
            metadata={"description": "历史成功案例"}
        )

        self.failure_cases = self.client.get_or_create_collection(
            name="failure_cases",
            metadata={"description": "错题本 - 历史失败案例"}
        )

        self.design_patterns = self.client.get_or_create_collection(
            name="design_patterns",
            metadata={"description": "设计模式库"}
        )

        logger.info("📚 ChromaDB 向量记忆已连接", host=host, port=port)

    def store_success_case(
        self,
        task_description: str,
        solution: str,
        metadata: Dict = None
    ):
        """
        存储成功案例

        Args:
            task_description: 任务描述
            solution: 解决方案 (代码/配置)
            metadata: 元数据 (标签、评分等)
        """
        metadata = metadata or {}

        self.success_cases.add(
            documents=[solution],
            metadatas=[{
                "task": task_description,
                "type": "success",
                **metadata
            }],
            ids=[f"success_{hash(task_description)}"]
        )

        logger.info("✅ 成功案例已存储", task=task_description)

    def store_failure_case(
        self,
        task_description: str,
        error: str,
        attempted_solution: str,
        metadata: Dict = None
    ):
        """
        存储失败案例 (错题本)

        Args:
            task_description: 任务描述
            error: 错误信息
            attempted_solution: 尝试的解决方案
            metadata: 元数据
        """
        metadata = metadata or {}

        self.failure_cases.add(
            documents=[f"Error: {error}\nAttempted: {attempted_solution}"],
            metadatas=[{
                "task": task_description,
                "error": error,
                "type": "failure",
                **metadata
            }],
            ids=[f"failure_{hash(task_description + error)}"]
        )

        logger.warning("❌ 失败案例已记录", task=task_description, error=error)

    def retrieve_similar_cases(
        self,
        query: str,
        n_results: int = 3
    ) -> List[Dict]:
        """
        检索相似的历史案例 (RAG)

        Args:
            query: 查询描述
            n_results: 返回结果数量

        Returns:
            相似案例列表
        """
        results = self.success_cases.query(
            query_texts=[query],
            n_results=n_results
        )

        cases = []
        if results["documents"]:
            for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
                cases.append({
                    "solution": doc,
                    "metadata": meta
                })

        logger.info(f"🔍 检索到 {len(cases)} 个相似案例")
        return cases

    def learn_from_failure(self, task: str) -> Optional[str]:
        """
        从错题本中学习

        如果之前有类似任务失败过，返回失败原因和建议
        """
        results = self.failure_cases.query(
            query_texts=[task],
            n_results=1
        )

        if results["metadatas"] and len(results["metadatas"][0]) > 0:
            error = results["metadatas"][0][0].get("error")
            logger.warning(f"⚠️ 历史上有类似失败: {error}")
            return error

        return None


# ==========================================
# 统一记忆管理器
# ==========================================
class TitanMemory:
    """
    Titan 记忆管理器

    集成知识图谱和向量记忆
    """

    def __init__(
        self,
        neo4j_uri: str = "bolt://localhost:7687",
        neo4j_user: str = "neo4j",
        neo4j_password: str = "titan_password",
        chroma_host: str = "localhost",
        chroma_port: int = 8000
    ):
        self.graph = CodeKnowledgeGraph(neo4j_uri, neo4j_user, neo4j_password)
        self.vector = VectorMemory(chroma_host, chroma_port)

        logger.info("🧠 Titan 记忆系统已初始化")

    def close(self):
        """关闭所有连接"""
        self.graph.close()


# ==========================================
# 测试示例
# ==========================================
if __name__ == "__main__":
    # 初始化记忆系统
    memory = TitanMemory()

    # 示例 1: 存储代码依赖
    memory.graph.create_code_node("Module", "user_service")
    memory.graph.create_code_node("Module", "database")
    memory.graph.create_dependency("Module", "user_service", "Module", "database")

    # 示例 2: 存储成功案例
    memory.vector.store_success_case(
        task_description="实现用户登录功能",
        solution="使用 JWT + Redis 实现...",
        metadata={"tags": ["auth", "jwt"]}
    )

    # 示例 3: 检索相似案例
    cases = memory.vector.retrieve_similar_cases("如何实现用户认证?")
    print(cases)

    memory.close()
