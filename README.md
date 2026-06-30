# SQLite Web Console

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.95%2B-green)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/tests-71%20passing-brightgreen)](tests/)

> 一个优雅、安全的 SQLite 数据库 Web 管理工具，无需安装，开箱即用。

## 🌟 为什么选择 SQLite Web Console？

- 🚀 **零配置启动**：一行命令即可运行
- 🛡️ **企业级安全**：内置只读模式、密码认证、SQL 注入防护
- 📱 **全设备适配**：PC、平板、手机都能流畅使用
- 🔄 **完整 CRUD**：增删改查、分页、排序、搜索一应俱全
- 📤 **一键导出**：CSV/JSON/SQL 格式随意切换

## 🚀 核心功能

- 📊 **数据库管理**：上传并管理 .db/.sqlite/.sqlite3 数据库文件
- 📝 **智能查询编辑器**：语法高亮、自动补全、历史记录
- 📋 **数据浏览与编辑**：支持分页、排序、搜索、行内编辑、删除
- 🗂️ **表结构管理**：查看表结构、索引、触发器信息
- 💾 **数据导出**：支持 CSV、JSON、SQL 格式导出
- 🔐 **安全特性**：只读模式、密码保护、SQL 注入防护
- 🎨 **现代化界面**：响应式设计、暗色/亮色主题切换

## 📸 截图

![SQLite Web Console](screenshots/screenshot.png)

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.9+ / FastAPI / SQLite3 |
| 前端 | Vanilla JavaScript / HTML5 / CSS3 |
| 部署 | Uvicorn / Gunicorn |
| 测试 | Pytest（71+ 测试用例） |

## ✨ 适用场景

- **数据分析师**：快速查看和分析 SQLite 数据
- **开发者**：本地调试数据库、验证查询
- **DBA 管理员**：远程管理 SQLite 数据库
- **教育场景**：学习 SQL 语法和数据库概念

## 📦 快速开始

```bash
# 克隆项目
git clone https://github.com/applebj2018/sqlite3_web_console.git
cd sqlite3_web_console

# 安装依赖
pip install -e ".[dev]"

# 启动服务（指定数据库文件）
python main.py /path/to/your/database.db

# 带密码保护
python main.py /path/to/your/database.db --password mysecret

# 只读模式
python main.py /path/to/your/database.db --read-only

# 自定义端口和地址
python main.py /path/to/your/database.db --port 9000 --host 0.0.0.0
```

启动后访问 `http://127.0.0.1:8080`

## 环境变量配置

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `SQLITE_CONSOLE_DB_PATH` | - | 数据库文件路径 |
| `SQLITE_CONSOLE_DB_PATHS` | - | 多数据库路径（逗号分隔） |
| `SQLITE_CONSOLE_PORT` | 8080 | 监听端口 |
| `SQLITE_CONSOLE_HOST` | 127.0.0.1 | 监听地址 |
| `SQLITE_CONSOLE_PASSWORD` | - | 访问密码 |
| `SQLITE_CONSOLE_READ_ONLY` | false | 只读模式 |
| `SQLITE_CONSOLE_PAGE_SIZE` | 25 | 默认每页行数 |
| `SQLITE_CONSOLE_BASE_PATH` | / | URL 路径前缀 |
| `SQLITE_CONSOLE_LOG_FILE` | - | 日志文件路径 |

## 项目结构

```
src/
├── core/           # 核心层 - 数据库操作
│   ├── db_manager.py         # SQLite 连接管理
│   ├── schema_inspector.py   # Schema 检查工具
│   └── query_engine.py       # 查询执行引擎
├── service/        # 服务层 - 业务逻辑
│   ├── table_service.py      # 表管理
│   ├── row_service.py        # 行 CRUD
│   ├── query_service.py      # SQL 查询
│   └── export_service.py     # 数据导出
├── api/            # API 层 - HTTP 接口
│   ├── routes.py             # FastAPI 路由
│   ├── models.py             # Pydantic 模型
│   └── middleware.py         # 认证/日志/只读中间件
└── config/
    └── settings.py           # 应用配置
ui/                       # 前端静态文件
├── index.html
├── css/style.css
└── js/
    ├── app.js                # 应用主逻辑
    ├── api_client.js         # API 调用封装
    ├── sidebar.js            # 侧边栏
    ├── grid.js               # 数据网格（含删除功能）
    ├── schema_viewer.js      # 表结构查看器
    └── query_editor.js       # SQL 查询编辑器
tests/                    # 测试套件
```

## API 端点

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/info` | 数据库概览 |
| GET | `/api/tables` | 表列表 |
| GET | `/api/tables/{table}/schema` | 表结构 |
| GET | `/api/tables/{table}/rows` | 分页数据 |
| POST | `/api/tables/{table}/rows` | 插入行 |
| PATCH | `/api/tables/{table}/rows/{id}` | 更新行 |
| DELETE | `/api/tables/{table}/rows/{id}` | 删除行 |
| POST | `/api/query` | 执行 SQL |
| GET | `/api/tables/{table}/export` | 导出数据 |

## 运行测试

```bash
python -m pytest tests/ -v
```

## 🔍 SEO 关键词

**主关键词**：SQLite Web Console / SQLite 在线管理工具 / SQLite 可视化工具 / Web SQLite 浏览器

**长尾关键词**：免费 SQLite 数据库管理工具 / 浏览器端 SQLite 编辑器 / SQLite 网页版客户端 / 在线 SQL 查询工具

**技术关键词**：FastAPI SQLite 项目 / Python SQLite Web 应用 / SQLite 数据导出 CSV

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 开源协议

MIT License