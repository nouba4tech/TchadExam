from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.core.models import TimeStampedModel
from .managers import AccountManager


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Élève"
        TRAINER = "trainer", "Formateur"
        ADMIN = "admin", "Administrateur"

    role = models.CharField("rôle", max_length=20, choices=Role.choices, default=Role.STUDENT)
    email = models.EmailField("adresse e-mail", unique=True)
    objects = AccountManager()

    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.get_full_name() or self.username


class Profile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField("téléphone", max_length=30, blank=True)
    avatar = models.ImageField("photo", upload_to="profiles/", blank=True)
    bio = models.TextField("biographie", blank=True)

    def __str__(self):
        return f"Profil de {self.user}"
