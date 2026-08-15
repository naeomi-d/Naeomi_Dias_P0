import csv
import os
import shutil
import tempfile
from unittest.mock import MagicMock
import pytest

from app.services.data_export_service import DataExportService


@pytest.fixture
def temp_export_dir():
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)


def test_export_products_to_csv_success(temp_export_dir):
    mock_product_dao = MagicMock()
    mock_product_dao.get_all_products_for_admin.return_value = [
        {
            "product_id": 1,
            "product_name": "Laptop",
            "description": "Gaming laptop",
            "price": 75000.00,
            "stock_quantity": 10,
            "category_id": 1,
            "is_active": True
        },
        {
            "product_id": 2,
            "product_name": "Mouse",
            "description": "Wireless mouse",
            "price": 899.00,
            "stock_quantity": 25,
            "category_id": 1,
            "is_active": False
        }
    ]

    service = DataExportService(product_dao=mock_product_dao)
    result = service.export_products_to_csv(output_dir=temp_export_dir)

    assert result["record_count"] == 2
    assert os.path.exists(result["file_path"])

    with open(result["file_path"], mode="r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 2
        assert reader[0]["product_name"] == "Laptop"
        assert reader[0]["is_active"] == "1"
        assert reader[1]["product_name"] == "Mouse"
        assert reader[1]["is_active"] == "0"


def test_export_orders_to_csv_success(temp_export_dir):
    mock_order_dao = MagicMock()
    mock_order_dao.get_orders_by_user.return_value = [
        {
            "order_id": 101,
            "user_id": 1,
            "total_amount": 1500.00,
            "status": "PENDING",
            "created_at": "2026-08-14 10:00:00",
            "updated_at": "2026-08-14 10:00:00"
        }
    ]

    service = DataExportService(order_dao=mock_order_dao)
    result = service.export_orders_to_csv(user_id=1, output_dir=temp_export_dir)

    assert result["record_count"] == 1
    assert os.path.exists(result["file_path"])

    with open(result["file_path"], mode="r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        assert reader[0]["order_id"] == "101"
        assert reader[0]["status"] == "PENDING"


def test_export_low_stock_report_success(temp_export_dir):
    mock_product_dao = MagicMock()
    mock_product_dao.get_all_products_for_admin.return_value = [
        {
            "product_id": 1,
            "product_name": "Out of Stock Item",
            "price": 500.0,
            "stock_quantity": 0,
            "category_id": 1,
            "is_active": True
        },
        {
            "product_id": 2,
            "product_name": "Low Stock Item",
            "price": 1200.0,
            "stock_quantity": 3,
            "category_id": 1,
            "is_active": True
        },
        {
            "product_id": 3,
            "product_name": "Medium Stock Item",
            "price": 800.0,
            "stock_quantity": 8,
            "category_id": 1,
            "is_active": True
        },
        {
            "product_id": 4,
            "product_name": "High Stock Item",
            "price": 200.0,
            "stock_quantity": 50,
            "category_id": 1,
            "is_active": True
        },
        {
            "product_id": 5,
            "product_name": "Inactive Item",
            "price": 300.0,
            "stock_quantity": 2,
            "category_id": 1,
            "is_active": False
        }
    ]

    service = DataExportService(product_dao=mock_product_dao)
    result = service.export_low_stock_report_to_csv(threshold=10, output_dir=temp_export_dir)

    # Should only include items 1, 2, 3 (threshold <= 10 and is_active is True)
    assert result["record_count"] == 3
    assert os.path.exists(result["file_path"])

    with open(result["file_path"], mode="r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 3
        assert reader[0]["restock_urgency"] == "CRITICAL (Out of Stock)"
        assert reader[1]["restock_urgency"] == "HIGH"
        assert reader[2]["restock_urgency"] == "MEDIUM"
