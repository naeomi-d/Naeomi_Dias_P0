from unittest.mock import MagicMock, patch
import bcrypt
import pytest

from app.services.auth_service import AuthService
from app.exceptions.auth_exceptions import (
    InvalidCredentialsError,
    DuplicateEmailError,
    InactiveUserError
)


# ============================================================
# REGISTRATION TESTS
# ============================================================

@patch("app.services.auth_service.UserDAO")
def test_register_success(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_user_by_email.return_value = None
    mock_dao.create_user.return_value = 10

    service = AuthService()
    user = service.register(
        name="Alice Smith",
        email="alice@example.com",
        password="securePassword123"
    )

    assert user.user_id == 10
    assert user.name == "Alice Smith"
    assert user.email == "alice@example.com"
    assert user.get_role() == "CUSTOMER"
    mock_dao.create_user.assert_called_once()


@patch("app.services.auth_service.UserDAO")
def test_register_empty_fields(mock_dao_class):
    service = AuthService()

    with pytest.raises(ValueError, match="Name cannot be empty"):
        service.register("", "alice@example.com", "pass")

    with pytest.raises(ValueError, match="Email cannot be empty"):
        service.register("Alice", "   ", "pass")

    with pytest.raises(ValueError, match="Password cannot be empty"):
        service.register("Alice", "alice@example.com", "")


@patch("app.services.auth_service.UserDAO")
def test_register_duplicate_email(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_user_by_email.return_value = {"user_id": 1, "email": "alice@example.com"}

    service = AuthService()
    with pytest.raises(DuplicateEmailError, match="An account with this email already exists"):
        service.register("Alice", "alice@example.com", "pass123")


# ============================================================
# LOGIN TESTS
# ============================================================

@patch("app.services.auth_service.UserDAO")
def test_login_customer_success(mock_dao_class):
    mock_dao = mock_dao_class.return_value

    password = "customerPassword123"
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    mock_dao.get_user_by_email.return_value = {
        "user_id": 1,
        "name": "Customer User",
        "email": "customer@example.com",
        "password_hash": password_hash,
        "role": "CUSTOMER",
        "is_active": True
    }

    service = AuthService()
    user = service.login("customer@example.com", password)

    assert user is not None
    assert user.user_id == 1
    assert user.get_role() == "CUSTOMER"
    assert user.can_manage_products() is False


@patch("app.services.auth_service.UserDAO")
def test_login_admin_success(mock_dao_class):
    mock_dao = mock_dao_class.return_value

    password = "adminPassword123"
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    mock_dao.get_user_by_email.return_value = {
        "user_id": 2,
        "name": "Admin User",
        "email": "admin@example.com",
        "password_hash": password_hash,
        "role": "ADMIN",
        "is_active": True
    }

    service = AuthService()
    user = service.login("admin@example.com", password)

    assert user is not None
    assert user.user_id == 2
    assert user.get_role() == "ADMIN"
    assert user.can_manage_products() is True


@patch("app.services.auth_service.UserDAO")
def test_login_invalid_password(mock_dao_class):
    mock_dao = mock_dao_class.return_value

    password_hash = bcrypt.hashpw("realPassword".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    mock_dao.get_user_by_email.return_value = {
        "user_id": 1,
        "name": "User",
        "email": "user@example.com",
        "password_hash": password_hash,
        "role": "CUSTOMER",
        "is_active": True
    }

    service = AuthService()
    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        service.login("user@example.com", "wrongPassword")


@patch("app.services.auth_service.UserDAO")
def test_login_user_not_found(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_user_by_email.return_value = None

    service = AuthService()
    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        service.login("nonexistent@example.com", "anyPassword")


@patch("app.services.auth_service.UserDAO")
def test_login_inactive_user(mock_dao_class):
    mock_dao = mock_dao_class.return_value

    password = "password123"
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    mock_dao.get_user_by_email.return_value = {
        "user_id": 3,
        "name": "Banned User",
        "email": "banned@example.com",
        "password_hash": password_hash,
        "role": "CUSTOMER",
        "is_active": False
    }

    service = AuthService()
    with pytest.raises(InactiveUserError, match="This account is inactive"):
        service.login("banned@example.com", password)
