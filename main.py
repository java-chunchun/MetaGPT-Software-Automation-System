#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================
# MetaGPT 软件开发自动化系统入口
# ============================================

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import argparse
import logging

from src.software_company import SoftwareCompany
from src.config import Config
from src.utils.logger import setup_logging

logger = logging.getLogger(__name__)


def run_demo():
    print("=" * 60)
    print("  MetaGPT 软件开发自动化系统")
    print("=" * 60)

    config = Config.from_env()
    setup_logging(config.log_dir, config.log_level, config.debug)

    if not config.validate():
        print("\n⚠️  警告: 请设置 OPENAI_API_KEY 环境变量")
        print("   export OPENAI_API_KEY='your-api-key'")
        print("   或在 .env 文件中配置\n")
        return

    company = SoftwareCompany(config)

    requirement = """开发一个在线图书管理系统，要求：
1. 用户可以注册、登录
2. 支持图书的增删改查
3. 支持借阅和归还功能
4. 管理员可以管理用户和图书
5. 提供借阅统计报表
"""

    print(f"\n📋 产品需求:\n{requirement}")
    print("\n🚀 开始自动化开发流程...")
    print("=" * 60)

    results = company.develop(requirement)

    print("\n" + "=" * 60)
    print("✅ 开发完成！产出物：")
    print("=" * 60)
    print(f"  项目ID: {results['project_id']}")
    print(f"  1. PRD文档: {results['prd']['path']}")
    print(f"  2. 架构设计: {results['design']['path']}")
    print(f"  3. 开发计划: {results['plan']['path']}")
    print(f"  4. 核心代码: {results['code']['path']}")
    print(f"  5. 代码评审: {results['review']['path']}")
    print(f"  6. 测试用例: {results['tests']['path']}")
    print(f"\n📁 所有文件保存在: {results['output_dir']}")


def run_server():
    try:
        import uvicorn
        from src.api.app import create_app
        from src.config import Config

        config = Config.from_env()
        setup_logging(config.log_dir, config.log_level, config.debug)

        app = create_app(config)

        print(f"🚀 启动Web服务器: http://{config.server_host}:{config.server_port}")
        uvicorn.run(app, host=config.server_host, port=config.server_port)
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install fastapi uvicorn")


def main():
    parser = argparse.ArgumentParser(description="MetaGPT 软件开发自动化")
    parser.add_argument("--demo", action="store_true", help="演示模式")
    parser.add_argument("--server", action="store_true", help="启动Web服务器")
    parser.add_argument("--list", action="store_true", help="列出历史项目")
    args = parser.parse_args()

    if args.demo:
        run_demo()
    elif args.server:
        run_server()
    elif args.list:
        config = Config.from_env()
        setup_logging(config.log_dir, config.log_level, config.debug)
        company = SoftwareCompany(config)
        projects = company.list_projects()
        print(f"\n📋 历史项目 (共 {len(projects)} 个):")
        print("-" * 60)
        for p in projects:
            print(f"  [{p['created_at_str']}] {p['project_id']} - {p['requirement'][:50]}...")
        print()
    else:
        parser.print_help()
        print("\n示例:")
        print("  python main.py --demo    # 运行演示")
        print("  python main.py --server  # 启动Web服务器")
        print("  python main.py --list    # 列出历史项目")


if __name__ == "__main__":
    main()
