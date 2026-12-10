"""URL routes for the samples pages."""

from django.urls import path

from demo.samples import views

urlpatterns = [
    path("samples/", views.SampleTableView.as_view(), name="samples"),
    path("samples/<int:pk>/", views.SampleDetailView.as_view(), name="sample-detail"),
    path("columns/", views.ColumnsGalleryView.as_view(), name="columns-gallery"),
]
