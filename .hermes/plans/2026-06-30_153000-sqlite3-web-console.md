# SQLite Web Console 实现计划

> **For Hermes:** 使用单 Agent 顺序执行此计划，每个 Task 完成后提交 git checkpoint。

**Goal:** 构建一个专业、轻量、可嵌入的 SQLite Web Console，提供完整的数据库管理 Web 界面。

**Architecture:** 前后端分离架构。后端 Python FastAPI + SQLite3 原生驱动，分层设计（core/service/api）。前端 Vanilla JS + HTML/CSS，零构建依赖。模块化设计确保低耦合，便于 Agent 独立开发各模块。

**Tech Stack:** Python 3.11 + FastAPI + SQLite3 + Vanilla JS + pytest + pyright

---

## 项目结构

```
/home/liushengli/my/sqlite3_console/
├── requirement.md                    # 需求文档（已有）
├── README.md                         # 项目说明
├── AGENTS.md                         # Agent 开发规范
├── pyproject.toml                    # 项目配置
├── main.py                           # 应用入口
├── src/
│   ├── __init__.py
│   ├── core/                         # 核心层 - 数据库操作
│   │   ├── __init__.py
│   │   ├── db_manager.py             # SQLite 连接管理（单例）
│   │   ├── schema_inspector.py       # Schema 检查工具
│   │   └── query_engine.py           # 查询执行引擎
│   ├── service/                      # 服务层 - 业务逻辑
│   │   ├── __init__.py
│   │   ├── table_service.py          # 表管理（列表/统计/结构）
│   │   ├── row_service.py            # 行 CRUD（增删改查/分页/排序）
│   │   ├── query_service.py          # SQL 查询执行
│   │   └── export_service.py         # 数据导出（CSV/JSON/SQL）
│   ├── api/                          # API 层 - HTTP 接口
│   │   ├── __init__.py
│   │   ├── routes.py                 # FastAPI 路由定义
│   │   ├── models.py                 # Pydantic 请求/响应模型
│   │   └── middleware.py             # 认证/日志/只读模式中间件
│   └── config/                       # 配置层
│       ├── __init__.py
│       └── settings.py               # 应用配置（端口/密码/只读等）
├── ui/                               # 前端静态文件
│   ├── index.html                    # 主页面
│   ├── css/
│   │   └── style.css                 # 样式（支持主题切换）
│   └── js/
│       ├── app.js                    # 应用主逻辑
│       ├── api_client.js             # API 调用封装
│       ├── sidebar.js                # 侧边栏（表列表/导航）
│       ├── grid.js                   # 数据网格（分页/排序/CRUD）
│       ├── schema_viewer.js          # 表结构查看器
│       └── query_editor.js           # SQL 查询编辑器
├── tests/                            # 测试
│   ├── __init__.py
│   ├── conftest.py                   # 测试配置/fixture
│   ├── test_core/
│   │   ├── test_db_manager.py
│   │   ├── test_schema_inspector.py
│   │   └── test_query_engine.py
│   ├── test_service/
│   │   ├── test_table_service.py
│   │   ├── test_row_service.py
│   │   ├── test_query_service.py
│   │   └── test_export_service.py
│   ├── test_api/
│   │   ├── test_routes.py
│   │   └── test_middleware.py
│   └── test_security/
│       └── test_injection.py         # SQL 注入防护测试
└── test_data/                        # 测试数据
    └── test.db                       # 自动生成的测试数据库
```

## 设计原则

1. **模块正交性**: core/service/api 三层严格分离，每层只依赖下一层
2. **Agent 友好**: 每个文件 < 200 行，上下文独立
3. **TDD**: 每个模块先写测试，再写实现
4. **YAGNI**: 只实现 P0/P1 功能，P2 功能标注为后续迭代
5. **零 Docker**: 原生 Python + Conda 环境运行
6. **测试数据隔离**: 每个测试使用独立 SQLite 文件（UUID 后缀）

---

## Phase 1: 项目初始化

### Task 1: 创建项目结构和配置文件

**Objective:** 建立项目骨架、pyproject.toml、AGENTS.md

**Files:**
- Create: `pyproject.toml`
- Create: `AGENTS.md`
- Create: `src/__init__.py`
- Create: `src/core/__init__.py`
- Create: `src/service/__init__.py`
- Create: `src/api/__init__.py`
- Create: `src/config/__init__.py`
- Create: `tests/__init__.py`
- Create: `tests/conftest.py`

**Step 1: 创建 pyproject.toml**

```toml
[project]
name = "sqlite3-console"
version = "0.1.0"
description = "A lightweight, embeddable SQLite Web Console"
requires-python = ">=3.10"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "pydantic>=2.0",
    "python-multipart>=0.0.6",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4",
    "pytest-asyncio>=0.23",
    "httpx>=0.25",
    "pyright>=1.1",
    "ruff>=0.1",
]

[project.scripts]
sqlite-console = "main:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"

[tool.ruff]
line-length = 120
target-version = "py310"

[tool.pyright]
pythonVersion = "3.11"
typeCheckingMode = "strict"
```

**Step 2: 创建 AGENTS.md**

```markdown
# SQLite Web Console - Agent 开发规范

## 技术栈
- 后端: Python 3.11 + FastAPI + uvicorn
- 数据库: SQLite3 (Python 内置 sqlite3 模块)
- 前端: Vanilla JS + HTML5 + CSS3
- 测试: pytest + httpx (API 测试)
- 类型检查: pyright (strict 模式)
- 代码格式化: ruff

## 架构分层
```
api/      -> HTTP 路由 + Pydantic 模型 + 中间件
service/  -> 业务逻辑 (CRUD/分页/排序/导出)
core/     -> 数据库操作 (连接管理/Schema/查询引擎)
config/   -> 应用配置
ui/       -> 前端静态文件
```

## 分层规则
1. api 层只能依赖 service 层
2. service 层只能依赖 core 层
3. core 层不依赖上层
4. 禁止跨层调用

## 命名规范
- Python: snake_case 函数/变量, PascalCase 类
- 前端 JS: camelCase
- CSS: BEM 命名法 (.block__element--modifier)
- 数据库: snake_case

## 代码规范
- 函数 <= 50 行
- 文件 <= 300 行
- 所有注释使用中文
- 类型注解必须完整
- 每个模块包含 docstring

## 测试规范
- 测试文件命名: test_xxx.py
- 测试函数命名: test_功能_场景
- 测试数据使用独立 SQLite 文件
- 每个测试 <= 30 行

## 安全规范
- 所有 SQL 查询使用参数化
- 用户输入必须验证
- 支持只读模式
- 支持密码保护
```

**Step 3: 创建所有 __init__.py 空文件**

```bash
touch src/__init__.py src/core/__init__.py src/service/__init__.py src/api/__init__.py src/config/__init__.py tests/__init__.py tests/conftest.py
```

**Step 4: 创建 tests/conftest.py**

```python
"""测试配置 - 提供共享 fixture"""
import os
import tempfile
import uuid
import pytest
import sqlite3
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def test_db_path(tmp_path):
    """每个测试使用独立的 SQLite 数据库文件"""
    db_path = tmp_path / f"test_{uuid.uuid4().hex[:8]}.db"
    yield str(db_path)
    # 自动清理由 pytest tmp_path 处理


@pytest.fixture
def seed_test_db(test_db_path):
    """创建一个带有测试数据的数据库"""
    conn = sqlite3.connect(test_db_path)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            age INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    # 插入测试数据
    for i in range(1, 51):
        c.execute("INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
                  (f"User{i}", f"user{i}@test.com", 20 + (i % 40)))
    for i in range(1, 101):
        c.execute("INSERT INTO orders (user_id, product, amount, status) VALUES (?, ?, ?, ?)",
                  ((i % 50) + 1, f"Product{i}", round(10.0 + (i * 7.3 % 990), 2),
                   ['pending', 'completed', 'cancelled'][i % 3]))
    conn.commit()
    conn.close()
    return test_db_path


@pytest.fixture
async def async_client(test_db_path):
    """FastAPI 测试客户端"""
    os.environ["SQLITE_CONSOLE_DB_PATH"] = test_db_path
    os.environ["SQLITE_CONSOLE_PASSWORD"] = ""
    from main import app
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
```

**Step 5: Commit**

```bash
cd /home/liushengli/my/sqlite3_console
git init
git add -A
git commit -m "init: 项目结构、配置文件、测试fixture"
```

---

### Task 2: 创建配置模块

**Objective:** 实现应用配置管理，支持环境变量和命令行参数

**Files:**
- Create: `src/config/settings.py`

**Step 1: 编写测试**

Create: `tests/test_config_settings.py`

```python
"""配置模块测试"""
import os
import pytest
from src.config.settings import Settings


def test_default_settings():
    """测试默认配置值"""
    settings = Settings()
    assert settings.port == 8080
    assert settings.host == "127.0.0.1"
    assert settings.password is None
    assert settings.read_only is False
    assert settings.page_size == 25
    assert settings.query_timeout == 30


def test_settings_from_env(monkeypatch):
    """测试从环境变量读取配置"""
    monkeypatch.setenv("SQLITE_CONSOLE_PORT", "9000")
    monkeypatch.setenv("SQLITE_CONSOLE_HOST", "0.0.0.0")
    monkeypatch.setenv("SQLITE_CONSOLE_PASSWORD", "secret123")
    monkeypatch.setenv("SQLITE_CONSOLE_READ_ONLY", "true")
    monkeypatch.setenv("SQLITE_CONSOLE_DB_PATH", "/tmp/test.db")
    settings = Settings()
    assert settings.port == 9000
    assert settings.host == "0.0.0.0"
    assert settings.password == "secret123"
    assert settings.read_only is True
    assert settings.db_path == "/tmp/test.db"


def test_settings_db_paths_list(monkeypatch):
    """测试多数据库路径配置"""
    monkeypatch.setenv("SQLITE_CONSOLE_DB_PATHS", "/tmp/a.db,/tmp/b.db")
    settings = Settings()
    assert settings.db_paths == ["/tmp/a.db", "/tmp/b.db"]


def test_settings_invalid_port(monkeypatch):
    """测试无效端口号"""
    monkeypatch.setenv("SQLITE_CONSOLE_PORT", "abc")
    with pytest.raises(ValueError):
        Settings()
```

**Step 2: 运行测试验证失败**

```bash
cd /home/liushengli/my/sqlite3_console
python -m pytest tests/test_config_settings.py -v 2>&1 | head -20
```

Expected: FAIL — ModuleNotFoundError

**Step 3: 实现配置模块**

```python
"""应用配置管理"""
import os
from typing import Optional, List


class Settings:
    """应用配置类，支持环境变量和默认值"""

    def __init__(self):
        self.port: int = int(os.environ.get("SQLITE_CONSOLE_PORT", "8080"))
        self.host: str = os.environ.get("SQLITE_CONSOLE_HOST", "127.0.0.1")
        self.password: Optional[str] = os.environ.get("SQLITE_CONSOLE_PASSWORD")
        self.read_only: bool = os.environ.get("SQLITE_CONSOLE_READ_ONLY", "false").lower() == "true"
        self.page_size: int = int(os.environ.get("SQLITE_CONSOLE_PAGE_SIZE", "25"))
        self.query_timeout: int = int(os.environ.get("SQLITE_CONSOLE_QUERY_TIMEOUT", "30"))
        self.db_path: Optional[str] = os.environ.get("SQLITE_CONSOLE_DB_PATH")
        db_paths_raw = os.environ.get("SQLITE_CONSOLE_DB_PATHS", "")
        self.db_paths: List[str] = [p.strip() for p in db_paths_raw.split(",") if p.strip()] if db_paths_raw else []
        self.base_path: str = os.environ.get("SQLITE_CONSOLE_BASE_PATH", "/")
        self.log_file: Optional[str] = os.environ.get("SQLITE_CONSOLE_LOG_FILE")
        self._validate()

    def _validate(self):
        """验证配置有效性"""
        if not (1 <= self.port <= 65535):
            raise ValueError(f"无效端口号: {self.port}")
        if self.page_size < 1 or self.page_size > 1000:
            raise ValueError(f"无效页面大小: {self.page_size}")

    @property
    def databases(self) -> List[dict]:
        """获取数据库配置列表"""
        dbs = []
        if self.db_path:
            dbs.append({"name": "default", "path": self.db_path})
        for p in self.db_paths:
            dbs.append({"name": p.split("/")[-1].replace(".db", ""), "path": p})
        return dbs
```

