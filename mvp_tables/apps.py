"""App configuration for django-mvp-tables."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class MvpTablesConfig(AppConfig):
    """What a project gets when it adds this package to INSTALLED_APPS.

    The label is set explicitly rather than left to Django's default, which is
    the last segment of the module path. Two installed apps whose paths end in
    the same word collide on that default, and the error names neither of them
    clearly.
    """

    name = "mvp_tables"
    label = "mvp_tables"
    verbose_name = _("Tables")
    tailwind_css = "tailwind/index.css"
    default_auto_field = "django.db.models.BigAutoField"
