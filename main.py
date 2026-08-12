from app.controllers.auth_controller import AuthController


def main():

    auth_controller = AuthController()

    while True:

        print("\n~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("     E-COMMERCE APPLICATION")
        print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            auth_controller.register()

        elif choice == "2":
            user = auth_controller.login()

            if user:
                print("\nLogged-in user:")
                print("Name:", user.name)
                print("Role:", user.get_role())

        elif choice == "3":
            print("\nThank you for using the E-Commerce Application!")
            break

        else:
            print("\nInvalid choice. Please select 1, 2, or 3.")


if __name__ == "__main__":
    main()