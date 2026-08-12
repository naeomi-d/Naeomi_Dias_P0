from getpass import getpass
from app.services.auth_service import AuthService
from app.exceptions.auth_exceptions import (
    InvalidCredentialsError,
    DuplicateEmailError,
    InactiveUserError
)


class AuthController:

    def __init__(self):
        self.auth_service = AuthService()

    def register(self):

        print("\n---------- REGISTER ----------")

        name = input("Enter name: ")
        email = input("Enter email: ")
        password = getpass("Enter password: ")

        try:
            user = self.auth_service.register(
                name,
                email,
                password
            )

            print("\nRegistration successful!")
            print("Welcome,", user.name)
            print("Account type:", user.get_role())

        except DuplicateEmailError as e:
            print("\nRegistration failed:", e)

        except ValueError as e:
            print("\nInvalid input:", e)

    def login(self):

        print("\n----------LOGIN ----------")

        email = input("Enter email: ")
        password = getpass("Enter password: ")

        try:
            user = self.auth_service.login(
                email,
                password
            )

            print("\nLogin successful!")
            print("Welcome,", user.name)
            print("Role:", user.get_role())

            return user

        except InvalidCredentialsError as e:
            print("\nLogin failed:", e)

        except InactiveUserError as e:
            print("\nLogin failed:", e)

        return None