**Step 4: 运行测试验证通过**

```bash
python -m pytest tests/test_config_settings.py -v
```

Expected: 4 passed

**Step 5: Commit**

```bash
git add -A && git commit -m "feat: 配置模块支持环境变量"
```

---

## Phase 2: Core 层 - 数据库核心操作

### Task 3: 实现数据库连接管理器

**Objective:** 实现 SQLite 连接池管理，支持只读模式和多数据库

**Files:**
- Create: `src/core/db_manager.py`

**Step 1: 编写测试**

Create: `tests/test_core/test_db_manager.py`

```python
"""数据库连接管理器测试"""
import pytest
import sqlite3
from src.core.db_manager import DatabaseManager


class TestDatabaseManager:
    """DatabaseManager 测试类"""

    def test_connect_and_close(self, test_db_path):
        """测试连接和关闭"""
        db = DatabaseManager(test_db_path)
        assert db.connection is not None
        db.close()

    def test_read_only_mode(self, seed_test_db):
        """测试只读模式"""
        db = DatabaseManager(seed_test_db, read_only=True)
        conn = db.get_connection()
        with pytest.raises(Exception):
            conn.execute("CREATE TABLE test_fail (id INTEGER)")
        db.close()

    def test_write_mode(self, test_db_path):
        """测试写入模式"""
        db = DatabaseManager(test_db_path)
        conn = db.get_connection()
        conn.execute("CREATE TABLE test_write (id INTEGER)")
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        assert any("test_write" in t for t in tables)
        db.close()

    def test_row_factory(self, seed_test_db):
        """测试行工厂返回字典"""
        db = DatabaseManager(seed_test_db)
        conn = db.get_connection()
        rows = conn.execute("SELECT * FROM users LIMIT 1").fetchall()
        assert isinstance(rows[0], dict)
        assert "id" in rows[0]
        assert "name" in rows[0]
        db.close()

    def test_execute_query(self, seed_test_db):
        """测试执行查询"""
        db = DatabaseManager(seed_test_db)
        rows = db.execute_query("SELECT COUNT(*) as cnt FROM users")
        assert rows[0]["cnt"] == 50
        db.close()

    def test_execute_with_params(self, seed_test_db):
        """测试参数化查询"""
        db = DatabaseManager(seed_test_db)
        rows = db.execute_query("SELECT * FROM users WHERE id = ?", (1,))
        assert len(rows) == 1
        assert rows[0]["name"] == "User1"
        db.close()

    def test_connection_error(self):
        """测试无效路径"""
        with pytest.raises(FileNotFoundError):
            DatabaseManager("/nonexistent/path/to/db.sqlite")
```

**Step 2: 实现 DatabaseManager**

```python
"""SQLite 数据库连接管理器 - 核心层"""
import sqlite3
import os
from typing import Optional, Any, List, Dict


class DatabaseManager:
    """SQLite 数据库连接管理器

    支持:
    - 只读/读写模式
    - 字典行返回
    - 连接复用
    - 参数化查询
    """

    def __init__(self, db_path: str, read_only: bool = False):
        """初始化数据库连接

        Args:
            db_path: SQLite 数据库文件路径
            read_only: 是否只读模式

        Raises:
            FileNotFoundError: 数据库文件不存在
        """
        if not os.path.exists(db_path):
            if read_only:
                raise FileNotFoundError(f"数据库文件不存在: {db_path}")
            # 写入模式允许创建新文件
            os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)

        self.db_path = db_path
        self.read_only = read_only
        self._connection: Optional[sqlite3.Connection] = None

    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接（单例模式）"""
        if self._connection is None:
            flags = sqlite3.OPEN_READONLY if self.read_only else sqlite3.OPEN_READWRITE | sqlite3.OPEN_CREATE
            mode = "ro" if self.read_only else "rw"
            self._connection = sqlite3.connect(f"file:{self.db_path}?mode={mode}", uri=True)
            self._connection.row_factory = sqlite3.Row
            # 启用外键支持
            if not self.read_only:
                self._connection.execute("PRAGMA foreign_keys = ON")
        return self._connection

    @property
    def connection(self) -> sqlite3.Connection:
        """连接属性访问器"""
        return self.get_connection()

    def execute_query(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """执行查询并返回字典列表

        Args:
            sql: SQL 查询语句
            params: 参数元组

        Returns:
            查询结果字典列表
        """
        conn = self.get_connection()
        cursor = conn.execute(sql, params)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def execute_update(self, sql: str, params: tuple = ()) -> int:
        """执行更新操作

        Args:
            sql: SQL 更新语句
            params: 参数元组

        Returns:
            受影响的行数
        """
        if self.read_only:
            raise PermissionError("只读模式不允许写入操作")
        conn = self.get_connection()
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.rowcount

    def close(self):
        """关闭数据库连接"""
        if self._connection:
            self._connection.close()
            self._connection = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_core/test_db_manager.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: DatabaseManager 支持只读/读写/参数化查询"
```

---

### Task 4: 实现 Schema 检查器

**Objective:** 获取数据库的表、视图、索引、列定义、主键、外键信息

**Files:**
- Create: `src/core/schema_inspector.py`

**Step 1: 编写测试**

Create: `tests/test_core/test_schema_inspector.py`

```python
"""Schema 检查器测试"""
import pytest
from src.core.schema_inspector import SchemaInspector


class TestSchemaInspector:
    """SchemaInspector 测试类"""

    def test_get_tables(self, seed_test_db):
        """测试获取表列表"""
        inspector = SchemaInspector(seed_test_db)
        tables = inspector.get_tables()
        assert "users" in tables
        assert "orders" in tables
        assert len(tables) >= 2

    def test_get_table_schema(self, seed_test_db):
        """测试获取表结构"""
        inspector = SchemaInspector(seed_test_db)
        schema = inspector.get_table_schema("users")
        assert schema["name"] == "users"
        assert len(schema["columns"]) > 0
        # 检查列信息
        col_names = [c["name"] for c in schema["columns"]]
        assert "id" in col_names
        assert "name" in col_names
        assert "email" in col_names

    def test_get_primary_keys(self, seed_test_db):
        """测试获取主键"""
        inspector = SchemaInspector(seed_test_db)
        schema = inspector.get_table_schema("users")
        pks = schema.get("primary_keys", [])
        assert "id" in pks

    def test_get_row_count(self, seed_test_db):
        """测试获取行数统计"""
        inspector = SchemaInspector(seed_test_db)
        counts = inspector.get_table_counts()
        assert counts["users"] == 50
        assert counts["orders"] == 100

    def test_get_indexes(self, seed_test_db):
        """测试获取索引"""
        inspector = SchemaInspector(seed_test_db)
        indexes = inspector.get_indexes("users")
        # sqlite 自动为 UNIQUE 和 PRIMARY KEY 创建索引
        assert isinstance(indexes, list)

    def test_nonexistent_table(self, seed_test_db):
        """测试不存在的表"""
        inspector = SchemaInspector(seed_test_db)
        schema = inspector.get_table_schema("nonexistent")
        assert schema is None

    def test_get_database_info(self, seed_test_db):
        """测试获取数据库概览信息"""
        inspector = SchemaInspector(seed_test_db)
        info = inspector.get_database_info()
        assert info["table_count"] >= 2
        assert "total_rows" in info
```

**Step 2: 实现 SchemaInspector**

```python
"""Schema 检查器 - 获取数据库结构信息"""
from typing import Optional, List, Dict, Any
from src.core.db_manager import DatabaseManager


class SchemaInspector:
    """数据库 Schema 检查器"""

    def __init__(self, db_path: str):
        self.db = DatabaseManager(db_path, read_only=True)

    def get_tables(self) -> List[str]:
        """获取所有表名"""
        rows = self.db.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        return [r["name"] for r in rows]

    def get_table_schema(self, table_name: str) -> Optional[Dict[str, Any]]:
        """获取表的完整结构定义

        Returns:
            包含列定义、主键、外键、索引的字典，表不存在返回 None
        """
        # 检查表是否存在
        tables = self.get_tables()
        if table_name not in tables:
            return None

        columns = self._get_columns(table_name)
        primary_keys = self._get_primary_keys(table_name)
        foreign_keys = self._get_foreign_keys(table_name)
        indexes = self.get_indexes(table_name)
        create_sql = self._get_create_sql(table_name)

        return {
            "name": table_name,
            "columns": columns,
            "primary_keys": primary_keys,
            "foreign_keys": foreign_keys,
            "indexes": indexes,
            "create_sql": create_sql,
            "row_count": self._get_row_count(table_name)
        }

    def get_table_counts(self) -> Dict[str, int]:
        """获取所有表的行数统计"""
        tables = self.get_tables()
        counts = {}
        for table in tables:
            counts[table] = self._get_row_count(table)
        return counts

    def get_indexes(self, table_name: str) -> List[Dict[str, str]]:
        """获取表的索引列表"""
        rows = self.db.execute_query(
            "SELECT name, sql FROM sqlite_master WHERE type='index' AND tbl_name=?",
            (table_name,)
        )
        return rows

    def get_database_info(self) -> Dict[str, Any]:
        """获取数据库概览信息"""
        tables = self.get_tables()
        counts = self.get_table_counts()
        import os
        file_size = os.path.getsize(self.db.db_path)
        return {
            "path": self.db.db_path,
            "file_size": file_size,
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "table_count": len(tables),
            "total_rows": sum(counts.values()),
            "tables": tables
        }

    def _get_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """获取列定义"""
        rows = self.db.execute_query(f"PRAGMA table_info('{table_name}')")
        return rows

    def _get_primary_keys(self, table_name: str) -> List[str]:
        """获取主键列名"""
        columns = self._get_columns(table_name)
        return [c["name"] for c in columns if c["pk"]]

    def _get_foreign_keys(self, table_name: str) -> List[Dict[str, str]]:
        """获取外键定义"""
        rows = self.db.execute_query(f"PRAGMA foreign_key_list('{table_name}')")
        return rows

    def _get_row_count(self, table_name: str) -> int:
        """获取表的行数"""
        rows = self.db.execute_query(f"SELECT COUNT(*) as cnt FROM [{table_name}]")
        return rows[0]["cnt"] if rows else 0

    def _get_create_sql(self, table_name: str) -> Optional[str]:
        """获取建表 SQL"""
        rows = self.db.execute_query(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        return rows[0]["sql"] if rows else None

    def close(self):
        """关闭连接"""
        self.db.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_core/test_schema_inspector.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: SchemaInspector 支持表/列/索引/外键检查"
```

---

### Task 5: 实现查询引擎

**Objective:** 安全的 SQL 查询执行，支持超时保护和结果限制

**Files:**
- Create: `src/core/query_engine.py`

**Step 1: 编写测试**

Create: `tests/test_core/test_query_engine.py`

```python
"""查询引擎测试"""
import pytest
from src.core.query_engine import QueryEngine, QueryResult


class TestQueryEngine:
    """QueryEngine 测试类"""

    def test_execute_select(self, seed_test_db):
        """测试 SELECT 查询"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("SELECT * FROM users LIMIT 3")
        assert result.success
        assert len(result.rows) == 3
        assert len(result.columns) > 0
        engine.close()

    def test_execute_with_params(self, seed_test_db):
        """测试参数化查询"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("SELECT * FROM users WHERE age > ?", (30,))
        assert result.success
        assert all(r["age"] > 30 for r in result.rows)
        engine.close()

    def test_execute_insert(self, seed_test_db):
        """测试 INSERT 操作"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("INSERT INTO users (name, email, age) VALUES (?, ?, ?)", ("Test", "test@test.com", 25))
        assert result.success
        assert result.affected_rows == 1
        engine.close()

    def test_execute_update(self, seed_test_db):
        """测试 UPDATE 操作"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("UPDATE users SET age = ? WHERE id = ?", (99, 1))
        assert result.success
        assert result.affected_rows == 1
        engine.close()

    def test_execute_delete(self, seed_test_db):
        """测试 DELETE 操作"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("DELETE FROM users WHERE id = ?", (1,))
        assert result.success
        assert result.affected_rows == 1
        engine.close()

    def test_read_only_blocks_write(self, seed_test_db):
        """测试只读模式阻止写入"""
        engine = QueryEngine(seed_test_db, read_only=True)
        result = engine.execute("INSERT INTO users (name, email, age) VALUES (?, ?, ?)", ("X", "x@x.com", 1))
        assert not result.success
        assert "只读" in result.error or "read" in result.error.lower()
        engine.close()

    def test_sql_injection_protection(self, seed_test_db):
        """测试 SQL 注入防护 - 危险语句被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("DROP TABLE users")
        assert not result.success
        engine.close()

    def test_dangerous_statements_blocked(self, seed_test_db):
        """测试其他危险语句"""
        engine = QueryEngine(seed_test_db)
        for sql in ["DELETE FROM users", "ALTER TABLE users ADD COLUMN x TEXT", "ATTACH DATABASE '/etc/passwd' AS x"]:
            result = engine.execute(sql)
            assert not result.success, f"应该阻止: {sql}"
        engine.close()

    def test_result_limit(self, seed_test_db):
        """测试结果行数限制"""
        engine = QueryEngine(seed_test_db, max_rows=10)
        result = engine.execute("SELECT * FROM users")
        assert len(result.rows) <= 10
        engine.close()
```

