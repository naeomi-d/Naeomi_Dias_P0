import bcrypt

from app.dao.user_dao import UserDAO
from app.models.user import Customer, Admin
from app.exceptions.auth_exceptions import (
    InvalidCredentialsError,
    DuplicateEmailError,
    InactiveUserError
)


class AuthService:

    def __init__(self):
        self.user_dao = UserDAO()

    def register(self, name, email, password):

        name = name.strip()
        email = email.strip().lower()

        if not name:
            raise ValueError("Name cannot be empty")

        if not email:
            raise ValueError("Email cannot be empty")

        if not password:
            raise ValueError("Password cannot be empty")

        existing_user = self.user_dao.get_user_by_email(email)

        if existing_user is not None:
            raise DuplicateEmailError(
                "An account with this email already exists"
            )

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        user = Customer(
            None,
            name,
            email,
            password_hash,
            "CUSTOMER"
        )

        user_id = self.user_dao.create_user(user)

        user.user_id = user_id

        return user

    def login(self, email, password):

        email = email.strip().lower()

        if not email or not password:
            raise InvalidCredentialsError(
                "Invalid email or password"
            )

        user_data = self.user_dao.get_user_by_email(email)

        if user_data is None:
            raise InvalidCredentialsError(
                "Invalid email or password"
            )

        if not user_data["is_active"]:
            raise InactiveUserError(
                "This account is inactive"
            )

        stored_hash = user_data["password_hash"]

        password_matches = bcrypt.checkpw(
            password.encode("utf-8"),
            stored_hash.encode("utf-8")
        )

        if not password_matches:
            raise InvalidCredentialsError(
                "Invalid email or password"
            )

        if user_data["role"] == "ADMIN":
            user = Admin(
                user_data["user_id"],
                user_data["name"],
                user_data["email"],
                user_data["password_hash"],
                user_data["role"],
                user_data["is_active"]
            )

        else:
            user = Customer(
                user_data["user_id"],
                user_data["name"],
                user_data["email"],
                user_data["password_hash"],
                user_data["role"],
                user_data["is_active"]
            )

        return user