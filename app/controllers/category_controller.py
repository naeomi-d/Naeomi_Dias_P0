from app.services.category_service import CategoryService
from app.models.category import Category
from app.exceptions.category_exceptions import CategoryValidationError


class CategoryController:

    def __init__(self):
        self.category_service = CategoryService()

    def manage_categories(self):

        while True:

            print("\n==============================")
            print("     CATEGORY MANAGEMENT")
            print("==============================")
            print("1. View Categories")
            print("2. Add Category")
            print("3. Update Category")
            print("4. Deactivate Category")
            print("5. Reactivate Category")
            print("6. Back")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.get_all_categories()

            elif choice == "2":
                self.add_category()

            elif choice == "3":
                self.update_category()

            elif choice == "4":
                self.deactivate_category()

            elif choice == "5":
                self.reactivate_category()

            elif choice == "6":
                break

            else:
                print("Invalid choice.")

    def get_all_categories(self):

        print("\n--- Categories ---")

        try:
            categories = self.category_service.get_all_categories()

            if not categories:
                print("No categories available.")
                return

            for category in categories:
                print(
                    f"ID: {category['category_id']} | "
                    f"Name: {category['category_name']} | "
                    f"Description: {category['description']}"
                )

        except CategoryValidationError as e:
            print(f"Category error: {e}")

    def add_category(self):

        print("\n--- Add Category ---")

        try:
            category_name = input(
                "Enter category name: "
            ).strip()

            description = input(
                "Enter description: "
            ).strip()

            category = Category(
                category_name=category_name,
                description=description
            )

            category_id = self.category_service.add_category(
                category
            )

            print(
                f"Category added successfully. "
                f"Category ID: {category_id}"
            )

        except CategoryValidationError as e:
            print(f"Category error: {e}")

    def update_category(self):

        print("\n--- Update Category ---")

        try:
            category_id = int(
                input("Enter category ID: ")
            )

            existing = self.category_service.get_category_by_id(
                category_id
            )

            print("\nCurrent category details:")
            print(f"Name: {existing['category_name']}")
            print(f"Description: {existing['description']}")

            print("\nPress Enter to keep the existing value.")

            new_name = input(
                f"New name [{existing['category_name']}]: "
            ).strip()

            new_description = input(
                f"New description [{existing['description']}]: "
            ).strip()

            if not new_name:
                new_name = existing["category_name"]

            if not new_description:
                new_description = existing["description"]

            category = Category(
                category_id=category_id,
                category_name=new_name,
                description=new_description
            )

            self.category_service.update_category(category)

            print("Category updated successfully.")

        except ValueError:
            print("Invalid category ID.")

        except CategoryValidationError as e:
            print(f"Category error: {e}")

    def deactivate_category(self):

        print("\n--- Deactivate Category ---")

        try:
            category_id = int(
                input("Enter category ID: ")
            )

            self.category_service.deactivate_category(
                category_id
            )

            print("Category deactivated successfully.")

        except ValueError:
            print("Invalid category ID.")

        except CategoryValidationError as e:
            print(f"Category error: {e}")

    def reactivate_category(self):

        print("\n--- Reactivate Category ---")

        try:
            category_id = int(
                input("Enter category ID: ")
            )

            self.category_service.reactivate_category(
                category_id
            )

            print("Category reactivated successfully.")

        except ValueError:
            print("Invalid category ID.")

        except CategoryValidationError as e:
            print(f"Category error: {e}")