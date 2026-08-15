from app.controllers.auth_controller import AuthController
from app.controllers.product_controller import ProductController
from app.controllers.category_controller import CategoryController
from app.controllers.cart_controller import CartController
from app.controllers.order_controller import OrderController
class EcommerceApplication:

    def __init__(self):
        self.auth_controller = AuthController()
        self.product_controller = ProductController()
        self.category_controller = CategoryController()
        self.cart_controller = CartController()
        self.order_controller = OrderController()
        self.current_user = None

    def run(self):

        while True:

            if self.current_user is None:
                self.show_main_menu()

            else:
                self.show_role_menu()

    def show_main_menu(self):

        print("\n~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("     E-COMMERCE APPLICATION")
        print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            self.auth_controller.register()

        elif choice == "2":
            user = self.auth_controller.login()

            if user:
                self.current_user = user

                print("\nLogin successful.")
                print(f"Welcome, {user.name}!")
                print(f"Role: {user.get_role()}")

        elif choice == "3":
            print("\nThank you for using the E-Commerce Application!")
            exit()

        else:
            print("\nInvalid choice. Please select 1, 2, or 3.")

    def show_role_menu(self):

        if self.current_user.get_role() == "ADMIN":
            self.show_admin_menu()

        else:
            self.show_customer_menu()

    def show_admin_menu(self):

        print("\n~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("          ADMIN MENU")
        print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print(f"Welcome, {self.current_user.name}!")
        print("1. View All Products")
        print("2. Add Product")
        print("3. View Product Details")
        print("4. Update Product")
        print("5. Deactivate Product")
        print("6. Reactivate Product")
        print("7. Manage Categories")
        print("8. Bulk Import Products (CSV)")
        print("9. Data Backup & Export Reports (CSV)")
        print("10. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            self.product_controller.get_all_products_for_admin()

        elif choice == "2":
            self.product_controller.add_product()

        elif choice == "3":
            self.product_controller.get_product_by_id()

        elif choice == "4":
            self.product_controller.update_product()

        elif choice == "5":
            self.product_controller.deactivate_product()

        elif choice == "6":
            self.product_controller.reactivate_product()

        elif choice == "7":
            self.category_controller.manage_categories()

        elif choice == "8":
            self.product_controller.bulk_import_products()

        elif choice == "9":
            self.product_controller.export_data_menu()

        elif choice == "10":
            self.logout()

        else:
            print("\nInvalid choice. Please select 1-10.")

    def show_customer_menu(self):

        print("\n~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("        CUSTOMER MENU")
        print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("1. View Products")
        print("2. View Product Details")
        print("3. Add Product to Cart")
        print("4. View Cart")
        print("5. Update Cart Quantity")
        print("6. Remove Product from Cart")
        print("7. Clear Cart")
        print("8. Place Order")
        print("9. View My Orders")
        print("10. View Order Details")
        print("11. Generate / Download Tax Invoice (Receipt)")
        print("12. Cancel Order")
        print("13. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            self.product_controller.get_all_products()

        elif choice == "2":
            self.product_controller.get_product_by_id()

        elif choice == "3":
            self.cart_controller.add_to_cart(
                self.current_user.user_id
            )

        elif choice == "4":
            self.cart_controller.view_cart(
                self.current_user.user_id
            )

        elif choice == "5":
            self.cart_controller.update_quantity(
                self.current_user.user_id
            )

        elif choice == "6":
            self.cart_controller.remove_from_cart(
                self.current_user.user_id
            )

        elif choice == "7":
            self.cart_controller.clear_cart(
                self.current_user.user_id
            )

        elif choice == "8":
            self.order_controller.place_order(self.current_user.user_id)

        elif choice == "9":
            self.order_controller.view_my_orders(
                self.current_user.user_id
            )

        elif choice == "10":
            self.order_controller.view_order_details(
                self.current_user.user_id
            )

        elif choice == "11":
            self.order_controller.download_invoice(
                self.current_user.user_id
            )

        elif choice == "12":
            self.order_controller.cancel_order(
                self.current_user.user_id
            )

        elif choice == "13":
            self.current_user = None
            print("Logged out successfully.")

        else:
            print("\nInvalid choice. Please select 1-13.")

    def logout(self):

        print(f"\nGoodbye, {self.current_user.name}!")

        self.current_user = None

        print("You have been logged out.")


def main():

    application = EcommerceApplication()
    application.run()


if __name__ == "__main__":
    main()