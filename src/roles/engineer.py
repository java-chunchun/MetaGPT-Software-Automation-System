from typing import Dict, Any

from .base_role import BaseRole


class Engineer(BaseRole):
    role_name = "开发工程师"
    output_filename = "core_code.py"

    def get_system_prompt(self) -> str:
        return """你是一位资深全栈开发工程师，精通Python和现代Web开发技术栈。
你擅长编写高质量、可维护、高性能的代码，遵循最佳实践和设计模式。
你的代码结构清晰、注释完善、错误处理完备、类型提示完整。"""

    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        design = context.get("design", "")[:2000]
        return f"""请根据以下架构设计编写核心代码（Python）：

架构设计概要：
{design}

请编写以下内容：
1. 数据模型定义（使用SQLAlchemy ORM，包含完整的字段定义和关系映射）
2. API接口实现（使用FastAPI，包含路由、请求/响应模型）
3. 核心业务逻辑层（Service层，包含业务规则处理）
4. 数据访问层（Repository层，封装数据库操作）
5. 工具类和常量定义
6. 错误处理和异常定义
7. 配置管理

代码要求：
- 完整的类型提示（Type Hints）
- 遵循PEP8编码规范
- 详细的中文注释和文档字符串（docstring）
- 统一的错误处理机制
- 日志记录
- 输入参数校验（使用Pydantic）

请输出完整的可运行Python代码，使用Markdown代码块格式。"""

    def validate_input(self, context: Dict[str, Any]) -> bool:
        return bool(context.get("design"))

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        if "```python" in content and "```" in content:
            start = content.find("```python") + len("```python")
            end = content.rfind("```")
            content = content[start:end].strip()
        return content
