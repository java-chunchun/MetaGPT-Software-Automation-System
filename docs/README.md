# MetaGPT 软件开发自动化系统

> 基于 **MetaGPT** 理念构建的多 Agent 协作软件开发自动化系统，模拟完整软件公司开发流程，实现从需求到代码的全链路自动化。

## 🌟 项目亮点

### 技术架构亮点

| 技术点 | 描述 |
|--------|------|
| **多 Agent 协作** | 6个专业角色Agent协同工作，模拟真实软件开发流程 |
| **设计模式应用** | 工厂模式、策略模式、模板方法模式、装饰器模式 |
| **工程化能力** | 重试机制、缓存系统、结构化日志、配置管理 |
| **Web 服务** | FastAPI 提供 RESTful API + 可视化前端界面 |
| **项目管理** | 历史记录、项目持久化、产出物追溯 |
| **测试体系** | 单元测试、集成测试、Mock 测试，覆盖率高 |

### 角色协作流程

```
产品经理 → 架构师 → 项目经理 → 开发工程师 → 代码评审 → 测试工程师
   PRD    架构设计   开发计划      代码       评审报告    测试用例
```

## 🏗️ 系统架构

### 技术栈

| 层级 | 技术选型 |
|------|----------|
| **前端** | 原生 HTML/CSS/JavaScript，响应式设计 |
| **后端框架** | FastAPI（高性能异步 Web 框架） |
| **LLM 集成** | LangChain + OpenAI GPT-4 |
| **配置管理** | python-dotenv + 多环境配置 |
| **缓存系统** | 基于文件的 TTL 缓存 |
| **测试框架** | Pytest + pytest-asyncio |

### 目录结构

```
MetaGPT-Software-Company/
├── src/                          # 核心源码
│   ├── api/                      # Web API 层
│   │   ├── app.py                # FastAPI 应用工厂
│   │   ├── routers/              # API 路由（开发/项目/系统）
│   │   ├── schemas/              # Pydantic 数据模型
│   │   └── deps.py               # 依赖注入
│   ├── roles/                    # 角色模块（模板方法 + 工厂模式）
│   │   ├── base_role.py          # 抽象基类
│   │   ├── product_manager.py    # 产品经理
│   │   ├── architect.py          # 架构师
│   │   ├── project_manager.py    # 项目经理
│   │   ├── engineer.py           # 开发工程师
│   │   ├── code_reviewer.py      # 代码评审工程师
│   │   ├── test_engineer.py      # 测试工程师
│   │   └── role_factory.py       # 角色工厂
│   ├── llm/                      # LLM 提供者（策略模式）
│   │   ├── base_provider.py      # 抽象基类 + 重试装饰器
│   │   ├── openai_provider.py    # OpenAI 实现
│   │   └── provider_factory.py   # 提供者工厂
│   ├── utils/                    # 工具模块
│   │   ├── cache.py              # LLM 响应缓存
│   │   ├── history.py            # 项目历史记录
│   │   └── logger.py             # 结构化日志
│   ├── config.py                 # 配置管理
│   └── software_company.py       # 核心编排类
├── web/
│   └── static/
│       └── index.html            # 前端界面
├── tests/                        # 测试套件
│   ├── conftest.py               # 测试夹具
│   ├── test_config.py            # 配置模块测试
│   ├── test_roles.py             # 角色模块测试
│   ├── test_cache.py             # 缓存模块测试
│   ├── test_history.py           # 历史记录测试
│   └── test_company.py           # 集成测试
├── docs/                         # 文档
├── main.py                       # 入口程序
├── requirements.txt              # 依赖
└── .env.example                  # 环境变量示例
```

## 🎭 角色说明

