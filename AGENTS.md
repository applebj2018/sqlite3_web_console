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
