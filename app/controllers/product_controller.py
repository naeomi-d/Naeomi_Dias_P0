from app.services.product_service import ProductService
from app.services.product_import_service import ProductImportService
from app.services.data_export_service import DataExportService
from app.models.product import Product
from app.exceptions.product_exceptions import ProductValidationError


class ProductController:

    def __init__(self):
        self.product_service = ProductService()
        self.product_import_service = ProductImportService()
        self.data_export_service = DataExportService()

    def add_product(self):

        print("\n--- Add Product ---")

        product_name = input("Enter product name: ").strip()

        description = input("Enter description: ").strip()

        try:
            price = float(input("Enter price: "))
            stock_quantity = int(input("Enter stock quantity: "))
            category_id = int(input("Enter category ID: "))

            product = Product(
                category_id=category_id,
                product_name=product_name,
                description=description,
                price=price,
                stock_quantity=stock_quantity
            )

            product_id = self.product_service.add_product(product)

            print(
                f"Product added successfully. "
                f"Product ID: {product_id}"
            )

        except ValueError:
            print("Invalid input. Please enter valid numbers.")

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def get_all_products(self):
        self.browse_products(is_admin=False)

    def get_all_products_for_admin(self):
        self.browse_products(is_admin=True)

    def browse_products(self, is_admin=False):
        """
        Interactive console pagination, search, and category/price filtering browser.
        """
        page = 1
        page_size = 5
        keyword = None
        category_id = None
        min_price = None
        max_price = None

        while True:
            try:
                result = self.product_service.search_and_filter(
                    keyword=keyword,
                    category_id=category_id,
                    min_price=min_price,
                    max_price=max_price,
                    page=page,
                    page_size=page_size,
                    is_admin=is_admin
                )
            except ProductValidationError as e:
                print(f"\nFilter error: {e}")
                # Reset invalid filters
                keyword, category_id, min_price, max_price = None, None, None, None
                page = 1
                continue

            products = result["products"]
            total_count = result["total_count"]
            total_pages = result["total_pages"]
            current_page = result["page"]

            start_index = (current_page - 1) * page_size + 1 if total_count > 0 else 0
            end_index = min(current_page * page_size, total_count)

            filter_desc = []
            if keyword:
                filter_desc.append(f"Keyword: '{keyword}'")
            if category_id:
                filter_desc.append(f"Category ID: {category_id}")
            if min_price is not None:
                filter_desc.append(f"Min: ₹{min_price}")
            if max_price is not None:
                filter_desc.append(f"Max: ₹{max_price}")
            filter_str = " | ".join(filter_desc) if filter_desc else "None (All products)"

            print("\n" + "=" * 76)
            title = "ADMIN PRODUCT MANAGEMENT BROWSER" if is_admin else "PRODUCT CATALOG BROWSER"
            print(f"                     {title}")
            print("=" * 76)
            print(f"Active Filters : {filter_str}")
            print(f"Showing Items  : {start_index}–{end_index} of {total_count} (Page {current_page} of {total_pages})")
            print("-" * 76)

            if not products:
                print("No products matched your criteria.")
            else:
                if is_admin:
                    header = f"{'ID':<5} | {'Name':<24} | {'Price (₹)':<10} | {'Stock':<6} | {'Status':<8} | {'Category'}"
                    print(header)
                    print("-" * 76)
                    for p in products:
                        status = "ACTIVE" if p["is_active"] else "INACTIVE"
                        cat_name = p.get("category_name") or f"Cat #{p['category_id']}"
                        p_name = p["product_name"][:22] + ".." if len(p["product_name"]) > 24 else p["product_name"]
                        print(
                            f"{p['product_id']:<5} | {p_name:<24} | ₹{p['price']:<9.2f} | {p['stock_quantity']:<6} | {status:<8} | {cat_name}"
                        )
                else:
                    header = f"{'ID':<5} | {'Name':<28} | {'Price (₹)':<10} | {'Stock':<6} | {'Category'}"
                    print(header)
                    print("-" * 76)
                    for p in products:
                        cat_name = p.get("category_name") or f"Cat #{p['category_id']}"
                        p_name = p["product_name"][:26] + ".." if len(p["product_name"]) > 28 else p["product_name"]
                        print(
                            f"{p['product_id']:<5} | {p_name:<28} | ₹{p['price']:<9.2f} | {p['stock_quantity']:<6} | {cat_name}"
                        )

            print("-" * 76)
            print("[N] Next Page  |  [P] Previous Page  |  [F] Search/Filter  |  [C] Clear Filters  |  [Q] Exit")
            choice = input("Enter option: ").strip().lower()

            if choice == "n":
                if current_page < total_pages:
                    page += 1
                else:
                    print("\n>> You are already on the last page.")
            elif choice == "p":
                if current_page > 1:
                    page -= 1
                else:
                    print("\n>> You are already on the first page.")
            elif choice == "f":
                print("\n--- Search & Filter Options ---")
                kw_input = input(f"Search keyword [{keyword or 'None'}]: ").strip()
                if kw_input:
                    keyword = kw_input

                cat_input = input(f"Category ID [{category_id or 'All'}]: ").strip()
                if cat_input:
                    try:
                        category_id = int(cat_input)
                    except ValueError:
                        print("Invalid category ID; keeping previous value.")

                min_input = input(f"Minimum price [{min_price or 'None'}]: ").strip()
                if min_input:
                    try:
                        min_price = float(min_input)
                    except ValueError:
                        print("Invalid minimum price; keeping previous value.")

                max_input = input(f"Maximum price [{max_price or 'None'}]: ").strip()
                if max_input:
                    try:
                        max_price = float(max_input)
                    except ValueError:
                        print("Invalid maximum price; keeping previous value.")

                page = 1
            elif choice == "c":
                keyword = None
                category_id = None
                min_price = None
                max_price = None
                page = 1
                print("\n>> All filters cleared.")
            elif choice == "q":
                break
            else:
                print("\n>> Invalid option. Please select N, P, F, C, or Q.")

    def get_product_by_id(self):

        print("\n--- Product Details ---")

        try:
            product_id = int(input("Enter product ID: "))

            product = self.product_service.get_product_by_id(product_id)

            print(f"\nProduct ID: {product.product_id}")
            print(f"Name: {product.product_name}")
            print(f"Description: {product.description}")
            print(f"Price: ₹{product.price}")
            print(f"Stock: {product.stock_quantity}")
            print(f"Category ID: {product.category_id}")

        except ValueError:
            print("Invalid product ID. Please enter a number.")

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def update_product(self):

        print("\n--- Update Product ---")

        try:
            product_id = int(input("Enter product ID: "))

            existing_product = self.product_service.get_product_by_id(
                product_id
            )

            print("\nCurrent product details:")
            print(f"Name: {existing_product.product_name}")
            print(f"Description: {existing_product.description}")
            print(f"Price: ₹{existing_product.price}")
            print(f"Stock: {existing_product.stock_quantity}")
            print(f"Category ID: {existing_product.category_id}")

            # Product name
            update_name = input(
                "\nUpdate product name? (y/n): "
            ).strip().lower()

            if update_name == "y":
                product_name = input(
                    "Enter new product name: "
                ).strip()
            else:
                product_name = existing_product.product_name

            # Description
            update_description = input(
                "Update description? (y/n): "
            ).strip().lower()

            if update_description == "y":
                description = input(
                    "Enter new description: "
                ).strip()
            else:
                description = existing_product.description

            # Price
            update_price = input(
                "Update price? (y/n): "
            ).strip().lower()

            if update_price == "y":
                price = float(
                    input("Enter new price: ")
                )
            else:
                price = float(existing_product.price)

            # Stock
            update_stock = input(
                "Update stock quantity? (y/n): "
            ).strip().lower()

            if update_stock == "y":
                stock_quantity = int(
                    input("Enter new stock quantity: ")
                )
            else:
                stock_quantity = existing_product.stock_quantity

            # Category
            update_category = input(
                "Update category? (y/n): "
            ).strip().lower()

            if update_category == "y":
                category_id = int(
                    input("Enter new category ID: ")
                )
            else:
                category_id = existing_product.category_id

            product = Product(
                category_id=category_id,
                product_name=product_name,
                description=description,
                price=price,
                stock_quantity=stock_quantity,
                product_id=product_id
            )

            self.product_service.update_product(product)

            print("\nProduct updated successfully.")

        except ValueError:
            print(
                "Invalid input. Please enter valid values."
            )

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def deactivate_product(self):

        print("\n--- Deactivate Product ---")

        try:
            product_id = int(input("Enter product ID: "))

            self.product_service.deactivate_product(product_id)

            print("Product deactivated successfully.")

        except ValueError:
            print("Invalid product ID. Please enter a number.")

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def reactivate_product(self):

        print("\n--- Reactivate Product ---")

        try:
            product_id = int(
                input("Enter product ID: ")
            )

            self.product_service.reactivate_product(
                product_id
            )

            print("Product reactivated successfully.")

        except ValueError:
            print(
                "Invalid product ID. "
                "Please enter a number."
            )

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def bulk_import_products(self):

        print("\n==============================================")
        print("          CSV BULK PRODUCT IMPORT")
        print("==============================================")

        file_path = input("Enter CSV file path : ").strip()
        if not file_path:
            file_path = "sample_products.csv"

        try:
            summary = self.product_import_service.import_products_from_csv(file_path)

            print("\n==============================================")
            print("           BULK IMPORT SUMMARY REPORT")
            print("==============================================")
            print(f"Total Rows Processed : {summary['total_rows']}")
            print(f"Successfully Imported: {summary['success_count']}")
            print(f"Failed Rows          : {summary['failed_count']}")
            print("----------------------------------------------")

            if summary["imported_products"]:
                print("Imported Products:")
                for prod in summary["imported_products"]:
                    print(
                        f"  [ID: {prod['product_id']}] {prod['product_name']} "
                        f"| ₹{prod['price']} | Stock: {prod['stock_quantity']} "
                        f"| Category ID: {prod['category_id']}"
                    )

            if summary["failed_rows"]:
                print("\nFailed Rows Breakdown:")
                for fail in summary["failed_rows"]:
                    print(
                        f"  - Row {fail['row_number']}: {fail['error']} "
                        f"(Product: '{fail['product_name']}')"
                    )

            print("==============================================")

        except (FileNotFoundError, ValueError) as e:
            print(f"\nImport Error: {e}")
        except Exception as e:
            print(f"\nUnexpected error during import: {e}")

    def export_data_menu(self):

        while True:
            print("\n==============================================")
            print("        DATA BACKUP & EXPORT REPORTS")
            print("==============================================")
            print("1. Export Product Catalog Backup (CSV)")
            print("2. Export Low-Stock Inventory Report (CSV)")
            print("3. Back to Admin Menu")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                try:
                    res = self.data_export_service.export_products_to_csv()
                    print(f"\n>> Product catalog backup created successfully!")
                    print(f"   Saved to : {res['file_path']}")
                    print(f"   Records  : {res['record_count']}")
                except Exception as e:
                    print(f"\nExport Error: {e}")

            elif choice == "2":
                try:
                    th_input = input("Enter low-stock threshold (default: 10): ").strip()
                    threshold = int(th_input) if th_input else 10
                    res = self.data_export_service.export_low_stock_report_to_csv(threshold=threshold)
                    print(f"\n>> Low-stock inventory report generated successfully!")
                    print(f"   Saved to : {res['file_path']}")
                    print(f"   Items    : {res['record_count']} (with stock <= {threshold})")
                except ValueError:
                    print("Invalid threshold number. Please enter an integer.")
                except Exception as e:
                    print(f"\nExport Error: {e}")

            elif choice == "3":
                break
            else:
                print("Invalid choice. Please select 1, 2, or 3.")