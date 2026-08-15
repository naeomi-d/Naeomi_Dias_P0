from app.dao.category_dao import CategoryDAO
from app.models.category import Category
from app.exceptions.category_exceptions import CategoryValidationError


class CategoryService:

    def __init__(self):
        self.category_dao = CategoryDAO()

    def add_category(self, category):

        if not category.category_name.strip():
            raise CategoryValidationError(
                "Category name cannot be empty"
            )

        if len(category.category_name.strip()) > 100:
            raise CategoryValidationError(
                "Category name cannot exceed 100 characters"
            )

        if category.description and len(category.description) > 255:
            raise CategoryValidationError(
                "Category description cannot exceed 255 characters"
            )

        existing_categories = self.category_dao.get_all_categories()

        if existing_categories:
            for existing in existing_categories:
                if existing["category_name"].lower() == \
                        category.category_name.strip().lower():

                    raise CategoryValidationError(
                        "A category with this name already exists"
                    )

        category.category_name = category.category_name.strip()

        if category.description:
            category.description = category.description.strip()

        return self.category_dao.add_category(category)

    def get_all_categories(self):

        categories = self.category_dao.get_all_categories()

        if categories is None:
            return []

        return categories

    def get_category_by_id(self, category_id):

        if category_id <= 0:
            raise CategoryValidationError(
                "Invalid category ID"
            )

        category = self.category_dao.get_category_by_id(
            category_id
        )

        if category is None:
            raise CategoryValidationError(
                "Category not found"
            )

        return category

    def update_category(self, category):

        if category.category_id is None or category.category_id <= 0:
            raise CategoryValidationError(
                "Invalid category ID"
            )

        if not category.category_name.strip():
            raise CategoryValidationError(
                "Category name cannot be empty"
            )

        if len(category.category_name.strip()) > 100:
            raise CategoryValidationError(
                "Category name cannot exceed 100 characters"
            )

        if category.description and len(category.description) > 255:
            raise CategoryValidationError(
                "Category description cannot exceed 255 characters"
            )

        existing_category = self.category_dao.get_category_by_id(
            category.category_id
        )

        if existing_category is None:
            raise CategoryValidationError(
                "Category not found"
            )

        # Prevent duplicate category names
        categories = self.category_dao.get_all_categories()

        if categories:
            for existing in categories:
                if (
                    existing["category_id"] != category.category_id
                    and existing["category_name"].lower()
                    == category.category_name.strip().lower()
                ):
                    raise CategoryValidationError(
                        "A category with this name already exists"
                    )

        category.category_name = category.category_name.strip()

        if category.description:
            category.description = category.description.strip()

        updated = self.category_dao.update_category(category)

        if not updated:
            raise CategoryValidationError(
                "Category could not be updated"
            )

        return True

    def deactivate_category(self, category_id):

        if category_id <= 0:
            raise CategoryValidationError(
                "Invalid category ID"
            )

        existing_category = (
            self.category_dao.get_category_by_id_any_status(
                category_id
            )
        )

        if existing_category is None:
            raise CategoryValidationError(
                "Category not found"
            )

        if not existing_category["is_active"]:
            raise CategoryValidationError(
                "Category is already inactive"
            )

        deactivated = self.category_dao.deactivate_category(
            category_id
        )

        if not deactivated:
            raise CategoryValidationError(
                "Category could not be deactivated"
            )

        return True

    def reactivate_category(self, category_id):

        if category_id <= 0:
            raise CategoryValidationError(
                "Invalid category ID"
            )

        existing_category = (
            self.category_dao.get_category_by_id_any_status(
                category_id
            )
        )

        if existing_category is None:
            raise CategoryValidationError(
                "Category not found"
            )

        if existing_category["is_active"]:
            raise CategoryValidationError(
                "Category is already active"
            )

        reactivated = self.category_dao.reactivate_category(
            category_id
        )

        if not reactivated:
            raise CategoryValidationError(
                "Category could not be reactivated"
            )

        return True