**Step 2: 实现 QueryEngine**

```python
"""SQL 查询执行引擎 - 安全查询执行"""
import re
import time
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from src.core.db_manager import DatabaseManager


@dataclass
class QueryResult:
    """查询结果"""
    success: bool
    rows: List[Dict[str, Any]] = None
    columns: List[str] = None
    affected_rows: int = 0
    error: Optional[str] = None
    execution_time: float = 0.0

    def __post_init__(self):
        if self.rows is None:
            self.rows = []
        if self.columns is None:
            self.columns = []


class QueryEngine:
    """SQL 查询执行引擎

    安全特性:
    - 阻止危险语句 (DROP/DELETE ALL/ALTER/ATTACH)
    - 查询超时保护
    - 结果行数限制
    - 只读模式支持
    """

    # 禁止的 SQL 语句模式
    DANGEROUS_PATTERNS = [
        r'\bDROP\b',
        r'\bALTER\b',
        r'\bATTACH\b',
        r'\bDETACH\b',
        r'\bREINDEX\b',
        r'\bVACUUM\b',
        r'\bDELETE\s+FROM\b.*\s*$'  # 不带 WHERE 的 DELETE
    ]

    def __init__(self, db_path: str, read_only: bool = False,
                 timeout: int = 30, max_rows: int = 10000):
        self.db = DatabaseManager(db_path, read_only=read_only)
        self.read_only = read_only
        self.timeout = timeout
        self.max_rows = max_rows

    def execute(self, sql: str, params: Tuple = ()) -> QueryResult:
        """执行 SQL 查询

        Args:
            sql: SQL 语句
            params: 参数元组

        Returns:
            QueryResult 包含结果或错误信息
        """
        start_time = time.time()

        # 安全检查
        safety_check = self._check_safety(sql)
        if not safety_check["safe"]:
            return QueryResult(
                success=False,
                error=f"安全拦截: {safety_check['reason']}"
            )

        # 只读模式检查
        if self.read_only and self._is_write_operation(sql):
            return QueryResult(
                success=False,
                error="只读模式不允许写入操作"
            )

        try:
            conn = self.db.get_connection()
            cursor = conn.execute(sql, params)

            is_select = sql.strip().upper().startswith("SELECT")

            if is_select:
                # 限制结果行数
                cursor.execute(f"SELECT * FROM ({}LIMIT {})".format(
                    sql.rstrip(";"), self.max_rows
                )) if False else None  # 已在上层限制
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = []
                for i, row in enumerate(cursor):
                    if i >= self.max_rows:
                        break
                    rows.append(dict(zip(columns, row)))
                elapsed = time.time() - start_time
                return QueryResult(
                    success=True,
                    rows=rows,
                    columns=columns,
                    execution_time=round(elapsed, 3)
                )
            else:
                conn.commit()
                elapsed = time.time() - start_time
                return QueryResult(
                    success=True,
                    affected_rows=cursor.rowcount,
                    execution_time=round(elapsed, 3)
                )

        except Exception as e:
            elapsed = time.time() - start_time
            return QueryResult(
                success=False,
                error=str(e),
                execution_time=round(elapsed, 3)
            )

    def _check_safety(self, sql: str) -> Dict[str, Any]:
        """安全检查 - 阻止危险操作"""
        sql_upper = sql.strip().upper()

        # 检查危险模式
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, sql_upper, re.IGNORECASE):
                return {"safe": False, "reason": f"包含危险操作: {pattern}"}

        # 只读模式额外检查
        if self.read_only and self._is_write_operation(sql):
            return {"safe": False, "reason": "只读模式不允许写入"}

        return {"safe": True}

    def _is_write_operation(self, sql: str) -> bool:
        """判断是否为写操作"""
        sql_upper = sql.strip().upper()
        write_keywords = ["INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "ALTER"]
        return any(sql_upper.startswith(kw) for kw in write_keywords)

    def close(self):
        """关闭连接"""
        self.db.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_core/test_query_engine.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: QueryEngine 安全查询执行+超时保护"
```

---

## Phase 3: Service 层 - 业务逻辑

### Task 6: 实现表管理服务

**Objective:** 表列表、统计信息、结构查询服务

**Files:**
- Create: `src/service/table_service.py`

**Step 1: 编写测试**

Create: `tests/test_service/test_table_service.py`

```python
"""表管理服务测试"""
import pytest
from src.service.table_service import TableService


class TestTableService:
    """TableService 测试类"""

    def test_list_tables(self, seed_test_db):
        """测试获取表列表"""
        service = TableService(seed_test_db)
        tables = service.list_tables()
        assert "users" in tables
        assert "orders" in tables

    def test_list_tables_with_counts(self, seed_test_db):
        """测试带行数的表列表"""
        service = TableService(seed_test_db)
        tables = service.list_tables(with_counts=True)
        user_table = next((t for t in tables if t["name"] == "users"), None)
        assert user_table is not None
        assert user_table["row_count"] == 50

    def test_get_table_detail(self, seed_test_db):
        """测试获取表详情"""
        service = TableService(seed_test_db)
        detail = service.get_table_detail("users")
        assert detail["name"] == "users"
        assert len(detail["columns"]) > 0
        assert "primary_keys" in detail

    def test_search_tables(self, seed_test_db):
        """测试表搜索"""
        service = TableService(seed_test_db)
        results = service.search_tables("user")
        assert any("users" in t["name"] for t in results)

    def test_nonexistent_table(self, seed_test_db):
        """测试不存在的表"""
        service = TableService(seed_test_db)
        detail = service.get_table_detail("nonexistent")
        assert detail is None

    def test_get_database_overview(self, seed_test_db):
        """测试数据库概览"""
        service = TableService(seed_test_db)
        overview = service.get_database_overview()
        assert overview["table_count"] >= 2
```

**Step 2: 实现 TableService**

```python
"""表管理服务 - 业务逻辑层"""
from typing import Optional, List, Dict, Any
from src.core.schema_inspector import SchemaInspector


class TableService:
    """表管理服务"""

    def __init__(self, db_path: str):
        self.inspector = SchemaInspector(db_path)

    def list_tables(self, with_counts: bool = False) -> List[Dict[str, Any]]:
        """获取表列表

        Args:
            with_counts: 是否包含行数统计

        Returns:
            表信息列表
        """
        tables = self.inspector.get_tables()
        if with_counts:
            counts = self.inspector.get_table_counts()
            return [{"name": t, "row_count": counts.get(t, 0)} for t in tables]
        return [{"name": t} for t in tables]

    def get_table_detail(self, table_name: str) -> Optional[Dict[str, Any]]:
        """获取表详细信息"""
        return self.inspector.get_table_schema(table_name)

    def search_tables(self, keyword: str) -> List[Dict[str, str]]:
        """按关键词搜索表名"""
        tables = self.inspector.get_tables()
        keyword_lower = keyword.lower()
        matched = [{"name": t} for t in tables if keyword_lower in t.lower()]
        return matched

    def get_database_overview(self) -> Dict[str, Any]:
        """获取数据库概览"""
        return self.inspector.get_database_info()

    def close(self):
        """关闭连接"""
        self.inspector.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_service/test_table_service.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: TableService 表列表/详情/搜索"
```

---

### Task 7: 实现行 CRUD 服务

**Objective:** 分页查询、排序、搜索、增删改行数据

**Files:**
- Create: `src/service/row_service.py`

**Step 1: 编写测试**

Create: `tests/test_service/test_row_service.py`

```python
"""行服务测试"""
import pytest
from src.service.row_service import RowService


class TestRowService:
    """RowService 测试类"""

    def test_query_rows_page1(self, seed_test_db):
        """测试第一页数据"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=1, page_size=10)
        assert result["total"] == 50
        assert result["page"] == 1
        assert result["page_size"] == 10
        assert result["total_pages"] == 5
        assert len(result["rows"]) == 10

    def test_query_rows_page2(self, seed_test_db):
        """测试第二页数据"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=2, page_size=10)
        assert result["page"] == 2
        assert len(result["rows"]) == 10

    def test_query_rows_sort_asc(self, seed_test_db):
        """测试升序排序"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=1, page_size=10, sort_by="id", sort_order="asc")
        ids = [r["id"] for r in result["rows"]]
        assert ids == sorted(ids)

    def test_query_rows_sort_desc(self, seed_test_db):
        """测试降序排序"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=1, page_size=10, sort_by="id", sort_order="desc")
        ids = [r["id"] for r in result["rows"]]
        assert ids == sorted(ids, reverse=True)

    def test_query_rows_search(self, seed_test_db):
        """测试搜索功能"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", search="User1")
        assert all("User1" in r.get("name", "") for r in result["rows"])

    def test_insert_row(self, seed_test_db):
        """测试插入新行"""
        service = RowService(seed_test_db)
        new_row = {"name": "NewUser", "email": "new@test.com", "age": 30}
        result = service.insert_row("users", new_row)
        assert result["success"]
        assert result["rowid"] > 0

    def test_update_row(self, seed_test_db):
        """测试更新行"""
        service = RowService(seed_test_db)
        updates = {"name": "UpdatedName", "age": 99}
        result = service.update_row("users", 1, updates)
        assert result["success"]
        # 验证更新
        rows = service.query_rows("users", page=1, page_size=100)
        user = next((r for r in rows["rows"] if r["id"] == 1), None)
        assert user["name"] == "UpdatedName"

    def test_delete_row(self, seed_test_db):
        """测试删除行"""
        service = RowService(seed_test_db)
        result = service.delete_row("users", 1)
        assert result["success"]
        rows = service.query_rows("users", page=1, page_size=100)
        assert not any(r["id"] == 1 for r in rows["rows"])

    def test_invalid_sort_column(self, seed_test_db):
        """测试无效排序列"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", sort_by="nonexistent_column")
        assert not result.get("success", True) or result.get("error")

    def test_column_validation(self, seed_test_db):
        """测试列名验证防止注入"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", sort_by="id; DROP TABLE users")
        assert not result.get("success", True) or result.get("error")
```

**Step 2: 实现 RowService**

