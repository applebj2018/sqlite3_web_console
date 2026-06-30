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