| 角色 | 职责 | 产出物 |
|------|------|--------|
| 📋 **产品经理** | 需求分析、PRD编写、用户故事 | `PRD.md` |
| 🏗️ **架构师** | 系统设计、技术选型、数据库设计 | `架构设计.md` |
| 📊 **项目经理** | 计划制定、任务分解、风险管理 | `开发计划.md` |
| 💻 **开发工程师** | 代码实现、业务逻辑、API接口 | `core_code.py` |
| 🔍 **代码评审工程师** | 代码审查、质量评估、改进建议 | `代码评审报告.md` |
| 🧪 **测试工程师** | 测试设计、用例编写、测试方案 | `测试用例.md` |

## 🚀 快速开始

### 环境要求

- Python 3.9+
- OpenAI API Key

### 安装步骤

```bash
# 1. 克隆项目
git clone <repository-url>
cd MetaGPT-Software-Company

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key
```

### 运行方式

#### 方式一：命令行演示

```bash
python main.py --demo
```

#### 方式二：Web 界面（推荐）

```bash
python main.py --server
```

访问 http://localhost:8000 查看可视化界面。

#### 方式三：API 调用

```bash
# 启动服务器
python main.py --server

# 调用 API
curl -X POST http://localhost:8000/api/develop \
  -H "Content-Type: application/json" \
  -d '{"requirement": "开发一个图书管理系统"}'
```

### 查看历史项目

```bash
python main.py --list
```

## 📡 API 文档

启动服务后访问：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 主要接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/develop` | POST | 启动开发流程 |
| `/api/develop/async` | POST | 异步启动开发 |
| `/api/develop/async/{task_id}` | GET | 查询异步进度 |
| `/api/projects` | GET | 获取项目列表 |
| `/api/projects/{id}` | GET | 获取项目详情 |
| `/api/system/stats` | GET | 系统统计信息 |
| `/api/system/cache/clear` | POST | 清除缓存 |
| `/api/system/roles` | GET | 获取角色列表 |

## 🧪 测试

运行完整测试套件：

```bash
pytest tests/ -v
```

运行覆盖率：

```bash
pytest tests/ --cov=src --cov-report=html
```

## 🛠️ 核心设计

### 设计模式应用

1. **模板方法模式** (`BaseRole`)
   - 定义角色执行的骨架流程
   - 子类实现具体的 prompt 和验证逻辑
   - 统一的前置/后置处理钩子

2. **工厂模式** (`RoleFactory`, `LLMProviderFactory`)
   - 角色对象的统一创建入口
   - 支持动态扩展新角色
   - 解耦创建与使用

3. **策略模式** (`BaseLLMProvider`)
   - LLM 提供者可插拔
   - 便于扩展多种大模型
   - 统一的接口规范

4. **装饰器模式** (`retry` 装饰器)
   - 透明的重试机制
   - 指数退避策略
   - 与业务逻辑解耦

### 工程化特性

- **重试机制**：API 调用失败自动重试，指数退避
- **缓存系统**：LLM 响应缓存，节省 token 消耗
- **结构化日志**：控制台 + 文件滚动日志
- **配置校验**：启动时验证配置完整性
- **错误处理**：统一的异常处理和错误提示

## 📝 简历描述参考

> **MetaGPT 多Agent软件开发自动化系统** | 独立开发 | 2024
>
> - 基于MetaGPT理念设计实现多Agent协作系统，包含6个专业角色（产品经理、架构师、项目经理、开发工程师、代码评审、测试工程师），模拟真实软件公司全流程开发
> - 应用多种设计模式构建可扩展架构：模板方法模式定义角色执行骨架、工厂模式统一创建角色对象、策略模式支持多LLM提供商切换、装饰器模式实现重试机制
> - 基于FastAPI构建RESTful API服务，搭配响应式前端界面，提供可视化的开发流程演示和项目管理功能
> - 完善工程化能力：LLM响应缓存（MD5摘要+TTL过期）、结构化日志系统、多环境配置管理、统一错误处理和重试机制
> - 完整的测试体系：单元测试、集成测试、Mock测试，覆盖配置、角色、缓存、历史记录等核心模块

## 📄 License

MIT License
