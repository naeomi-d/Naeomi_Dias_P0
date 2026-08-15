import os
import tempfile
from unittest.mock import MagicMock, patch
import pytest

from app.services.product_import_service import ProductImportService


# ============================================================
# FILE VALIDATION TESTS
# ============================================================

def test_import_nonexistent_file():
    service = ProductImportService()
    with pytest.raises(FileNotFoundError, match="CSV file not found"):
        service.import_products_from_csv("non_existent_file_12345.csv")


def test_import_invalid_path_argument():
    service = ProductImportService()
    with pytest.raises(ValueError, match="File path must be a non-empty string"):
        service.import_products_from_csv("")


def test_import_empty_file():
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as tmp:
        tmp_path = tmp.name

    try:
        service = ProductImportService()
        with pytest.raises(ValueError, match="The provided CSV file is empty"):
            service.import_products_from_csv(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_import_missing_headers():
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as tmp:
        tmp.write("product_name,price,category_id\n")
        tmp.write("Laptop,75000,1\n")
        tmp_path = tmp.name

    try:
        service = ProductImportService()
        with pytest.raises(ValueError, match="Missing required CSV columns"):
            service.import_products_from_csv(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


# ============================================================
# PARSING & ROW VALIDATION TESTS
# ============================================================

def test_import_valid_csv_success():
    csv_content = (
        "product_name,description,price,stock_quantity,category_id\n"
        "Gaming Laptop,15.6 inch laptop,75000.00,10,1\n"
        "Wireless Mouse,2.4GHz mouse,899.00,25,1\n"
    )

    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as tmp:
        tmp.write(csv_content)
        tmp_path = tmp.name

    mock_product_dao = MagicMock()
    mock_category_dao = MagicMock()

    mock_category_dao.get_all_categories.return_value = [
        {"category_id": 1, "category_name": "Electronics", "is_active": True}
    ]
    # Return auto-increment product IDs
    mock_product_dao.add_product.side_effect = [101, 102]

    try:
        service = ProductImportService(
            product_dao=mock_product_dao,
            category_dao=mock_category_dao
        )
        summary = service.import_products_from_csv(tmp_path)

        assert summary["total_rows"] == 2
        assert summary["success_count"] == 2
        assert summary["failed_count"] == 0
        assert len(summary["imported_products"]) == 2
        assert summary["imported_products"][0]["product_id"] == 101
        assert summary["imported_products"][1]["product_id"] == 102
        assert mock_product_dao.add_product.call_count == 2
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_import_mixed_csv_with_edge_case_failures():
    csv_content = (
        "product_name,description,price,stock_quantity,category_id\n"
        "Valid Laptop,Good laptop,50000.00,10,1\n"
        ",Empty name,1000.00,5,1\n"
        "Zero Price Item,Item,0,5,1\n"
        "Negative Stock Item,Item,500.00,-3,1\n"
        "Invalid Category Item,Item,500.00,10,999\n"
        "Valid Laptop,Duplicate name in same CSV,50000.00,5,1\n"
    )

    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as tmp:
        tmp.write(csv_content)
        tmp_path = tmp.name

    mock_product_dao = MagicMock()
    mock_category_dao = MagicMock()

    mock_category_dao.get_all_categories.return_value = [
        {"category_id": 1, "category_name": "Electronics", "is_active": True}
    ]
    mock_product_dao.add_product.return_value = 201

    try:
        service = ProductImportService(
            product_dao=mock_product_dao,
            category_dao=mock_category_dao
        )
        summary = service.import_products_from_csv(tmp_path)

        assert summary["total_rows"] == 6
        assert summary["success_count"] == 1
        assert summary["failed_count"] == 5

        failed_reasons = [f["error"] for f in summary["failed_rows"]]
        assert any("Product name cannot be empty" in r for r in failed_reasons)
        assert any("Price must be greater than zero" in r for r in failed_reasons)
        assert any("Stock quantity cannot be negative" in r for r in failed_reasons)
        assert any("Category ID '999' does not exist" in r for r in failed_reasons)
        assert any("Duplicate product name" in r for r in failed_reasons)

        assert mock_product_dao.add_product.call_count == 1
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
