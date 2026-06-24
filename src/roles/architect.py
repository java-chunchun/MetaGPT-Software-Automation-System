from typing import Dict, Any

from .base_role import BaseRole


class Architect(BaseRole):
    role_name = "架构师"
    output_filename = "架构设计.md"

    def get_system_prompt(self) -> str:
        return """你是一位资深系统架构师，拥有丰富的高并发、高可用系统设计经验。
你擅长设计可扩展、可维护的系统架构，对微服务、分布式系统有深入理解。
你的设计文档包含清晰的架构图描述、合理的技术选型和详细的接口设计。"""

    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        prd = context.get("prd", "")
        return f"""请根据以下PRD设计完整的系统架构方案：

{prd}

架构设计文档需要包含：
1. 系统总体架构（分层架构描述、核心模块关系图）
2. 技术栈选择及选型理由（后端框架、数据库、缓存、消息队列等）
3. 模块划分与职责定义（每个模块的功能和接口）
4. 数据库设计（ER图描述、核心表结构、索引设计）
5. API接口设计（RESTful风格，包含请求/响应格式）
6. 部署架构（开发/测试/生产环境、容器化方案）
7. 安全设计（认证授权、数据加密、防攻击策略）
8. 性能优化方案（缓存策略、数据库优化、负载均衡）
9. 扩展性设计（水平扩展、垂直扩展思路）
10. 容错与降级方案（熔断、限流、降级策略）

请用中文编写，使用Markdown格式。"""

    def validate_input(self, context: Dict[str, Any]) -> bool:
        return bool(context.get("prd"))

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        header = "# 系统架构设计文档\n\n---\n\n"
        return header + content
