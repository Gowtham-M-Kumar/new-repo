from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    APP_CHOICES = (
        ('akgt', 'AKGT'),
        ('akwgt', 'AKWGT'),
    )

    app_access = models.CharField(
        max_length=20,
        choices=APP_CHOICES,
        blank=True,
        null=True,
        help_text="App user can access (ignored for superuser)"
    )

    def __str__(self):
        return self.username