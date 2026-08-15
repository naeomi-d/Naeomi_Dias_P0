import csv
import os
from datetime import datetime
from app.dao.product_dao import ProductDAO
from app.dao.order_dao import OrderDAO
from app.utils.logger import get_logger


class DataExportService:

    def __init__(self, product_dao=None, order_dao=None):
        self.product_dao = product_dao or ProductDAO()
        self.order_dao = order_dao or OrderDAO()
        self.logger = get_logger("DataExportService")

    def export_products_to_csv(self, output_dir="backups"):
        """
        Exports the entire product catalog (active and inactive) to a timestamped backup CSV file.
        """
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"products_backup_{timestamp}.csv"
        file_path = os.path.join(output_dir, filename)

        products = self.product_dao.get_all_products_for_admin() or []

        fieldnames = [
            "product_id",
            "product_name",
            "description",
            "price",
            "stock_quantity",
            "category_id",
            "is_active"
        ]

        with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for p in products:
                writer.writerow({
                    "product_id": p.get("product_id"),
                    "product_name": p.get("product_name"),
                    "description": p.get("description", ""),
                    "price": p.get("price"),
                    "stock_quantity": p.get("stock_quantity"),
                    "category_id": p.get("category_id"),
                    "is_active": 1 if p.get("is_active") else 0
                })

        self.logger.info(
            "Product catalog exported to CSV | file=%s | record_count=%s",
            file_path,
            len(products)
        )

        return {
            "file_path": file_path,
            "filename": filename,
            "record_count": len(products)
        }

    def export_orders_to_csv(self, user_id=None, output_dir="backups"):
        """
        Exports orders to a timestamped CSV file (filtered by user_id if provided, or all user orders).
        """
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = f"_user_{user_id}" if user_id else "_all"
        filename = f"orders_export_{timestamp}{suffix}.csv"
        file_path = os.path.join(output_dir, filename)

        if user_id:
            orders = self.order_dao.get_orders_by_user(user_id) or []
        else:
            # If no user_id, export all orders by passing user_id or querying orders
            orders = self.order_dao.get_orders_by_user(user_id) or []

        fieldnames = [
            "order_id",
            "user_id",
            "total_amount",
            "status",
            "created_at",
            "updated_at"
        ]

        with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for o in orders:
                writer.writerow({
                    "order_id": o.get("order_id"),
                    "user_id": o.get("user_id"),
                    "total_amount": o.get("total_amount"),
                    "status": o.get("status"),
                    "created_at": o.get("created_at"),
                    "updated_at": o.get("updated_at")
                })

        self.logger.info(
            "Orders exported to CSV | file=%s | record_count=%s",
            file_path,
            len(orders)
        )

        return {
            "file_path": file_path,
            "filename": filename,
            "record_count": len(orders)
        }

    def export_low_stock_report_to_csv(self, threshold=10, output_dir="backups"):
        """
        Generates and exports an inventory restock alert report for products with stock <= threshold.
        """
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"low_stock_report_{timestamp}.csv"
        file_path = os.path.join(output_dir, filename)

        all_products = self.product_dao.get_all_products_for_admin() or []
        low_stock_products = [
            p for p in all_products
            if p.get("stock_quantity", 0) <= threshold and p.get("is_active", True)
        ]

        fieldnames = [
            "product_id",
            "product_name",
            "stock_quantity",
            "price",
            "category_id",
            "restock_urgency"
        ]

        with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for p in low_stock_products:
                qty = p.get("stock_quantity", 0)
                urgency = "CRITICAL (Out of Stock)" if qty == 0 else ("HIGH" if qty <= 5 else "MEDIUM")
                writer.writerow({
                    "product_id": p.get("product_id"),
                    "product_name": p.get("product_name"),
                    "stock_quantity": qty,
                    "price": p.get("price"),
                    "category_id": p.get("category_id"),
                    "restock_urgency": urgency
                })

        self.logger.info(
            "Low stock report exported to CSV | file=%s | count=%s | threshold=%s",
            file_path,
            len(low_stock_products),
            threshold
        )

        return {
            "file_path": file_path,
            "filename": filename,
            "record_count": len(low_stock_products),
            "threshold": threshold
        }
