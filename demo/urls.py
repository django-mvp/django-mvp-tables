"""URL routes for the demo project."""

from django.urls import include, path
from mvp.mounted import mount

from demo import views
from demo.mounted import docs

urlpatterns = [
    # The samples table, a sample's page and the page of column options.
    path("", include("demo.samples.urls")),
    path("table/", views.TableDemoView.as_view(), name="djangotables2"),
    path(
        "table/multiple/",
        views.MultipleTablesView.as_view(),
        name="table-multiple",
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
