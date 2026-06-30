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
