"""App configuration for the samples catalogue."""

from django.apps import AppConfig


class SamplesConfig(AppConfig):
    """The research-sample catalogue the demo's column pages draw from."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "demo.samples"
    label = "samples"
    verbose_name = "Samples"
