"""The suite's urlconf: the demo project's routes plus any test-only route."""

from django.urls import path

from demo.urls import urlpatterns as demo_urlpatterns
from tests.table_component_views import PlacedTableView

# The demo mounts its documentation last, and that answers every address nothing
# above it claims, so the test-only route goes first.
urlpatterns = [
    path("tests/placed-table/", PlacedTableView.as_view(), name="placed-table"),
    *demo_urlpatterns,
]
