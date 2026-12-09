"""A page that filters, with the table component placed in its list region."""

import django_filters
from mvp.filters import SearchFilter

from demo.models import Product
from demo.tables import ProductTable
from mvp_tables.views import MVPTableView


class ProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name"])
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES)
    is_featured = django_filters.BooleanFilter()

    class Meta:
        model = Product
        fields: list[str] = []


class PlacedTableView(MVPTableView):
    """A table view whose template places the component with bare parts."""

    template_name = "tests/table_component_page.html"
    model = Product
    table_class = ProductTable
    paginate_by = 5
    filterset_class = ProductFilter
    toolbar_filters = ["q"]