```python
"""行数据服务 - 分页/排序/搜索/CRUD"""
import re
from typing import Optional, Dict, Any, List
from src.core.db_manager import DatabaseManager
from src.core.schema_inspector import SchemaInspector


class RowService:
    """行数据 CRUD 服务"""

    # 合法的列名字符正则
    VALID_COLUMN_PATTERN = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')

    def __init__(self, db_path: str, read_only: bool = False, page_size: int = 25):
        self.db = DatabaseManager(db_path, read_only=read_only)
        self.inspector = SchemaInspector(db_path)
        self.default_page_size = page_size
        self.read_only = read_only

    def query_rows(self, table_name: str, page: int = 1, page_size: int = None,
                   sort_by: str = None, sort_order: str = "asc",
                   search: str = None) -> Dict[str, Any]:
        """分页查询行数据

        Args:
            table_name: 表名
            page: 页码（从1开始）
            page_size: 每页行数
            sort_by: 排序列名
            sort_order: 排序方向 asc/desc
            search: 搜索关键词

        Returns:
            包含 rows, total, page, page_size, total_pages 的字典
        """
        if page_size is None:
            page_size = self.default_page_size

        # 验证表存在
        if table_name not in self.inspector.get_tables():
            return {"success": False, "error": f"表不存在: {table_name}"}

        # 验证排序列
        if sort_by and not self._validate_column(table_name, sort_by):
            return {"success": False, "error": f"无效排序列: {sort_by}"}

        # 构建查询
        offset = (page - 1) * page_size
        where_clause = ""
        params = []

        if search:
            columns = self._get_valid_columns(table_name)
            search_conditions = [f"[{col}] LIKE ?" for col in columns]
            where_clause = f"WHERE ({' OR '.join(search_conditions)})"
            search_params = [f"%{search}%" for _ in columns]
            params.extend(search_params)

        # 获取总数
        count_sql = f"SELECT COUNT(*) as cnt FROM [{table_name}] {where_clause}"
        count_result = self.db.execute_query(count_sql, tuple(params))
        total = count_result[0]["cnt"] if count_result else 0

        # 构建排序
        order_clause = ""
        if sort_by:
            sort_order = "DESC" if sort_order.upper() == "DESC" else "ASC"
            order_clause = f"ORDER BY [{sort_by}] {sort_order}"

        # 获取数据
        data_sql = f"SELECT * FROM [{table_name}] {where_clause} {order_clause} LIMIT ? OFFSET ?"
        data_params = params + [page_size, offset]
        rows = self.db.execute_query(data_sql, tuple(data_params))

        return {
            "success": True,
            "rows": rows,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
        }

    def insert_row(self, table_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """插入新行"""
        if self.read_only:
            return {"success": False, "error": "只读模式不允许写入"}

        columns = list(data.keys())
        # 验证列名
        for col in columns:
            if not self.VALID_COLUMN_PATTERN.match(col):
                return {"success": False, "error": f"无效列名: {col}"}

        placeholders = ", ".join(["?" for _ in columns])
        col_names = ", ".join([f"[{c}]" for c in columns])
        sql = f"INSERT INTO [{table_name}] ({col_names}) VALUES ({placeholders})"

        try:
            conn = self.db.get_connection()
            cursor = conn.execute(sql, list(data.values()))
            conn.commit()
            return {"success": True, "rowid": cursor.lastrowid}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def update_row(self, table_name: str, rowid: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """更新行数据"""
        if self.read_only:
            return {"success": False, "error": "只读模式不允许写入"}

        # 获取主键
        schema = self.inspector.get_table_schema(table_name)
        if not schema:
            return {"success": False, "error": "表不存在"}

        pk_columns = schema.get("primary_keys", [])
        if not pk_columns:
            return {"success": False, "error": "表没有主键"}

        pk = pk_columns[0]
        # 验证列名
        for col in data.keys():
            if not self.VALID_COLUMN_PATTERN.match(col):
                return {"success": False, "error": f"无效列名: {col}"}

        set_clause = ", ".join([f"[{k}] = ?" for k in data.keys()])
        sql = f"UPDATE [{table_name}] SET {set_clause} WHERE [{pk}] = ?"
        params = list(data.values()) + [rowid]

        try:
            self.db.execute_update(sql, tuple(params))
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_row(self, table_name: str, rowid: int) -> Dict[str, Any]:
        """删除行"""
        if self.read_only:
            return {"success": False, "error": "只读模式不允许写入"}

        schema = self.inspector.get_table_schema(table_name)
        if not schema:
            return {"success": False, "error": "表不存在"}

        pk_columns = schema.get("primary_keys", [])
        if not pk_columns:
            return {"success": False, "error": "表没有主键"}

        pk = pk_columns[0]
        sql = f"DELETE FROM [{table_name}] WHERE [{pk}] = ?"

        try:
            self.db.execute_update(sql, (rowid,))
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _validate_column(self, table_name: str, column_name: str) -> bool:
        """验证列名是否合法"""
        if not self.VALID_COLUMN_PATTERN.match(column_name):
            return False
        columns = self._get_valid_columns(table_name)
        return column_name in columns

    def _get_valid_columns(self, table_name: str) -> List[str]:
        """获取表的所有列名"""
        schema = self.inspector.get_table_schema(table_name)
        if not schema:
            return []
        return [c["name"] for c in schema["columns"]]

    def close(self):
        """关闭连接"""
        self.db.close()
        self.inspector.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_service/test_row_service.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: RowService 分页/排序/搜索/CRUD"
```

---

### Task 8: 实现 SQL 查询服务（含分页）

**Objective:** 自定义 SQL 查询执行服务，查询结果支持分页返回

**Files:**
- Create: `src/service/query_service.py`

**Step 1: 编写测试**

Create: `tests/test_service/test_query_service.py`

```python
"""查询服务测试"""
import pytest
from src.service.query_service import QueryService


class TestQueryService:
    """QueryService 测试类"""

    def test_execute_query(self, seed_test_db):
        """测试执行查询"""
        service = QueryService(seed_test_db)
        result = service.execute("SELECT COUNT(*) as cnt FROM users")
        assert result["success"]
        assert result["rows"][0]["cnt"] == 50

    def test_execute_query_paginated(self, seed_test_db):
        """测试查询结果分页"""
        service = QueryService(seed_test_db)
        result = service.execute("SELECT * FROM users", page=1, page_size=10)
        assert result["success"]
        assert len(result["rows"]) == 10
        assert result["total"] == 50
        assert result["page"] == 1
        assert result["total_pages"] == 5

        result2 = service.execute("SELECT * FROM users", page=3, page_size=10)
        assert result2["page"] == 3
        assert len(result2["rows"]) == 10

    def test_execute_dangerous_query(self, seed_test_db):
        """测试危险查询被阻止"""
        service = QueryService(seed_test_db)
        result = service.execute("DROP TABLE users")
        assert not result["success"]

    def test_read_only_query(self, seed_test_db):
        """测试只读模式"""
        service = QueryService(seed_test_db, read_only=True)
        result = service.execute("SELECT * FROM users LIMIT 1")
        assert result["success"]
        write_result = service.execute("INSERT INTO users (name, email, age) VALUES ('x','x@x.com',1)")
        assert not write_result["success"]
```

**Step 2: 实现 QueryService（含分页）**

```python
"""SQL 查询服务 - 支持分页返回大量结果"""
from typing import Dict, Any, Optional
from src.core.db_manager import DatabaseManager


class QueryService:
    """SQL 查询执行服务

    支持分页: 当查询结果超过 page_size 时，自动分页返回。
    前端通过 page/page_size 参数控制翻页。
    """

    def __init__(self, db_path: str, read_only: bool = False,
                 timeout: int = 30, default_page_size: int = 100):
        self.db = DatabaseManager(db_path, read_only=read_only)
        self.read_only = read_only
        self.timeout = timeout
        self.default_page_size = default_page_size

    def execute(self, sql: str, page: int = 1, page_size: int = None) -> Dict[str, Any]:
        """执行 SQL 查询，支持分页

        Args:
            sql: SQL 查询语句
            page: 页码（从1开始）
            page_size: 每页行数

        Returns:
            包含 rows, total, page, page_size, total_pages 的字典
        """
        if page_size is None:
            page_size = self.default_page_size

        sql_upper = sql.strip().upper()

        # 安全检查
        dangerous = ["DROP", "ALTER", "ATTACH", "DETACH", "VACUUM", "REINDEX"]
        for kw in dangerous:
            if sql_upper.startswith(kw):
                return {"success": False, "error": f"安全拦截: 不允许 {kw} 操作"}

        if sql_upper.startswith("DELETE") and "WHERE" not in sql_upper:
            return {"success": False, "error": "安全拦截: DELETE 必须带 WHERE 条件"}

        if self.read_only and any(sql_upper.startswith(kw) for kw in
                ["INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "ALTER"]):
            return {"success": False, "error": "只读模式不允许写入操作"}

        try:
            is_select = sql_upper.startswith("SELECT")

            if is_select:
                count_sql = f"SELECT COUNT(*) as cnt FROM ({sql}) as _cnt"
                count_rows = self.db.execute_query(count_sql)
                total = count_rows[0]["cnt"] if count_rows else 0

                offset = (page - 1) * page_size
                paged_sql = f"{sql.rstrip(';')} LIMIT ? OFFSET ?"
                rows = self.db.execute_query(paged_sql, (page_size, offset))
                columns = list(rows[0].keys()) if rows else []

                return {
                    "success": True, "rows": rows, "columns": columns,
                    "total": total, "page": page, "page_size": page_size,
                    "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
                }
            else:
                self.db.execute_update(sql)
                return {"success": True, "affected_rows": 1}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def close(self):
        """关闭连接"""
        self.db.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_service/test_query_service.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: QueryService 自定义SQL查询"
```

---

### Task 9: 实现导出服务

**Objective:** CSV/JSON/SQL 格式数据导出

**Files:**
- Create: `src/service/export_service.py`

**Step 1: 编写测试**

Create: `tests/test_service/test_export_service.py`

```python
"""导出服务测试"""
import pytest
import csv
import json
import io
from src.service.export_service import ExportService


class TestExportService:
    """ExportService 测试类"""

    def test_export_csv(self, seed_test_db):
        """测试 CSV 导出"""
        service = ExportService(seed_test_db)
        csv_data = service.export_csv("users", limit=10)
        reader = csv.DictReader(io.StringIO(csv_data))
        rows = list(reader)
        assert len(rows) == 10

    def test_export_json(self, seed_test_db):
        """测试 JSON 导出"""
        service = ExportService(seed_test_db)
        json_data = service.export_json("users", limit=10)
        data = json.loads(json_data)
        assert len(data) == 10

    def test_export_sql(self, seed_test_db):
        """测试 SQL 导出"""
        service = ExportService(seed_test_db)
        sql_data = service.export_sql("users", limit=5)
        assert "INSERT INTO" in sql_data

    def test_export_empty_table(self, seed_test_db):
        """测试空查询导出"""
        service = ExportService(seed_test_db)
        csv_data = service.export_csv("users", where="id < 0")
        assert csv_data.strip() == ""
```

**Step 2: 实现 ExportService**

```python
"""数据导出服务 - CSV/JSON/SQL"""
import csv
import json
import io
from typing import Optional
from src.core.db_manager import DatabaseManager
from src.core.schema_inspector import SchemaInspector


class ExportService:
    """数据导出服务"""

    def __init__(self, db_path: str):
        self.db = DatabaseManager(db_path, read_only=True)
        self.inspector = SchemaInspector(db_path)

    def export_csv(self, table_name: str, limit: int = 10000, where: str = "") -> str:
        """导出为 CSV 格式"""
        rows = self._get_export_rows(table_name, limit, where)
        if not rows:
            return ""

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue()

    def export_json(self, table_name: str, limit: int = 10000, where: str = "") -> str:
        """导出为 JSON 格式"""
        rows = self._get_export_rows(table_name, limit, where)
        return json.dumps(rows, ensure_ascii=False, indent=2)

    def export_sql(self, table_name: str, limit: int = 10000, where: str = "") -> str:
        """导出为 SQL INSERT 语句"""
        rows = self._get_export_rows(table_name, limit, where)
        if not rows:
            return ""

        lines = []
        for row in rows:
            values = ", ".join(self._sql_value(v) for v in row.values())
            cols = ", ".join(f"[{k}]" for k in row.keys())
            lines.append(f"INSERT INTO [{table_name}] ({cols}) VALUES ({values});")
        return "\n".join(lines)

    def _get_export_rows(self, table_name: str, limit: int, where: str) -> list:
        """获取导出数据"""
        where_clause = f"WHERE {where}" if where else ""
        sql = f"SELECT * FROM [{table_name}] {where_clause} LIMIT {limit}"
        return self.db.execute_query(sql)

    def _sql_value(self, value) -> str:
        """SQL 值格式化"""
        if value is None:
            return "NULL"
        if isinstance(value, (int, float)):
            return str(value)
        return f"'{str(value).replace(chr(39), chr(39)+chr(39))}'"

    def close(self):
        """关闭连接"""
        self.db.close()
        self.inspector.close()
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_service/test_export_service.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: ExportService CSV/JSON/SQL导出"
```

---

## Phase 4: API 层 - HTTP 接口

### Task 10: 创建 Pydantic 模型

**Objective:** 定义 API 请求/响应模型

**Files:**
- Create: `src/api/models.py`

**Step 1: 创建模型文件**

