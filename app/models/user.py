class User:

    def __init__(self,user_id,name,email,
        password_hash,role,is_active=True):
        self.user_id = user_id
        self.name = name
        self.email = email
        self._password_hash = password_hash
        self.role = role
        self.is_active = is_active

    @property
    def password_hash(self):
        return self._password_hash

    def get_role(self):
        return self.role


class Customer(User):

    def get_role(self):
        return "CUSTOMER"

    def can_manage_products(self):
        return False


class Admin(User):

    def get_role(self):
        return "ADMIN"

    def can_manage_products(self):
        return True