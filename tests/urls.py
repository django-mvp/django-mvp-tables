"""The suite's urlconf: the demo project's routes plus any test-only route."""

from django.urls import path

from demo.urls import urlpatterns as demo_urlpatterns
from tests.table_component_views import PlacedTableView

urlpatterns = [
    *demo_urlpatterns,
    path("tests/placed-table/", PlacedTableView.as_view(), name="placed-table"),
]
