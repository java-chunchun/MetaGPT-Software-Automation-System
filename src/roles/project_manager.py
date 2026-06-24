from typing import Dict, Any

from .base_role import BaseRole


class ProjectManager(BaseRole):
    role_name = "项目经理"
    output_filename = "开发计划.md"

    def get_system_prompt(self) -> str:
        return """你是一位敏捷项目管理专家，拥有PMP认证和丰富的软件开发项目管理经验。
你擅长制定合理的开发计划、进行任务分解和人员分配，能够有效管理项目风险。
你熟悉Scrum、Kanban等敏捷方法论，注重交付价值和持续改进。"""

    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        prd = context.get("prd", "")[:1500]
        design = context.get("design", "")[:1500]
        return f"""请根据以下PRD和架构设计制定详细的开发计划：

PRD概要：
{prd}

架构设计概要：
{design}

开发计划需要包含：
1. 项目概述（项目目标、范围、关键里程碑）
2. 团队组织（角色配置、人员分工、沟通机制）
3. 迭代计划（4个Sprint，每个Sprint 2周）
   - Sprint目标
   - 任务分解（用户故事拆分）
   - 故事点估算
   - 负责人分配
4. 甘特图式时间线描述
5. 风险评估与应对措施（至少5个风险点）
6. 质量保证计划（代码审查、测试策略、验收标准）
7. 交付物清单（每个阶段的产出物）
8. 沟通与汇报机制

请用中文编写，使用Markdown格式，包含具体的时间节点和可量化的指标。"""

    def validate_input(self, context: Dict[str, Any]) -> bool:
        return bool(context.get("prd")) and bool(context.get("design"))

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        header = "# 项目开发计划\n\n---\n\n"
        return header + content
