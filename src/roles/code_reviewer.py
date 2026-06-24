from typing import Dict, Any

from .base_role import BaseRole


class CodeReviewer(BaseRole):
    role_name = "代码评审工程师"
    output_filename = "代码评审报告.md"

    def get_system_prompt(self) -> str:
        return """你是一位资深代码评审专家，拥有丰富的代码审查经验。
你擅长发现代码中的潜在问题，包括代码质量、安全漏洞、性能问题、架构问题等。
你的评审意见具体、可操作，能够帮助团队提升代码质量。"""

    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        code = context.get("code", "")
        design = context.get("design", "")[:1000]
        return f"""请对以下代码进行专业的代码评审：

架构设计参考：
{design}

待评审代码：
{code}

代码评审报告需要包含：
1. 总体评价（代码质量评分、优点概述、主要问题）
2. 代码规范性检查
   - 命名规范
   - 代码格式
   - 注释完整性
3. 代码质量问题
   - 代码重复
   - 函数/类复杂度
   - 设计模式应用
   - 可维护性
4. 潜在Bug分析
   - 边界条件处理
   - 错误处理完备性
   - 并发问题
   - 资源泄漏
5. 安全漏洞检查
   - 输入验证
   - SQL注入风险
   - XSS风险
   - 敏感信息泄露
6. 性能问题
   - 算法复杂度
   - 数据库查询优化
   - 缓存使用
7. 具体修改建议（按优先级排序，每个建议包含问题描述、修改方案、代码示例）
8. 改进优先级列表（高/中/低）

请用中文编写，使用Markdown格式。"""

    def validate_input(self, context: Dict[str, Any]) -> bool:
        return bool(context.get("code"))

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        header = "# 代码评审报告\n\n---\n\n"
        return header + content
