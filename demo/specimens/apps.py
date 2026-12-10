"""PROTOTYPE: a research-sample catalogue to show the icon and badge columns on."""

from django.apps import AppConfig


class SpecimensConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "demo.specimens"
    label = "specimens"
    verbose_name = "Samples (columns prototype)"

    def ready(self):
        from demo.specimens import menus  # noqa: F401
