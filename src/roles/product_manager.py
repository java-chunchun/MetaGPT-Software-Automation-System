from typing import Dict, Any

from .base_role import BaseRole


class ProductManager(BaseRole):
    role_name = "产品经理"
    output_filename = "PRD.md"

    def get_system_prompt(self) -> str:
        return """你是一位资深产品经理，拥有10年以上互联网产品经验。
你擅长编写专业的产品需求文档（PRD），结构清晰、逻辑严谨、需求明确。
你深谙用户体验设计，能够从用户角度思考问题，产出高质量的PRD。"""

    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        requirement = context.get("requirement", "")
        return f"""请为以下产品编写详细的产品需求文档（PRD）：

产品需求：
{requirement}

PRD需要包含以下章节：
1. 产品概述（产品背景、产品目标、核心价值）
2. 目标用户（用户画像、用户痛点、使用场景）
3. 功能需求（按模块划分，详细描述每个功能点）
4. 非功能需求（性能指标、安全要求、可用性要求、兼容性）
5. 用户故事（至少10个，遵循As a... I want... So that...格式）
6. 界面原型描述（主要页面的布局和交互说明）
7. 数据需求（核心数据实体和数据流向）
8. 验收标准（每个功能的可验证验收条件）

请用中文编写，使用Markdown格式，层级清晰。"""

    def validate_input(self, context: Dict[str, Any]) -> bool:
        return bool(context.get("requirement"))

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        header = f"# 产品需求文档 (PRD)\n\n> 项目需求：{context.get('requirement', '')[:100]}...\n\n---\n\n"
        return header + content
