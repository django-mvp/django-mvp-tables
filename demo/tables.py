"""The demo's django-tables2 tables."""

import django_tables2 as tables
from django_tables2.utils import A  # alias for Accessor

from demo.models import Product


class ProductTable(tables.Table):
    """Every product, one column per field.

    Has a footer row and a pinned first column.
    """

    # A footer label, so the page shows the footer row pinned to the bottom of
    # the table area alongside the pinned heading.
    name = tables.LinkColumn("product-update", args=[A("pk")], footer="Total")

    price = tables.Column(attrs={"td": {"class": "text-end"}})
    stock = tables.Column(attrs={"td": {"class": "text-end"}})
    rating = tables.Column(attrs={"td": {"class": "text-end"}})
    status = tables.Column(attrs={"td": {"class": "text-center"}})
    priority = tables.Column(attrs={"td": {"class": "text-center"}})
    is_featured = tables.BooleanColumn(attrs={"td": {"class": "text-center"}})
    is_available = tables.BooleanColumn(attrs={"td": {"class": "text-center"}})
    short_description = tables.Column(verbose_name="Description")
    sku = tables.Column(verbose_name="SKU")

    class Meta:
        model = Product
        template_name = "django_tables2/bootstrap5-mvp.html"
        attrs = {"class": "table table-pin-rows table-pin-cols"}
        row_headers = ("name",)
        fields = (
            "name",
            "sku",
            "category",
            "short_description",
            "price",
            "stock",
            "rating",
            "status",
            "priority",
            "is_featured",
            "is_available",
            "tags",
            "barcode",
            "release_date",
            "created_at",
            "updated_at",
        )
        empty_text = (
            "No products yet. Run 'uv run python manage.py seed_demo' to add some."
        )
