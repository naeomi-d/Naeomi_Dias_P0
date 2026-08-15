import csv
import os
from app.models.product import Product
from app.dao.product_dao import ProductDAO
from app.dao.category_dao import CategoryDAO
from app.utils.logger import get_logger


class ProductImportService:

    REQUIRED_HEADERS = {
        "product_name",
        "description",
        "price",
        "stock_quantity",
        "category_id"
    }

    def __init__(self, product_dao=None, category_dao=None):
        self.product_dao = product_dao or ProductDAO()
        self.category_dao = category_dao or CategoryDAO()
        self.logger = get_logger("ProductImportService")

    def import_products_from_csv(self, file_path):
        """
        Parses a CSV file and imports valid products into the database.
        Performs comprehensive per-row validation and returns a structured summary.
        """
        if not file_path or not isinstance(file_path, str):
            raise ValueError("File path must be a non-empty string")

        file_path = file_path.strip()

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"CSV file not found at '{file_path}'")

        if not os.path.isfile(file_path):
            raise ValueError(f"Path '{file_path}' is not a valid file")

        summary = {
            "total_rows": 0,
            "success_count": 0,
            "failed_count": 0,
            "imported_products": [],
            "failed_rows": []
        }

        with open(file_path, mode="r", encoding="utf-8-sig") as csv_file:
            # Check for empty file
            first_line = csv_file.readline()
            if not first_line.strip():
                raise ValueError("The provided CSV file is empty")

            csv_file.seek(0)
            reader = csv.DictReader(csv_file)

            # Validate headers
            if not reader.fieldnames:
                raise ValueError("CSV file is missing a header row")

            cleaned_fieldnames = {col.strip().lower() for col in reader.fieldnames if col}
            missing_headers = self.REQUIRED_HEADERS - cleaned_fieldnames

            if missing_headers:
                raise ValueError(
                    f"Missing required CSV columns: {', '.join(sorted(missing_headers))}"
                )

            # Cache existing active categories to minimize DB round-trips
            active_categories = self.category_dao.get_all_categories() or []
            valid_category_ids = {cat["category_id"] for cat in active_categories}

            seen_product_names_in_csv = set()

            for row_index, raw_row in enumerate(reader, start=2):
                summary["total_rows"] += 1
                # Normalize keys by trimming and lowercasing
                row = {k.strip().lower(): (v.strip() if v else "") for k, v in raw_row.items() if k}

                validation_error = self._validate_row(
                    row,
                    valid_category_ids,
                    seen_product_names_in_csv
                )

                if validation_error:
                    summary["failed_count"] += 1
                    summary["failed_rows"].append({
                        "row_number": row_index,
                        "product_name": row.get("product_name", "<Unknown>"),
                        "error": validation_error
                    })
                    continue

                try:
                    product = Product(
                        category_id=int(row["category_id"]),
                        product_name=row["product_name"],
                        description=row.get("description", ""),
                        price=float(row["price"]),
                        stock_quantity=int(row["stock_quantity"])
                    )

                    product_id = self.product_dao.add_product(product)

                    if product_id is None:
                        summary["failed_count"] += 1
                        summary["failed_rows"].append({
                            "row_number": row_index,
                            "product_name": row["product_name"],
                            "error": "Database insert failed"
                        })
                        continue

                    summary["success_count"] += 1
                    summary["imported_products"].append({
                        "product_id": product_id,
                        "product_name": product.product_name,
                        "price": product.price,
                        "stock_quantity": product.stock_quantity,
                        "category_id": product.category_id
                    })
                    seen_product_names_in_csv.add(row["product_name"].lower())

                except Exception as e:
                    summary["failed_count"] += 1
                    summary["failed_rows"].append({
                        "row_number": row_index,
                        "product_name": row.get("product_name", "<Unknown>"),
                        "error": str(e)
                    })

        self.logger.info(
            "CSV bulk import finished | file=%s | total=%s | success=%s | failed=%s",
            file_path,
            summary["total_rows"],
            summary["success_count"],
            summary["failed_count"]
        )

        return summary

    def _validate_row(self, row, valid_category_ids, seen_product_names):
        """
        Validates a single parsed row dictionary. Returns error message string if invalid, or None if valid.
        """
        product_name = row.get("product_name", "")
        if not product_name:
            return "Product name cannot be empty"

        if len(product_name) > 150:
            return "Product name exceeds maximum length of 150 characters"

        if product_name.lower() in seen_product_names:
            return f"Duplicate product name '{product_name}' within this CSV file"

        # Price validation
        raw_price = row.get("price", "")
        if not raw_price:
            return "Price cannot be empty"
        try:
            price = float(raw_price)
            if price <= 0:
                return f"Price must be greater than zero (got {raw_price})"
        except ValueError:
            return f"Invalid numeric price format '{raw_price}'"

        # Stock quantity validation
        raw_stock = row.get("stock_quantity", "")
        if not raw_stock:
            return "Stock quantity cannot be empty"
        try:
            stock = int(raw_stock)
            if stock < 0:
                return f"Stock quantity cannot be negative (got {raw_stock})"
        except ValueError:
            return f"Invalid numeric stock format '{raw_stock}'"

        # Category ID validation
        raw_category_id = row.get("category_id", "")
        if not raw_category_id:
            return "Category ID cannot be empty"
        try:
            category_id = int(raw_category_id)
            if category_id not in valid_category_ids:
                return f"Category ID '{category_id}' does not exist or is inactive"
        except ValueError:
            return f"Invalid numeric category ID format '{raw_category_id}'"

        return None