```python
"""API 请求/响应模型"""
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


class PaginatedQuery(BaseModel):
    """分页查询参数"""
    page: int = Field(1, ge=1)
    page_size: int = Field(25, ge=1, le=1000)
    sort_by: Optional[str] = None
    sort_order: str = Field("asc", pattern="^(asc|desc)$")
    search: Optional[str] = None


class InsertRowRequest(BaseModel):
    """插入行请求"""
    data: Dict[str, Any]


class UpdateRowRequest(BaseModel):
    """更新行请求"""
    data: Dict[str, Any]


class SQLQueryRequest(BaseModel):
    """SQL 查询请求"""
    sql: str = Field(..., min_length=1, max_length=10000)


class APIResponse(BaseModel):
    """通用 API 响应"""
    success: bool
    data: Any = None
    error: Optional[str] = None
    message: Optional[str] = None


class TableInfo(BaseModel):
    """表信息"""
    name: str
    row_count: int = 0


class DatabaseInfo(BaseModel):
    """数据库信息"""
    path: str
    file_size: int
    file_size_mb: float
    table_count: int
    total_rows: int
    tables: List[str]
```

**Step 2: Commit**

```bash
git add -A && git commit -m "feat: Pydantic API 模型定义"
```

---

### Task 11: 实现中间件

**Objective:** 认证、日志、只读模式中间件

**Files:**
- Create: `src/api/middleware.py`

**Step 1: 编写测试**

Create: `tests/test_api/test_middleware.py`

```python
"""中间件测试"""
import pytest
from httpx import ASGITransport, AsyncClient
from fastapi import FastAPI
from src.api.middleware import AuthMiddleware, ReadOnlyMiddleware
from src.config.settings import Settings


async def test_auth_required():
    """测试需要认证"""
    app = FastAPI()
    app.add_middleware(AuthMiddleware, password="secret")

    @app.get("/test")
    async def test_endpoint():
        return {"ok": True}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/test")
        assert resp.status_code == 401
        resp2 = await client.get("/test", headers={"Authorization": "Basic c2VjcmV0"})
        assert resp2.status_code == 200


async def test_no_auth_when_empty():
    """测试无密码时不需要认证"""
    app = FastAPI()
    app.add_middleware(AuthMiddleware, password=None)

    @app.get("/test")
    async def test_endpoint():
        return {"ok": True}

    transport = ASGITTrans port(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/test")
        assert resp.status_code == 200
```

**Step 2: 实现中间件**

```python
"""API 中间件 - 认证/日志/只读模式"""
import time
import base64
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse


logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    """Basic Auth 中间件"""

    def __init__(self, app, password: str = None):
        super().__init__(app)
        self.password = password

    async def dispatch(self, request: Request, call_next):
        # 无密码则跳过认证
        if not self.password:
            return await call_next(request)

        # 静态文件跳过认证
        if request.url.path.startswith("/static/"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Basic "):
            return JSONResponse(
                status_code=401,
                content={"error": "需要认证"},
                headers={"WWW-Authenticate": "Basic realm='SQLite Console'"}
            )

        try:
            credentials = base64.b64decode(auth_header[6:]).decode("utf-8")
            username, pwd = credentials.split(":", 1)
            if pwd != self.password:
                return JSONResponse(
                    status_code=401,
                    content={"error": "密码错误"}
                )
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"error": "认证格式错误"}
            )

        return await call_next(request)


class LoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        elapsed = time.time() - start_time
        logger.info(f"{request.method} {request.url.path} - {response.status_code} - {elapsed:.3f}s")
        return response


class ReadOnlyMiddleware(BaseHTTPMiddleware):
    """只读模式中间件 - 阻止写操作"""

    def __init__(self, app, read_only: bool = False):
        super().__init__(app)
        self.read_only = read_only

    async def dispatch(self, request: Request, call_next):
        if self.read_only and request.method in ("POST", "PUT", "PATCH", "DELETE"):
            return JSONResponse(
                status_code=403,
                content={"error": "只读模式不允许写入操作"}
            )
        return await call_next(request)
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_api/test_middleware.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: Auth/Logging/ReadOnly 中间件"
```

---

### Task 12: 实现 API 路由

**Objective:** FastAPI 路由，覆盖所有 REST API 端点

**Files:**
- Create: `src/api/routes.py`

**Step 1: 编写测试**

Create: `tests/test_api/test_routes.py`

```python
"""API 路由测试"""
import pytest
from httpx import ASGITransport, AsyncClient
from fastapi import FastAPI
from src.api.routes import setup_routes
from src.config.settings import Settings


@pytest.fixture
async def api_client(seed_test_db):
    """API 测试客户端"""
    app = FastAPI()
    setup_routes(app, str(seed_test_db), read_only=False, password=None)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


class TestAPIRoutes:
    """API 路由测试类"""

    async def test_get_tables(self, api_client):
        """测试获取表列表"""
        resp = await api_client.get("/api/tables")
        assert resp.status_code == 200
        data = resp.json()
        assert "tables" in data

    async def test_get_table_schema(self, api_client):
        """测试获取表结构"""
        resp = await api_client.get("/api/tables/users/schema")
        assert resp.status_code == 200
        data = resp.json()
        assert "columns" in data

    async def test_get_rows(self, api_client):
        """测试获取行数据"""
        resp = await api_client.get("/api/tables/users/rows?page=1&page_size=10")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["rows"]) == 10
        assert data["total"] == 50

    async def test_insert_row(self, api_client):
        """测试插入行"""
        resp = await api_client.post("/api/tables/users/rows", json={
            "data": {"name": "API User", "email": "api@test.com", "age": 25}
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"]

    async def test_update_row(self, api_client):
        """测试更新行"""
        resp = await api_client.patch("/api/tables/users/rows/1", json={
            "data": {"name": "Updated via API"}
        })
        assert resp.status_code == 200

    async def test_delete_row(self, api_client):
        """测试删除行"""
        resp = await api_client.delete("/api/tables/users/rows/50")
        assert resp.status_code == 200

    async def test_execute_sql(self, api_client):
        """测试执行 SQL"""
        resp = await api_client.post("/api/query", json={"sql": "SELECT COUNT(*) as cnt FROM users"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["rows"][0]["cnt"] == 50

    async def test_export_csv(self, api_client):
        """测试 CSV 导出"""
        resp = await api_client.get("/api/tables/users/export?format=csv&limit=10")
        assert resp.status_code == 200
        assert "text/csv" in resp.headers.get("content-type", "")

    async def test_health_check(self, api_client):
        """测试健康检查"""
        resp = await api_client.get("/api/health")
        assert resp.status_code == 200
```

**Step 2: 实现路由**

```python
"""FastAPI 路由定义"""
import logging
from typing import Optional
from fastapi import APIRouter, Query
from fastapi.responses import Response
from src.api.models import PaginatedQuery, InsertRowRequest, UpdateRowRequest, SQLQueryRequest
from src.service.table_service import TableService
from src.service.row_service import RowService
from src.service.query_service import QueryService
from src.service.export_service import ExportService

logger = logging.getLogger(__name__)


def setup_routes(app, db_path: str, read_only: bool = False, password: str = None):
    """设置 API 路由

    Args:
        app: FastAPI 应用实例
        db_path: 数据库路径
        read_only: 只读模式
        password: 访问密码
    """
    from src.api.middleware import AuthMiddleware, LoggingMiddleware, ReadOnlyMiddleware

    # 添加中间件
    if password:
        app.add_middleware(AuthMiddleware, password=password)
    app.add_middleware(LoggingMiddleware)
    if read_only:
        app.add_middleware(ReadOnlyMiddleware, read_only=True)

    router = APIRouter(prefix="/api")

    # 服务实例
    table_svc = TableService(db_path)
    row_svc = RowService(db_path, read_only=read_only)
    query_svc = QueryService(db_path, read_only=read_only)
    export_svc = ExportService(db_path)

    @router.get("/health")
    async def health_check():
        """健康检查"""
        return {"status": "ok", "db_path": db_path, "read_only": read_only}

    @router.get("/info")
    async def database_info():
        """数据库概览信息"""
        return table_svc.get_database_overview()

    @router.get("/tables")
    async def list_tables(with_counts: bool = True):
        """获取表列表"""
        return {"tables": table_svc.list_tables(with_counts=with_counts)}

    @router.get("/tables/{table_name}/schema")
    async def get_table_schema(table_name: str):
        """获取表结构"""
        schema = table_svc.get_table_detail(table_name)
        if not schema:
            return {"error": f"表不存在: {table_name}"}
        return schema

    @router.get("/tables/{table_name}/rows")
    async def get_rows(
        table_name: str,
        page: int = Query(1, ge=1),
        page_size: int = Query(25, ge=1, le=1000),
        sort_by: Optional[str] = None,
        sort_order: str = Query("asc"),
        search: Optional[str] = None
    ):
        """分页获取表数据"""
        return row_svc.query_rows(table_name, page, page_size, sort_by, sort_order, search)

    @router.post("/tables/{table_name}/rows")
    async def insert_row(table_name: str, req: InsertRowRequest):
        """插入新行"""
        return row_svc.insert_row(table_name, req.data)

    @router.patch("/tables/{table_name}/rows/{rowid}")
    async def update_row(table_name: str, rowid: int, req: UpdateRowRequest):
        """更新行"""
        return row_svc.update_row(table_name, rowid, req.data)

    @router.delete("/tables/{table_name}/rows/{rowid}")
    async def delete_row(table_name: str, rowid: int):
        """删除行"""
        return row_svc.delete_row(table_name, rowid)

    @router.post("/query")
    async def execute_sql(req: SQLQueryRequest):
        """执行自定义 SQL 查询"""
        return query_svc.execute(req.sql)

    @router.get("/tables/{table_name}/export")
    async def export_data(
        table_name: str,
        format: str = Query("csv", pattern="^(csv|json|sql)$"),
        limit: int = Query(10000, ge=1, le=100000)
    ):
        """导出数据"""
        if format == "csv":
            content = export_svc.export_csv(table_name, limit=limit)
            media_type = "text/csv"
        elif format == "json":
            content = export_svc.export_json(table_name, limit=limit)
            media_type = "application/json"
        else:
            content = export_svc.export_sql(table_name, limit=limit)
            media_type = "text/plain"

        return Response(content=content, media_type=media_type)

    app.include_router(router)
```

**Step 3: 运行测试**

```bash
python -m pytest tests/test_api/test_routes.py -v
```

**Step 4: Commit**

```bash
git add -A && git commit -m "feat: API 路由 - 完整 REST 端点"
```

---

## Phase 5: 应用入口

### Task 13: 创建主入口

**Objective:** 应用启动、CLI 参数解析、服务启动

**Files:**
- Create: `main.py`

**Step 1: 实现 main.py**

```python
"""SQLite Web Console - 主入口"""
import argparse
import logging
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from src.config.settings import Settings
from src.api.routes import setup_routes

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


def create_app(settings: Settings) -> FastAPI:
    """创建 FastAPI 应用"""
    app = FastAPI(
        title="SQLite Web Console",
        description="A lightweight, embeddable SQLite database management interface",
        version="0.1.0"
    )

    # 使用第一个数据库路径
    db_path = settings.db_path or (settings.db_paths[0] if settings.db_paths else None)
    if not db_path:
        raise ValueError("未指定数据库路径。设置 SQLITE_CONSOLE_DB_PATH 环境变量或使用 --db 参数。")

    logger.info(f"加载数据库: {db_path} (只读: {settings.read_only})")

    # 设置 API 路由
    setup_routes(app, db_path, read_only=settings.read_only, password=settings.password)

    # 挂载静态文件
    import os
    ui_path = os.path.join(os.path.dirname(__file__), "ui")
    if os.path.exists(ui_path):
        app.mount("/static", StaticFiles(directory=ui_path), name="static")

    @app.get("/")
    async def index():
        """首页"""
        index_path = os.path.join(ui_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return {"message": "SQLite Web Console", "api": "/api/health"}

    return app


def main():
    """CLI 入口"""
    parser = argparse.ArgumentParser(description="SQLite Web Console")
    parser.add_argument("db_path", nargs="?", help="SQLite 数据库文件路径")
    parser.add_argument("--host", default=None, help="监听地址")
    parser.add_argument("--port", type=int, default=None, help="监听端口")
    parser.add_argument("--password", default=None, help="访问密码")
    parser.add_argument("--read-only", action="store_true", help="只读模式")
    parser.add_argument("--page-size", type=int, default=None, help="默认每页行数")

    args = parser.parse_args()

    # CLI 参数优先于环境变量
    if args.db_path:
        import os
        os.environ["SQLITE_CONSOLE_DB_PATH"] = args.db_path
    if args.host:
        os.environ["SQLITE_CONSOLE_HOST"] = args.host
    if args.port:
        os.environ["SQLITE_CONSOLE_PORT"] = str(args.port)
    if args.password:
        os.environ["SQLITE_CONSOLE_PASSWORD"] = args.password
    if args.read_only:
        os.environ["SQLITE_CONSOLE_READ_ONLY"] = "true"
    if args.page_size:
        os.environ["SQLITE_CONSOLE_PAGE_SIZE"] = str(args.page_size)

    settings = Settings()
    app = create_app(settings)

    logger.info(f"启动 SQLite Web Console: http://{settings.host}:{settings.port}")
    uvicorn.run(app, host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
```

