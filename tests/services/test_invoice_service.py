import os
import shutil
import tempfile
from unittest.mock import MagicMock
import pytest

from app.services.invoice_service import InvoiceService
from app.exceptions.order_exceptions import OrderNotFoundError, OrderValidationError


@pytest.fixture
def temp_invoice_dir():
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)


def test_generate_invoice_success(temp_invoice_dir):
    mock_order_dao = MagicMock()
    mock_user_dao = MagicMock()

    # Order total 1180.00 -> Net taxable = 1000.00, Total GST = 180.00 (CGST 90, SGST 90)
    mock_order_dao.get_order_by_id.return_value = {
        "order_id": 101,
        "user_id": 1,
        "total_amount": 1180.00,
        "status": "CONFIRMED",
        "created_at": "2026-08-14 20:00:00"
    }

    mock_order_dao.get_order_items.return_value = [
        {
            "order_item_id": 1,
            "product_id": 5,
            "product_name": "Wireless Mouse",
            "quantity": 2,
            "unit_price": 590.00,
            "subtotal": 1180.00
        }
    ]

    mock_user_dao.get_user_by_id.return_value = {
        "user_id": 1,
        "name": "Jane Doe",
        "email": "jane@example.com"
    }

    service = InvoiceService(order_dao=mock_order_dao, user_dao=mock_user_dao)
    result = service.generate_invoice(order_id=101, user_id=1, output_dir=temp_invoice_dir)

    assert result["order_id"] == 101
    assert result["invoice_number"].startswith("INV-")
    assert result["total_amount"] == 1180.00
    assert abs(result["net_taxable"] - 1000.00) < 0.01
    assert abs(result["cgst"] - 90.00) < 0.01
    assert abs(result["sgst"] - 90.00) < 0.01

    assert os.path.exists(result["file_path"])
    with open(result["file_path"], mode="r", encoding="utf-8") as f:
        content = f.read()
        assert "E-COMMERCE TAX INVOICE" in content
        assert "Jane Doe" in content
        assert "Wireless Mouse" in content
        assert "Central GST (CGST @ 9.0%)" in content
        assert "₹1180.00" in content or "₹1,180.00" in content or "1180.00" in content


def test_generate_invoice_order_not_found(temp_invoice_dir):
    mock_order_dao = MagicMock()
    mock_order_dao.get_order_by_id.return_value = None

    service = InvoiceService(order_dao=mock_order_dao)
    with pytest.raises(OrderNotFoundError, match="Order #999 not found"):
        service.generate_invoice(order_id=999, user_id=1, output_dir=temp_invoice_dir)


def test_generate_invoice_invalid_order_id(temp_invoice_dir):
    service = InvoiceService()
    with pytest.raises(OrderValidationError, match="Invalid order ID"):
        service.generate_invoice(order_id=0, output_dir=temp_invoice_dir)


def test_generate_invoice_empty_items(temp_invoice_dir):
    mock_order_dao = MagicMock()
    mock_order_dao.get_order_by_id.return_value = {
        "order_id": 101,
        "user_id": 1,
        "total_amount": 500.0,
        "status": "PENDING"
    }
    mock_order_dao.get_order_items.return_value = []

    service = InvoiceService(order_dao=mock_order_dao)
    with pytest.raises(OrderValidationError, match="has no associated line items"):
        service.generate_invoice(order_id=101, user_id=1, output_dir=temp_invoice_dir)
