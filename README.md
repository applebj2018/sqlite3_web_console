# SQLite Web Console

一个专业、轻量、可嵌入的 SQLite 数据库 Web 管理界面。

## 特性

- **完整的数据库管理**：浏览表、查看/编辑数据、CRUD 操作
- **SQL 查询编辑器**：执行任意 SQL 查询，支持分页
- **数据导出**：CSV / JSON / SQL 格式
- **安全机制**：密码保护、只读模式、SQL 注入防护、危险操作拦截
- **主题切换**：亮色 / 暗色主题
- **响应式设计**：适配桌面和移动端
- **多数据库支持**：同时管理多个 SQLite 数据库
- **可嵌入**：支持 CLI 模式、库模式、中间件模式

## 快速开始

```bash
# 安装依赖
pip install -e ".[dev]"

# 启动（指定数据库文件）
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
    ├── grid.js               # 数据网格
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

## 技术栈

- **后端**: Python 3.11 + FastAPI + uvicorn
- **数据库**: SQLite3 (Python 内置)
- **前端**: Vanilla JS + HTML5 + CSS3
- **测试**: pytest + httpx
- **类型检查**: pyright
- **代码格式化**: ruff