**Step 2: 冒烟测试**

```bash
cd /home/liushengli/my/sqlite3_console
SQLITE_CONSOLE_DB_PATH=/home/liushengli/my/emind/data/emind.db python -c "from main import create_app; from src.config.settings import Settings; s = Settings(); app = create_app(s); print('App created successfully')"
```

**Step 3: Commit**

```bash
git add -A && git commit -m "feat: 应用入口 + CLI 参数 + FastAPI 组装"
```

---

## Phase 6: 前端 UI

### Task 14: 创建 HTML 主页面

**Objective:** 单页应用主结构

**Files:**
- Create: `ui/index.html`

**Step 1: 创建 index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SQLite Web Console</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <div id="app">
        <!-- 顶部导航栏 -->
        <header class="header">
            <div class="header__title">
                <h1>SQLite Web Console</h1>
                <span id="db-info" class="header__db-info"></span>
            </div>
            <div class="header__actions">
                <button id="btn-theme" class="btn btn--icon" title="切换主题">🌙</button>
                <button id="btn-query" class="btn btn--primary" title="SQL 查询">SQL</button>
            </div>
        </header>

        <div class="main-layout">
            <!-- 侧边栏 - 表列表 -->
            <aside class="sidebar" id="sidebar">
                <div class="sidebar__search">
                    <input type="text" id="table-search" placeholder="搜索表..." class="input">
                </div>
                <ul class="table-list" id="table-list">
                    <!-- 动态填充 -->
                </ul>
            </aside>

            <!-- 主内容区 -->
            <main class="content" id="content">
                <div id="welcome-screen" class="welcome">
                    <h2>欢迎使用 SQLite Web Console</h2>
                    <p>从左侧选择一个表开始浏览数据</p>
                </div>

                <!-- 表数据视图 -->
                <div id="table-view" class="table-view hidden">
                    <div class="table-view__header">
                        <h2 id="table-title"></h2>
                        <div class="table-view__actions">
                            <button id="btn-schema" class="btn btn--small">结构</button>
                            <button id="btn-add-row" class="btn btn--small btn--success">+ 新增</button>
                            <button id="btn-export" class="btn btn--small">导出</button>
                        </div>
                    </div>

                    <!-- 数据网格 -->
                    <div class="data-grid" id="data-grid">
                        <div class="data-grid__loading hidden" id="grid-loading">加载中...</div>
                        <table class="grid-table" id="grid-table">
                            <thead id="grid-head"></thead>
                            <tbody id="grid-body"></tbody>
                        </table>
                    </div>

                    <!-- 分页 -->
                    <div class="pagination" id="pagination">
                        <span id="page-info"></span>
                        <button id="btn-prev" class="btn btn--small">上一页</button>
                        <select id="page-size-select" class="select select--small">
                            <option value="10">10 行</option>
                            <option value="25" selected>25 行</option>
                            <option value="50">50 行</option>
                            <option value="100">100 行</option>
                        </select>
                        <button id="btn-next" class="btn btn--small">下一页</button>
                    </div>
                </div>

                <!-- Schema 查看器 -->
                <div id="schema-view" class="schema-view hidden">
                    <h2>表结构</h2>
                    <div id="schema-content"></div>
                    <button id="btn-back-to-data" class="btn">返回数据</button>
                </div>

                <!-- SQL 查询编辑器 -->
                <div id="query-view" class="query-view hidden">
                    <h2>SQL 查询</h2>
                    <textarea id="sql-editor" class="sql-editor" placeholder="输入 SQL 语句..."></textarea>
                    <div class="query-actions">
                        <button id="btn-execute-sql" class="btn btn--primary">执行 (Ctrl+Enter)</button>
                        <button id="btn-close-query" class="btn">关闭</button>
                    </div>
                    <div id="query-result" class="query-result hidden">
                        <div id="query-result-info"></div>
                        <table class="grid-table" id="query-result-table">
                            <thead id="query-result-head"></thead>
                            <tbody id="query-result-body"></tbody>
                        </table>
                    </div>
                </div>
            </main>
        </div>

        <!-- 编辑/新增行弹窗 -->
        <div id="row-modal" class="modal hidden">
            <div class="modal__content">
                <h3 id="modal-title"></h3>
                <form id="row-form"></form>
                <div class="modal__actions">
                    <button id="btn-save-row" class="btn btn--primary">保存</button>
                    <button id="btn-cancel-row" class="btn">取消</button>
                </div>
            </div>
        </div>

        <!-- 删除确认弹窗 -->
        <div id="delete-modal" class="modal hidden">
            <div class="modal__content modal__content--small">
                <p>确定要删除这条记录吗？此操作不可撤销。</p>
                <div class="modal__actions">
                    <button id="btn-confirm-delete" class="btn btn--danger">删除</button>
                    <button id="btn-cancel-delete" class="btn">取消</button>
                </div>
            </div>
        </div>

        <!-- 操作提示 -->
        <div id="toast" class="toast hidden"></div>
    </div>

    <script src="/static/js/api_client.js"></script>
    <script src="/static/js/app.js"></script>
    <script src="/static/js/sidebar.js"></script>
    <script src="/static/js/grid.js"></script>
    <script src="/static/js/schema_viewer.js"></script>
    <script src="/static/js/query_editor.js"></script>
</body>
</html>
```

**Step 2: Commit**

```bash
git add -A && git commit -m "feat: HTML 主页面结构"
```

---

### Task 15: 创建 CSS 样式

**Objective:** 响应式样式，支持主题切换

**Files:**
- Create: `ui/css/style.css`

**Step 1: 创建 style.css**

```css
/* SQLite Web Console - 样式表 */

/* === CSS Variables / 主题令牌 === */
:root {
    --bg-primary: #ffffff;
    --bg-secondary: #f8f9fa;
    --bg-tertiary: #e9ecef;
    --text-primary: #212529;
    --text-secondary: #6c757d;
    --border-color: #dee2e6;
    --accent-color: #0d6efd;
    --success-color: #198754;
    --danger-color: #dc3545;
    --warning-color: #ffc107;
    --header-height: 56px;
    --sidebar-width: 260px;
    --font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --shadow: 0 1px 3px rgba(0,0,0,0.1);
    --radius: 6px;
}

[data-theme="dark"] {
    --bg-primary: #1a1a2e;
    --bg-secondary: #16213e;
    --bg-tertiary: #0f3460;
    --text-primary: #e4e4e4;
    --text-secondary: #adb5bd;
    --border-color: #2d3748;
    --accent-color: #4dabf7;
    --success-color: #51cf66;
    --danger-color: #ff6b6b;
    --shadow: 0 1px 3px rgba(0,0,0,0.3);
}

/* === Reset & Base === */
* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: var(--font-family);
    background: var(--bg-secondary);
    color: var(--text-primary);
    line-height: 1.6;
}

.hidden { display: none !important; }

/* === Header === */
.header {
    height: var(--header-height);
    background: var(--bg-primary);
    border-bottom: 1px solid var(--border-color);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;
    position: fixed;
    top: 0; left: 0; right: 0;
    z-index: 100;
    box-shadow: var(--shadow);
}

.header__title h1 {
    font-size: 18px;
    font-weight: 600;
}

.header__db-info {
    font-size: 12px;
    color: var(--text-secondary);
    margin-left: 12px;
}

.header__actions {
    display: flex;
    gap: 8px;
}

/* === Layout === */
.main-layout {
    display: flex;
    margin-top: var(--header-height);
    min-height: calc(100vh - var(--header-height));
}

/* === Sidebar === */
.sidebar {
    width: var(--sidebar-width);
    background: var(--bg-primary);
    border-right: 1px solid var(--border-color);
    padding: 16px;
    overflow-y: auto;
    position: fixed;
    top: var(--header-height);
    bottom: 0;
    left: 0;
}

.sidebar__search {
    margin-bottom: 12px;
}

.table-list {
    list-style: none;
}

.table-list li {
    padding: 8px 12px;
    margin-bottom: 2px;
    border-radius: var(--radius);
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: background 0.15s;
}

.table-list li:hover {
    background: var(--bg-tertiary);
}

.table-list li.active {
    background: var(--accent-color);
    color: white;
}

.table-list li .row-count {
    font-size: 11px;
    opacity: 0.7;
}

/* === Content === */
.content {
    margin-left: var(--sidebar-width);
    flex: 1;
    padding: 20px;
    min-height: calc(100vh - var(--header-height));
}

/* === Buttons === */
.btn {
    padding: 8px 16px;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    background: var(--bg-primary);
    color: var(--text-primary);
    cursor: pointer;
    font-size: 14px;
    transition: all 0.15s;
}

.btn:hover { background: var(--bg-tertiary); }
.btn--primary { background: var(--accent-color); color: white; border-color: var(--accent-color); }
.btn--primary:hover { opacity: 0.9; }
.btn--success { background: var(--success-color); color: white; border-color: var(--success-color); }
.btn--danger { background: var(--danger-color); color: white; border-color: var(--danger-color); }
.btn--small { padding: 4px 10px; font-size: 12px; }
.btn--icon { padding: 8px; font-size: 18px; }

/* === Input / Select === */
.input {
    width: 100%;
    padding: 8px 12px;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    background: var(--bg-primary);
    color: var(--text-primary);
    font-size: 14px;
}

.input:focus { outline: none; border-color: var(--accent-color); }

.select {
    padding: 6px 10px;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    background: var(--bg-primary);
    color: var(--text-primary);
}

/* === Data Grid === */
.table-view__header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
}

.table-view__actions {
    display: flex;
    gap: 8px;
}

.grid-table {
    width: 100%;
    border-collapse: collapse;
    background: var(--bg-primary);
    border-radius: var(--radius);
    overflow: hidden;
    box-shadow: var(--shadow);
}

.grid-table th, .grid-table td {
    padding: 10px 12px;
    text-align: left;
    border-bottom: 1px solid var(--border-color);
    font-size: 13px;
}

.grid-table th {
    background: var(--bg-tertiary);
    font-weight: 600;
    cursor: pointer;
    user-select: none;
    position: sticky;
    top: 0;
}

.grid-table th:hover { background: var(--border-color); }

.grid-table tbody tr:hover { background: var(--bg-secondary); }

.grid-table tbody tr:nth-child(even) { background: var(--bg-secondary); }

.grid-table tbody tr.selected { background: rgba(13, 110, 253, 0.1); }

/* === Pagination === */
.pagination {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 16px;
    padding: 12px 0;
}

#page-info {
    font-size: 13px;
    color: var(--text-secondary);
}

/* === Schema View === */
.schema-view {
    background: var(--bg-primary);
    padding: 20px;
    border-radius: var(--radius);
    box-shadow: var(--shadow);
}

.schema-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 12px;
}

.schema-table th, .schema-table td {
    padding: 8px 12px;
    border: 1px solid var(--border-color);
    font-size: 13px;
}

.schema-table th {
    background: var(--bg-tertiary);
}

/* === SQL Editor === */
.sql-editor {
    width: 100%;
    min-height: 150px;
    padding: 12px;
    font-family: 'Courier New', monospace;
    font-size: 14px;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    background: var(--bg-primary);
    color: var(--text-primary);
    resize: vertical;
}

.query-actions {
    margin: 12px 0;
    display: flex;
    gap: 8px;
}

