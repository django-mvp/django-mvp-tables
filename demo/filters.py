"""The filterset the demo's table pages narrow their rows with."""

import django_filters
from mvp.filters import SearchFilter, SortFilter
from mvp_forms.widgets import TomSelect, TomSelectMultiple

from demo.models import Category, Product


class ProductFilter(django_filters.FilterSet):
    """Every way the product table can be narrowed.

    It carries a sort as well, as a list page's filterset would. A table page
    drops it, because the table's column headings sort the rows.
    """

    q = SearchFilter(fields=["name", "description", "category__name"])
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES, label="Status")
    category = django_filters.ModelMultipleChoiceFilter(
        queryset=Category.objects.order_by("name"),
        label="Category",
        widget=TomSelectMultiple(counted=True, none_text="Category"),
    )
    is_featured = django_filters.BooleanFilter(label="Featured only")
    priority = django_filters.ChoiceFilter(
        choices=Product.PRIORITY_CHOICES,
        label="Priority",
        widget=TomSelect(placeholder="Any priority", clear_button=True),
    )
    price = django_filters.RangeFilter(label="Price")
    stock = django_filters.RangeFilter(label="Stock")
    release_date = django_filters.DateFromToRangeFilter(label="Release date")
    is_available = django_filters.BooleanFilter(label="Available")
    o = SortFilter(
        options=[
            ("name", "Name (A–Z)", ["name", "pk"]),  # noqa: RUF001
            ("-name", "Name (Z–A)", ["-name", "-pk"]),  # noqa: RUF001
            ("price", "Price, lowest first", ["price", "pk"]),
            ("-price", "Price, highest first", ["-price", "-pk"]),
        ]
    )

    class Meta:
        model = Product
        fields: list[str] = []
