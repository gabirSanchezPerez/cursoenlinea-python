from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from .managers import UserManager


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", _("Administrador")
        TEACHER = "TEACHER", _("Docente")
        STUDENT = "STUDENT", _("Estudiante")

    role = models.CharField(
        _("rol"), max_length=7, choices=Role.choices, db_collation="utf8mb4_bin"
    )
    objects = UserManager()

    class Meta(AbstractUser.Meta):
        constraints = [
            models.CheckConstraint(
                condition=models.Q(role__in=("ADMIN", "TEACHER", "STUDENT")),
                name="accounts_user_valid_role",
            ),
        ]
        indexes = [
            models.Index(
                fields=["role", "is_active", "id"], name="accounts_user_role_active_idx"
            ),
        ]
