"""The demo project's pages."""

# MVPTemplateView, not TemplateView: it supplies the page title, subtitle and
# breadcrumbs the application shell draws around the content.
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


class FillTableView(DataTablesView):
    """The product table filling the whole page, as an application screen."""

    template_name = "table_view_fill.html"


class CustomToolbarTableView(MVPTableView):
    """The product table with a toolbar a project has filled in for itself.

    Its filters sit beside the table on a wide screen rather than in a drawer.
    """

    table_filters_as = "beside"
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


class ComponentsDocsView(MVPTemplateView):
    """How to declare and customise the table layout and its parts."""

    template_name = "demo/docs_components.html"
    page_title = "The table components"
    page_subtitle = "The parts of a table and how to declare them"
    breadcrumbs = [{"text": "The table components"}]


class ViewDocsView(MVPTemplateView):
    """How to declare and configure the table view."""

    template_name = "demo/docs_view.html"
    page_title = "The table view"
    page_subtitle = "Declaring a table page, configuring it and changing its parts"
    breadcrumbs = [{"text": "The table view"}]


class EmbeddedTablesView(MVPTemplateView):
    """The same table component in a card, in a dialog and on its own."""

    template_name = "demo/embedded.html"
    page_title = "Tables anywhere"
    page_subtitle = "One table component in a card, a dialog and a plain box"
    breadcrumbs = [{"text": "Tables anywhere"}]

    def get_context_data(self, **kwargs):
        """Build three small tables over the demo's products."""
        context = super().get_context_data(**kwargs)
        products = Product.objects.order_by("stock")
        context["low_stock"] = ProductTable(products.filter(pk__in=list(products.values_list("pk", flat=True)[:8])), request=self.request, prefix="low-")
        context["featured"] = ProductTable(
            products.filter(is_featured=True), request=self.request, prefix="feat-"
        )
        context["recent"] = ProductTable(products.filter(pk__in=list(products.order_by("-pk").values_list("pk", flat=True)[:6])), request=self.request, prefix="new-")
        return context


class ProductCreateView(MVPCreateView):
    """Where the table page's Add button leads."""

    model = Product
    fields = ["name", "slug", "category", "description", "price", "stock", "status"]


class ProductUpdateView(MVPUpdateView):
    """Where a product's name in the table leads."""

    model = Product
    fields = ["name", "slug", "category", "description", "price", "stock", "status"]
