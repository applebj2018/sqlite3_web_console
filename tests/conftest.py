"""测试配置 - 提供共享 fixture"""
import os
import uuid
import pytest
import sqlite3
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def test_db_path(tmp_path):
    """每个测试使用独立的 SQLite 数据库文件"""
    db_path = tmp_path / f"test_{uuid.uuid4().hex[:8]}.db"
    yield str(db_path)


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
