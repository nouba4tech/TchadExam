from django.contrib.auth.models import UserManager


class AccountManager(UserManager):
    def _create_user(self, username, email, password, **extra_fields):
        if not email:
            raise ValueError("Une adresse e-mail est obligatoire.")
        return super()._create_user(username, email, password, **extra_fields)
