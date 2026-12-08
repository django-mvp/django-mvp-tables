"""The demo project's pages."""

# MVPTemplateView, not TemplateView: it supplies the page title, subtitle and
# breadcrumbs the application shell draws around the content.
from django.shortcuts import redirect
from django.utils.functional import cached_property
from mvp.views import MVPCreateView, MVPTemplateView, MVPUpdateView

from demo.filters import ProductFilter
from demo.forms import ProductForm
from demo.models import Product
from demo.tables import ColumnBehaviourTable, ProductTable
from mvp_tables.views import MVPTableView

#: What the demo's Configure form can change on the table view, in the order it
#: draws them: ``(name, label, ((value, label), ...))``. The first value of each
#: is the default. The demo reads them, and nothing in the package does.
OPTIONS = (
    ("surface", "Surface", (("card", "In a card"), ("page", "Filling the page"))),
    ("fit", "Height", (("screen", "Fit the screen"), ("content", "As tall as its rows"))),
    ("filters", "Filters", (("drawer", "In a drawer"), ("beside", "Beside the table"), ("off", "None"))),
    ("title_bar", "Title bar", (("on", "Shown"), ("off", "Left out"))),
    ("toolbar", "Toolbar", (("on", "Shown"), ("off", "Left out"))),
    ("search", "Search", (("on", "Shown"), ("off", "Turned off"))),
    ("buttons", "Extra toolbar buttons", (("off", "None"), ("on", "Columns and Export"))),
    ("pager", "Pager", (("on", "Shown"), ("off", "Left out, every row on one page"))),
    ("rows", "Rows", (("all", "60 products"), ("few", "5 products"), ("none", "No products"))),
    ("columns", "Columns", (("products", "Products"), ("behaviour", "Column behaviour"))),
)
SESSION_KEY = "table_demo_config"


class TableDemoView(MVPTableView):
    """One table view whose configuration the Configure form changes.

    The form sends its choices back as query parameters. The view keeps them in
    the session, so sorting, searching and paging do not lose them. The form
    asks with htmx on every change and swaps the page's content, leaving the
    form itself open. This exists only to demonstrate the package.
    """

    model = Product
    table_class = ProductTable
    template_name = "demo/table_demo.html"
    show_create_action = True
    create_form_class = ProductForm
    page_title = "Products"
    paginate_by = 25
    # A list page's filterset, sort included. The column headings sort the table,
    # so the view drops the sort.
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status", "category", "o"]

    def get(self, request, *args, **kwargs):
        """Store a submitted configuration, then show the page without it."""
        names = {name for name, _label, _choices in OPTIONS}
        if "reset" in request.GET:
            request.session.pop(SESSION_KEY, None)
            return redirect(request.path)
        chosen = {k: v for k, v in request.GET.items() if k in names}
        if chosen:
            request.session[SESSION_KEY] = chosen
            # The Configure form asks with htmx and swaps the page's content, so
            # it is answered with the page itself. A plain request is sent on to
            # the address without the choices in it.
            if not request.headers.get("HX-Request"):
                return redirect(request.path)
        return super().get(request, *args, **kwargs)

    def is_region_request(self):
        """Answer the Configure form, which swaps the page's content, with the content alone."""
        # htmx sends the target's id and <main> has none, so the form says so itself.
        return "X-Table-Demo" in self.request.headers or super().is_region_request()

    @cached_property
    def config(self):
        """Return the chosen value of every option, the default where none is."""
        stored = self.request.session.get(SESSION_KEY, {})
        return {
            name: stored[name] if stored.get(name) in dict(choices) else choices[0][0]
            for name, _label, choices in OPTIONS
        }

    @property
    def table_fit(self):
        """The height choice."""
        return self.config["fit"]

    @property
    def table_filters_as(self):
        """Beside the table, or in a drawer."""
        return "beside" if self.config["filters"] == "beside" else "drawer"

    def get_table_class(self):
        """Return the table the columns choice names."""
        return ColumnBehaviourTable if self.config["columns"] == "behaviour" else ProductTable

    def get_paginate_by(self, queryset):
        """Return no page size when the pager is left out."""
        return None if self.config["pager"] == "off" else self.paginate_by

    def get_queryset(self):
        """Return all, five or none of the products."""
        products = super().get_queryset()
        if self.config["rows"] == "none":
            return products.none()
        if self.config["rows"] == "few":
            return products.filter(pk__in=list(products.values_list("pk", flat=True)[:5]))
        return products

    def get_context_data(self, **kwargs):
        """Add the choices the template and its form read."""
        context = super().get_context_data(**kwargs)
        context["demo_config"] = self.config
        # The toolbar's own value for "no filters" is the text "false".
        context["demo_filter"] = "false" if self.config["filters"] == "off" else context.get("filter")
        context["demo_base"] = (
            "table_view_fill.html" if self.config["surface"] == "page" else "table_view.html"
        )
        context["demo_options"] = [
            {
                "name": name,
                "label": label,
                "choices": [
                    {"value": value, "label": text, "selected": value == self.config[name]}
                    for value, text in choices
                ],
            }
            for name, label, choices in OPTIONS
        ]
        return context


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
        context["low_stock"] = ProductTable(
            products.filter(pk__in=list(products.values_list("pk", flat=True)[:8])),
            request=self.request,
            prefix="low-",
        )
        context["featured"] = ProductTable(
            products.filter(is_featured=True), request=self.request, prefix="feat-"
        )
        context["recent"] = ProductTable(
            products.filter(
                pk__in=list(products.order_by("-pk").values_list("pk", flat=True)[:6])
            ),
            request=self.request,
            prefix="new-",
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
