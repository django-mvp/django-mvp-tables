"""URL routes for the demo project."""

from django.urls import include, path
from mvp.mounted import mount

from demo import views
from demo.mounted import docs

urlpatterns = [
    path("django-tables2/", views.DataTablesView.as_view(), name="djangotables2"),
    path(
        "django-tables2/custom-toolbar/",
        views.CustomToolbarTableView.as_view(),
        name="table-custom-toolbar",
    ),
    path("django-tables2/none/", views.EmptyTableView.as_view(), name="table-none"),
    path("django-tables2/bare/", views.BareTableView.as_view(), name="table-bare"),
    path(
        "django-tables2/column-behaviour/",
        views.ColumnBehaviourTableView.as_view(),
        name="table-column-behaviour",
    ),
    path("django-tables2/fill/", views.FillTableView.as_view(), name="table-fill"),
    path(
        "django-tables2/anywhere/",
        views.EmbeddedTablesView.as_view(),
        name="table-anywhere",
    ),
    path("products/create/", views.ProductCreateView.as_view(), name="product-create"),
    path(
        "products/<int:pk>/edit/",
        views.ProductUpdateView.as_view(),
        name="product-update",
    ),
    # django-mvp's Account Center, with a development sign-in and sign-out
    # until an account app such as allauth is installed.
    path("", include("mvp.urls")),
    # The endpoint an open page holds to hear that something on disk changed.
    path("__reload__/", include("django_browser_reload.urls")),
    # The documentation, written in Markdown under demo/docs. It is the site's
    # main app, so its contents are the sidebar on every page. Mounted last: the
    # app answers every address nothing above it claims.
    mount("", docs, main=True),
]
