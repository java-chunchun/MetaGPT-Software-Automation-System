from typing import Dict, Any

from .base_role import BaseRole


class TestEngineer(BaseRole):
    role_name = "测试工程师"
    output_filename = "测试用例.md"

    def get_system_prompt(self) -> str:
        return """你是一位专业测试工程师，拥有丰富的软件测试经验。
你擅长设计全面的测试用例，覆盖功能、性能、安全、兼容性等多个维度。
你熟悉黑盒测试、白盒测试、自动化测试等多种测试方法。"""

    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        prd = context.get("prd", "")[:1000]
        code = context.get("code", "")[:1000]
        return f"""请根据以下PRD和代码编写完整的测试用例：

PRD概要：
{prd}

代码概要：
{code}

测试文档需要包含：
1. 测试策略（测试范围、测试方法、测试工具）
2. 测试环境（硬件环境、软件环境、测试数据准备）
3. 功能测试用例（至少15个，使用表格形式）
   - 用例编号
   - 测试模块
   - 测试场景
   - 前置条件
   - 测试步骤
   - 预期结果
   - 优先级
4. 接口测试用例（至少10个，覆盖主要API）
5. 性能测试方案（测试场景、性能指标、测试工具）
6. 安全测试要点（SQL注入、XSS、CSRF、权限控制等）
7. 兼容性测试（浏览器、设备、系统版本）
8. 回归测试策略
9. 缺陷管理流程

请用中文编写，测试用例使用Markdown表格形式。"""

    def validate_input(self, context: Dict[str, Any]) -> bool:
        return bool(context.get("prd")) and bool(context.get("code"))

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        header = "# 测试用例文档\n\n---\n\n"
        return header + content
