"""The demo project's pages."""

# MVPTemplateView, not TemplateView: it supplies the page title, subtitle and
# breadcrumbs the application shell draws around the content.
from django_tables2 import RequestConfig
from mvp.views import MVPCreateView, MVPTemplateView, MVPUpdateView

from demo.filters import ProductFilter
from demo.forms import ProductForm
from demo.models import Product
from demo.tables import ColumnBehaviourTable, ProductTable
from mvp_tables.views import MVPTableView

#: The title layouts django-mvp ships, for ``?title_layout=``.
TITLE_LAYOUTS = ("default", "inline", "compact", "centred")


class TitleLayoutFromQueryMixin:
    """Let ``?title_layout=`` choose the page's title layout.

    The demo uses it to show each layout on the same table.
    """

    def get_page_title_layout(self):
        """Return the layout named in the query string, or the page's own."""
        chosen = self.request.GET.get("title_layout")
        return chosen if chosen in TITLE_LAYOUTS else super().get_page_title_layout()


class OverviewView(MVPTemplateView):
    """What this package is, and what it puts on a page."""

    template_name = "demo/overview.html"
    page_title = "Overview"
    page_subtitle = "What this package puts on a page"
    breadcrumbs = [{"text": "Overview"}]


class DataTablesView(TitleLayoutFromQueryMixin, MVPTableView):
    """The product table: search, filters, sortable columns, a footer row and pages."""

    model = Product
    table_class = ProductTable
    paginate_by = 25
    show_create_action = True
    create_form_class = ProductForm
    page_title = "Products"
    page_eyebrow = "Catalogue"
    page_lead = "Every product, sortable by any column."
    # A list page's filterset, sort included. The column headings sort the table,
    # so the view drops the sort.
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status", "category", "o"]


class CustomToolbarTableView(MVPTableView):
    """The product table with a toolbar a project has filled in for itself."""

    model = Product
    table_class = ProductTable
    template_name = "demo/table_custom_toolbar.html"
    page_title = "Stock"
    page_lead = "Every product, with what is left of it."
    paginate_by = 25
    show_create_action = True
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status", "priority"]


class EmptyTableView(DataTablesView):
    """The product table with no records in it."""

    page_title = "No products"

    def get_queryset(self):
        """Return no products at all."""
        return Product.objects.none()


class BareTableView(MVPTableView):
    """A table with no search, filter, add action or pagination."""

    model = Product
    table_class = ProductTable
    page_title = "Bare table"


class ColumnBehaviourTableView(MVPTableView):
    """Shrink, grow, wrap-with-a-maximum-width and no-wrap, each on its own column."""

    model = Product
    table_class = ColumnBehaviourTable
    paginate_by = 25
    page_title = "Column behaviour"


#: The columns the multiple-tables page shows, so each table fits beside another.
SHORT_COLUMNS = ("name", "sku", "category", "stock", "status")


class MultipleTablesView(MVPTemplateView):
    """Several tables on one page, each placed with the table component.

    The view builds the tables and hands them to the template by name. It is
    a plain template view: the components need no table view behind them.
    """

    template_name = "demo/multiple.html"
    page_title = "Multiple tables"
    page_lead = (
        "A view builds as many tables as it likes and hands them to the template. "
        "The table component then places each one in a card, a dialog or straight "
        "on the page."
    )
    breadcrumbs = [{"text": "Multiple tables"}]

    def short_table(self, queryset, prefix, per_page=None):
        """Build a product table of five columns, paged when ``per_page`` is given."""
        exclude = [c for c in ProductTable.base_columns if c not in SHORT_COLUMNS]
        table = ProductTable(queryset, prefix=prefix, exclude=exclude)
        RequestConfig(
            self.request, paginate={"per_page": per_page} if per_page else False
        ).configure(table)
        return table

    def get_context_data(self, **kwargs):
        """Build the tables the page's examples place."""
        context = super().get_context_data(**kwargs)
        products = Product.objects.order_by("stock")
        context["low_stock"] = self.short_table(
            products.filter(pk__in=list(products.values_list("pk", flat=True)[:8])),
            "low-",
        )
        context["recent"] = self.short_table(
            Product.objects.order_by("-pk"), "new-", per_page=5
        )
        context["featured"] = self.short_table(
            products.filter(is_featured=True), "feat-"
        )
        context["catalogue"] = self.short_table(
            Product.objects.order_by("name"), "all-"
        )
        context["kitchen"] = self.short_table(
            products.filter(category__name="Kitchen"), "kit-"
        )
        context["garden"] = self.short_table(
            products.filter(category__name="Garden"), "gar-"
        )
        return context


class ProductCreateView(MVPCreateView):
    """Where the table page's Add button leads."""

    model = Product
    fields = ["name", "slug", "category", "description", "price", "stock", "status"]


class ProductUpdateView(MVPUpdateView):
    """Where a product's name in the table leads."""

    model = Product
    fields = ["name", "slug", "category", "description", "price", "stock", "status"]
