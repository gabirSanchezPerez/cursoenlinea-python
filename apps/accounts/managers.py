from django.contrib.auth.models import UserManager as DjangoUserManager


class UserManager(DjangoUserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        self._set_admin_role(extra_fields)
        return super().create_superuser(username, email, password, **extra_fields)

    async def acreate_superuser(
        self, username, email=None, password=None, **extra_fields
    ):
        self._set_admin_role(extra_fields)
        return await super().acreate_superuser(
            username, email, password, **extra_fields
        )

    @staticmethod
    def _set_admin_role(fields):
        if fields.setdefault("role", "ADMIN") != "ADMIN":
            raise ValueError("Superuser must have role=ADMIN.")
