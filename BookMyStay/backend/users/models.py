from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        GUEST = 'guest', 'Guest'
        HOST = 'host', 'Host'
        ADMIN = 'admin', 'Admin'

    last_booking_number = models.PositiveIntegerField(default=0, editable=False)
    email = models.EmailField(unique=True)
    user_type = models.CharField(max_length=10, choices=Role.choices, default=Role.GUEST)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.user_type = self.Role.ADMIN
        super().save(*args, **kwargs)