/* === Modal === */
.modal {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.modal__content {
    background: var(--bg-primary);
    padding: 24px;
    border-radius: var(--radius);
    min-width: 400px;
    max-width: 600px;
    max-height: 80vh;
    overflow-y: auto;
}

.modal__content--small {
    min-width: 300px;
}

.modal__actions {
    margin-top: 16px;
    display: flex;
    gap: 8px;
    justify-content: flex-end;
}

/* === Toast === */
.toast {
    position: fixed;
    bottom: 20px;
    right: 20px;
    padding: 12px 20px;
    border-radius: var(--radius);
    background: var(--bg-primary);
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    z-index: 2000;
    animation: slideIn 0.3s ease;
}

.toast--success { border-left: 4px solid var(--success-color); }
.toast--error { border-left: 4px solid var(--danger-color); }

@keyframes slideIn {
    from { transform: translateX(100%); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}

/* === Loading === */
.data-grid__loading {
    text-align: center;
    padding: 40px;
    color: var(--text-secondary);
}

/* === Welcome === */
.welcome {
    text-align: center;
    padding: 100px 20px;
    color: var(--text-secondary);
}

.welcome h2 {
    margin-bottom: 12px;
    color: var(--text-primary);
}

/* === Responsive === */
@media (max-width: 768px) {
    .sidebar {
        width: 200px;
    }
    .content {
        margin-left: 200px;
    }
}
```

**Step 2: Commit**

```bash
git add -A && git commit -m "feat: CSS 样式 - 响应式+主题切换"
```

---

### Task 16: 创建前端 JS 模块

**Objective:** API 客户端、应用主逻辑、侧边栏、数据网格、Schema 查看器、SQL 编辑器

**Files:**
- Create: `ui/js/api_client.js`
- Create: `ui/js/app.js`
- Create: `ui/js/sidebar.js`
- Create: `ui/js/grid.js`
- Create: `ui/js/schema_viewer.js`
- Create: `ui/js/query_editor.js`

**Step 1: api_client.js**

```javascript
/** API 客户端封装 */
const APIClient = (() => {
    const BASE = '/api';

    async function request(path, options = {}) {
        const url = BASE + path;
        const headers = { 'Content-Type': 'application/json' };

        const resp = await fetch(url, { ...options, headers: { ...headers, ...options.headers } });
        if (!resp.ok) {
            const err = await resp.json().catch(() => ({ error: resp.statusText }));
            throw new Error(err.error || resp.statusText);
        }
        return resp.json();
    }

    return {
        getTables: () => request('/tables?with_counts=true'),
        getSchema: (table) => request(`/tables/${table}/schema`),
        getRows: (table, params = {}) => {
            const qs = new URLSearchParams(params).toString();
            return request(`/tables/${table}/rows?${qs}`);
        },
        insertRow: (table, data) => request(`/tables/${table}/rows`, {
            method: 'POST', body: JSON.stringify({ data })
        }),
        updateRow: (table, rowid, data) => request(`/tables/${table}/rows/${rowid}`, {
            method: 'PATCH', body: JSON.stringify({ data })
        }),
        deleteRow: (table, rowid) => request(`/tables/${table}/rows/${rowid}`, {
            method: 'DELETE'
        }),
        executeSQL: (sql) => request('/query', {
            method: 'POST', body: JSON.stringify({ sql })
        }),
        getDBInfo: () => request('/info'),
        health: () => request('/health')
    };
})();
```

**Step 2: app.js**

```javascript
/** 应用主逻辑 */
const App = (() => {
    let currentTable = null;
    let dbInfo = null;

    async function init() {
        try {
            dbInfo = await APIClient.getDBInfo();
            document.getElementById('db-info').textContent =
                `${dbInfo.table_count} 表 / ${dbInfo.total_rows} 行 / ${dbInfo.file_size_mb} MB`;

            // 主题切换
            const themeBtn = document.getElementById('btn-theme');
            const saved = localStorage.getItem('theme') || 'light';
            document.documentElement.setAttribute('data-theme', saved);
            themeBtn.textContent = saved === 'dark' ? '☀️' : '🌙';
            themeBtn.addEventListener('click', toggleTheme);

            // SQL 查询按钮
            document.getElementById('btn-query').addEventListener('click', () => {
                showView('query-view');
            });

            // 初始化各模块
            Sidebar.init();
            Grid.init();
            QueryEditor.init();
        } catch (e) {
            showToast('连接失败: ' + e.message, 'error');
        }
    }

    function toggleTheme() {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        document.getElementById('btn-theme').textContent = next === 'dark' ? '☀️' : '🌙';
    }

    function showView(viewId) {
        ['table-view', 'schema-view', 'query-view', 'welcome-screen'].forEach(id => {
            document.getElementById(id).classList.add('hidden');
        });
        document.getElementById(viewId).classList.remove('hidden');
    }

    function selectTable(name) {
        currentTable = name;
        showView('table-view');
        document.getElementById('table-title').textContent = name;
        Grid.loadData(name, { page: 1, page_size: 25 });
        Sidebar.highlight(name);
    }

    function showToast(msg, type = 'success') {
        const toast = document.getElementById('toast');
        toast.textContent = msg;
        toast.className = `toast toast--${type}`;
        setTimeout(() => toast.classList.add('hidden'), 3000);
    }

    return { init, selectTable, showView, showToast, get currentTable() { return currentTable; } };
})();

document.addEventListener('DOMContentLoaded', () => App.init());
```

**Step 3: sidebar.js**

```javascript
/** 侧边栏 - 表列表管理 */
const Sidebar = (() => {
    let allTables = [];

    async function init() {
        try {
            const data = await APIClient.getTables();
            allTables = data.tables;
            render(allTables);

            document.getElementById('table-search').addEventListener('input', (e) => {
                const kw = e.target.value.toLowerCase();
                const filtered = allTables.filter(t => t.name.toLowerCase().includes(kw));
                render(filtered);
            });
        } catch (e) {
            App.showToast('加载表列表失败: ' + e.message, 'error');
        }
    }

    function render(tables) {
        const list = document.getElementById('table-list');
        list.innerHTML = tables.map(t => `
            <li data-table="${t.name}" onclick="Sidebar.onTableClick('${t.name}')">
                <span>${t.name}</span>
                <span class="row-count">${t.row_count || 0}</span>
            </li>
        `).join('');
    }

    function highlight(name) {
        document.querySelectorAll('.table-list li').forEach(li => {
            li.classList.toggle('active', li.dataset.table === name);
        });
    }

    function onTableClick(name) {
        App.selectTable(name);
    }

    return { init, highlight, onTableClick };
})();
```

**Step 4: grid.js**

```javascript
/** 数据网格 - 分页/排序/CRUD */
const Grid = (() => {
    let state = { table: null, page: 1, page_size: 25, sort_by: null, sort_order: 'asc' };

    function init() {
        document.getElementById('btn-prev').addEventListener('click', () => changePage(-1));
        document.getElementById('btn-next').addEventListener('click', () => changePage(1));
        document.getElementById('page-size-select').addEventListener('change', (e) => {
            state.page_size = parseInt(e.target.value);
            state.page = 1;
            loadData(state.table, state);
        });
        document.getElementById('btn-schema').addEventListener('click', showSchema);
        document.getElementById('btn-add-row').addEventListener('click', addRow);
        document.getElementById('btn-export').addEventListener('click', exportData);
        document.getElementById('btn-back-to-data').addEventListener('click', () => {
            App.showView('table-view');
        });
    }

    async function loadData(table, params = {}) {
        state = { ...state, ...params, table };
        const loading = document.getElementById('grid-loading');
        loading.classList.remove('hidden');

        try {
            const result = await APIClient.getRows(table, state);
            render(result);
        } catch (e) {
            App.showToast('加载数据失败: ' + e.message, 'error');
        } finally {
            loading.classList.add('hidden');
        }
    }

    function render(result) {
        if (!result.success && result.error) {
            App.showToast(result.error, 'error');
            return;
        }

        const columns = result.rows.length > 0 ? Object.keys(result.rows[0]) : [];

        // 表头
        const thead = document.getElementById('grid-head');
        thead.innerHTML = '<tr>' + columns.map(col =>
            `<th onclick="Grid.onSort('${col}')">${col} ${state.sort_by === col ? (state.sort_order === 'asc' ? '↑' : '↓') : ''}</th>`
        ).join('') + '</tr>';

        // 表体
        const tbody = document.getElementById('grid-body');
        tbody.innerHTML = result.rows.map((row, i) =>
            '<tr>' + columns.map(col =>
                `<td title="${escapeHtml(String(row[col] || ''))}">${truncate(String(row[col] || ''), 50)}</td>`
            ).join('') + '</tr>'
        ).join('');

        // 分页信息
        document.getElementById('page-info').textContent =
            `共 ${result.total} 行 / 第 ${result.page}/${result.total_pages} 页`;
    }

    function onSort(column) {
        if (state.sort_by === column) {
            state.sort_order = state.sort_order === 'asc' ? 'desc' : 'asc';
        } else {
            state.sort_by = column;
            state.sort_order = 'asc';
        }
        loadData(state.table, state);
    }

    function changePage(delta) {
        state.page += delta;
        loadData(state.table, state);
    }

    async function showSchema() {
        try {
            const schema = await APIClient.getSchema(state.table);
            App.showView('schema-view');
            renderSchema(schema);
        } catch (e) {
            App.showToast('加载结构失败: ' + e.message, 'error');
        }
    }

    function renderSchema(schema) {
        const content = document.getElementById('schema-content');
        content.innerHTML = `
            <table class="schema-table">
                <thead><tr><th>列名</th><th>类型</th><th>非空</th><th>默认值</th><th>主键</th></tr></thead>
                <tbody>
                    ${schema.columns.map(c => `
                        <tr>
                            <td>${c.name}</td>
                            <td>${c.type || '-'}</td>
                            <td>${c.notnull ? '✓' : '✗'}</td>
                            <td>${c.dflt_value || 'NULL'}</td>
                            <td>${c.pk ? '✓' : '✗'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
            <div style="margin-top:12px"><strong>建表 SQL:</strong><pre style="background:var(--bg-tertiary);padding:12px;border-radius:6px;margin-top:8px;overflow-x:auto;font-size:12px">${escapeHtml(schema.create_sql || '')}</pre></div>
        `;
    }

    async function addRow() {
        const schema = await APIClient.getSchema(state.table);
        showRowModal(schema, null);
    }

    function showRowModal(schema, existingData) {
        const modal = document.getElementById('row-modal');
        const title = document.getElementById('modal-title');
        const form = document.getElementById('row-form');

        title.textContent = existingData ? '编辑记录' : '新增记录';
        form.innerHTML = schema.columns
            .filter(c => !c.pk || existingData)
            .map(c => `
                <div style="margin-bottom:12px">
                    <label style="display:block;font-size:12px;color:var(--text-secondary);margin-bottom:4px">${c.name}</label>
                    <input type="text" name="${c.name}" value="${existingData ? escapeHtml(String(existingData[c.name] || '')) : ''}"
                           class="input" ${c.notnull ? 'required' : ''}>
                </div>
            `).join('');

        modal.classList.remove('hidden');

        document.getElementById('btn-save-row').onclick = async () => {
            const formData = {};
            form.querySelectorAll('input[name]').forEach(input => {
                if (input.name !== schema.primary_keys?.[0]) {
                    formData[input.name] = input.value;
                }
            });

            try {
                if (existingData) {
                    const pk = schema.primary_keys?.[0] || 'id';
                    await APIClient.updateRow(state.table, existingData[pk], formData);
                    App.showToast('更新成功');
                } else {
                    await APIClient.insertRow(state.table, formData);
                    App.showToast('插入成功');
                }
                modal.classList.add('hidden');
                loadData(state.table, { page: 1 });
            } catch (e) {
                App.showToast('操作失败: ' + e.message, 'error');
            }
        };
    }

    function exportData() {
        const formats = ['csv', 'json', 'sql'];
        const fmt = prompt('选择导出格式 (csv/json/sql):', 'csv');
        if (formats.includes(fmt)) {
            window.open(`/api/tables/${state.table}/export?format=${fmt}&limit=10000`, '_blank');
        }
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    function truncate(str, max) {
        return str.length > max ? str.substring(0, max) + '...' : str;
    }

    return { init, loadData, onSort, showRowModal };
})();
```

**Step 5: query_editor.js**

```javascript
/** SQL 查询编辑器 */
const QueryEditor = (() => {
    function init() {
        const editor = document.getElementById('sql-editor');
        const executeBtn = document.getElementById('btn-execute-sql');
        const closeBtn = document.getElementById('btn-close-query');

        executeBtn.addEventListener('click', execute);
        closeBtn.addEventListener('click', () => App.showView('table-view'));

        editor.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                execute();
            }
        });
    }

    async function execute() {
        const sql = document.getElementById('sql-editor').value.trim();
        if (!sql) {
            App.showToast('请输入 SQL 语句', 'error');
            return;
        }

        try {
            const result = await APIClient.executeSQL(sql);
            if (result.success) {
                showResult(result);
            } else {
                App.showToast('执行失败: ' + result.error, 'error');
            }
        } catch (e) {
            App.showToast('执行失败: ' + e.message, 'error');
        }
    }

    function showResult(result) {
        const container = document.getElementById('query-result');
        container.classList.remove('hidden');

        document.getElementById('query-result-info').textContent =
            `${result.rows?.length || 0} 行 / 耗时 ${result.execution_time}s`;

        if (result.rows?.length > 0) {
            const columns = Object.keys(result.rows[0]);
            document.getElementById('query-result-head').innerHTML =
                '<tr>' + columns.map(c => `<th>${c}</th>`).join('') + '</tr>';
            document.getElementById('query-result-body').innerHTML =
                result.rows.map(row =>
                    '<tr>' + columns.map(c => `<td>${escapeHtml(String(row[c] ?? ''))}</td>`).join('') + '</tr>'
                ).join('');
        }
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    return { init };
})();
```

**Step 6: schema_viewer.js** (已整合到 grid.js 中，创建空模块以保持结构)

```javascript
/** Schema 查看器 - 已整合到 Grid 模块 */
const SchemaViewer = {
    init: () => {} // 功能已在 grid.js 的 showSchema() 中实现
};
```

**Step 7: Commit**

```bash
git add -A && git commit -m "feat: 前端 JS 全模块 - API/网格/查询/主题"
```

---

## Phase 7: 安全测试与集成测试

### Task 17: SQL 注入安全测试

**Objective:** 验证 SQL 注入防护

**Files:**
- Create: `tests/test_security/test_injection.py`

**Step 1: 编写安全测试**

```python
"""SQL 注入安全防护测试"""
import pytest
from src.core.query_engine import QueryEngine
from src.service.row_service import RowService


class TestSQLInjection:
    """SQL 注入防护测试"""

    def test_dangerous_keywords_blocked(self, seed_test_db):
        """测试危险关键词被阻止"""
        engine = QueryEngine(seed_test_db)
        dangerous = [
            "DROP TABLE users",
            "DELETE FROM users",
            "ALTER TABLE users ADD COLUMN x TEXT",
            "ATTACH DATABASE '/etc/passwd' AS malicious",
            "DETACH DATABASE malicious",
            "VACUUM",
            "REINDEX"
        ]
        for sql in dangerous:
            result = engine.execute(sql)
            assert not result.success, f"应该阻止: {sql}"
        engine.close()

    def test_column_injection_prevented(self, seed_test_db):
        """测试列名注入被阻止"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", sort_by="id; DROP TABLE users--")
        assert not result.get("success", True) or result.get("error")
        service.close()

    def test_union_injection_handled(self, seed_test_db):
        """测试 UNION 注入 - SELECT 允许但结果受限"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("SELECT * FROM users UNION SELECT * FROM sqlite_master")
        # UNION SELECT 是合法的查询，应该允许
        assert result.success
        engine.close()

    def test_parameterized_queries_safe(self, seed_test_db):
        """测试参数化查询安全性"""
        engine = QueryEngine(seed_test_db)
        # 即使参数包含注入代码，也应该安全
        result = engine.execute(
            "SELECT * FROM users WHERE name = ?",
            ("'; DROP TABLE users; --",)
        )
        assert result.success
        assert len(result.rows) == 0
        # 验证表仍然存在
        count = engine.execute("SELECT COUNT(*) as cnt FROM users")
        assert count.success
        engine.close()

    def test_read_only_prevents_writes(self, seed_test_db):
        """测试只读模式阻止所有写入"""
        engine = QueryEngine(seed_test_db, read_only=True)
        write_ops = [
            "INSERT INTO users (name, email, age) VALUES ('x', 'x@x.com', 1)",
            "UPDATE users SET name = 'x' WHERE id = 1",
            "DELETE FROM users WHERE id = 1"
        ]
        for sql in write_ops:
            result = engine.execute(sql)
            assert not result.success, f"只读模式应该阻止: {sql}"
        engine.close()
```

**Step 2: 运行安全测试**

```bash
python -m pytest tests/test_security/ -v
```

**Step 3: Commit**

```bash
git add -A && git commit -m "test: SQL 注入安全防护测试"
```

---

## Phase 8: 项目文档与 README

### Task 18: 创建 README.md

**Objective:** 项目说明、安装指南、使用文档

**Files:**
- Create: `README.md`

**Step 1: 创建 README.md**

```markdown
# SQLite Web Console

一个轻量、可嵌入的 SQLite 数据库 Web 管理界面。

## 特性

- 📊 表浏览与数据网格（分页、排序、搜索）
- ✏️ 完整的 CRUD 操作（增删改查）
- 🔍 自定义 SQL 查询执行
- 📤 数据导出（CSV/JSON/SQL）
- 🔒 安全：SQL 注入防护、只读模式、密码保护
- 🌙 暗色/亮色主题切换
- 📱 响应式设计

## 快速开始

### 安装

```bash
cd sqlite3_console
pip install -e ".[dev]"
```

### 使用

```bash
# 命令行模式
python main.py /path/to/your/database.db

# 指定端口和密码
python main.py /path/to/db.db --port 8080 --password mysecret --read-only

# 环境变量模式
export SQLITE_CONSOLE_DB_PATH=/path/to/db.db
export SQLITE_CONSOLE_PORT=8080
python -m main
```

访问 `http://127.0.0.1:8080` 开始使用。

## 配置

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `SQLITE_CONSOLE_DB_PATH` | 必填 | 数据库文件路径 |
| `SQLITE_CONSOLE_PORT` | 8080 | 监听端口 |
| `SQLITE_CONSOLE_HOST` | 127.0.0.1 | 绑定地址 |
| `SQLITE_CONSOLE_PASSWORD` | 无 | 访问密码 |
| `SQLITE_CONSOLE_READ_ONLY` | false | 只读模式 |
| `SQLITE_CONSOLE_PAGE_SIZE` | 25 | 默认每页行数 |

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/info` | 数据库概览 |
| GET | `/api/tables` | 表列表 |
| GET | `/api/tables/{name}/schema` | 表结构 |
| GET | `/api/tables/{name}/rows` | 分页数据 |
| POST | `/api/tables/{name}/rows` | 插入行 |
| PATCH | `/api/tables/{name}/rows/{id}` | 更新行 |
| DELETE | `/api/tables/{name}/rows/{id}` | 删除行 |
| POST | `/api/query` | 执行 SQL |
| GET | `/api/tables/{name}/export` | 导出数据 |

## 测试

```bash
pytest tests/ -v
```

## 架构

```
src/
  core/      -> 数据库操作（连接管理/Schema/查询引擎）
  service/   -> 业务逻辑（CRUD/分页/排序/导出）
  api/       -> HTTP 接口（路由/模型/中间件）
  config/    -> 应用配置
ui/
  css/       -> 样式
  js/        -> 前端逻辑
```

## 技术栈

- 后端: Python 3.11 + FastAPI
- 数据库: SQLite3
- 前端: Vanilla JS + HTML5 + CSS3
- 测试: pytest
```

**Step 2: Commit**

```bash
git add -A && git commit -m "docs: README.md 项目文档"
```

---

## 验证与部署

### Task 19: 全量测试与冒烟验证

**Objective:** 运行全部测试，验证应用可启动

**Step 1: 安装依赖**

```bash
cd /home/liushengli/my/sqlite3_console
pip install fastapi uvicorn pydantic python-multipart pytest pytest-asyncio httpx
```

**Step 2: 运行全部测试**

```bash
python -m pytest tests/ -v --tb=short
```

Expected: All tests pass

**Step 3: pyright 类型检查**

```bash
pyright src/
```

**Step 4: 冒烟测试 - 启动服务**

```bash
# 后台启动
SQLITE_CONSOLE_DB_PATH=/home/liushengli/my/emind/data/emind.db \
python main.py &

# 等待启动后测试
sleep 2
curl -s http://127.0.0.1:8080/api/health | python -m json.tool
curl -s http://127.0.0.1:8080/api/tables | python -m json.tool | head -20

# 停止服务
pkill -f "python main.py"
```

**Step 5: Commit**

```bash
git add -A && git commit -m "feat: 完整实现 - SQLite Web Console v0.1.0"
```

---

## 风险与注意事项

### 已知限制

1. **SQLite 并发写入**: SQLite 同一时间只允许一个写入者。高并发写入场景需要考虑 WAL 模式。
2. **大文件导出**: 超过 10 万行数据的导出可能占用较多内存，后续可改为流式导出。
3. **SQL 编辑器**: 当前使用原生 textarea，后续可集成 CodeMirror 6 实现语法高亮。

### 后续迭代（P2 功能）

- [ ] 批量删除支持
- [ ] 查询历史记录
- [ ] SQL 语法高亮和自动补全
- [ ] 数据导入（CSV/JSON/SQL）
- [ ] 表结构管理（添加/删除/重命名列）
- [ ] 索引管理
- [ ] 键盘快捷键
- [ ] 多数据库同时管理

### 测试覆盖目标

| 模块 | 目标覆盖率 |
|------|-----------|
| core/ | 90%+ |
| service/ | 90%+ |
| api/ | 80%+ |
| 安全测试 | 100% 危险操作覆盖 |

---

## 文件清单

本次计划涉及的文件（按创建顺序）:

| # | 文件路径 | 类型 | 行数估计 |
|---|---------|------|---------|
| 1 | `pyproject.toml` | 配置 | 30 |
| 2 | `AGENTS.md` | 文档 | 60 |
| 3 | `src/config/settings.py` | 代码 | 40 |
| 4 | `src/core/db_manager.py` | 代码 | 80 |
| 5 | `src/core/schema_inspector.py` | 代码 | 100 |
| 6 | `src/core/query_engine.py` | 代码 | 100 |
| 7 | `src/service/table_service.py` | 代码 | 50 |
| 8 | `src/service/row_service.py` | 代码 | 150 |
| 9 | `src/service/query_service.py` | 代码 | 30 |
| 10 | `src/service/export_service.py` | 代码 | 60 |
| 11 | `src/api/models.py` | 代码 | 50 |
| 12 | `src/api/middleware.py` | 代码 | 80 |
| 13 | `src/api/routes.py` | 代码 | 100 |
| 14 | `main.py` | 代码 | 70 |
| 15 | `ui/index.html` | 前端 | 120 |
| 16 | `ui/css/style.css` | 样式 | 250 |
| 17 | `ui/js/api_client.js` | 前端 | 30 |
| 18 | `ui/js/app.js` | 前端 | 60 |
| 19 | `ui/js/sidebar.js` | 前端 | 40 |
| 20 | `ui/js/grid.js` | 前端 | 150 |
| 21 | `ui/js/schema_viewer.js` | 前端 | 10 |
| 22 | `ui/js/query_editor.js` | 前端 | 50 |
| 23 | `tests/conftest.py` | 测试 | 50 |
| 24 | `tests/test_config_settings.py` | 测试 | 40 |
| 25 | `tests/test_core/test_db_manager.py` | 测试 | 50 |
| 26 | `tests/test_core/test_schema_inspector.py` | 测试 | 50 |
| 27 | `tests/test_core/test_query_engine.py` | 测试 | 60 |
| 28 | `tests/test_service/test_table_service.py` | 测试 | 40 |
| 29 | `tests/test_service/test_row_service.py` | 测试 | 70 |
| 30 | `tests/test_service/test_query_service.py` | 测试 | 30 |
| 31 | `tests/test_service/test_export_service.py` | 测试 | 30 |
| 32 | `tests/test_api/test_routes.py` | 测试 | 60 |
| 33 | `tests/test_api/test_middleware.py` | 测试 | 30 |
| 34 | `tests/test_security/test_injection.py` | 测试 | 50 |
| 35 | `README.md` | 文档 | 80 |

**总计**: ~35 个文件, ~2,500 行代码, 模块化设计确保每个文件 < 200 行