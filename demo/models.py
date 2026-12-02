"""The demo project's user model."""

from django.contrib.auth.models import AbstractUser
from mvp.models import PreferencesMixin


class User(PreferencesMixin, AbstractUser):
    """The demo's user. django-mvp stores each person's display preferences on it."""
