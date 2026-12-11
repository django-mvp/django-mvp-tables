"""The demo project's pages."""

# MVPTemplateView, not TemplateView: it supplies the page title, subtitle and
# breadcrumbs the application shell draws around the content.
from django.shortcuts import redirect
from django.utils.functional import cached_property
from django_tables2 import RequestConfig
from mvp.views import MVPCreateView, MVPTemplateView, MVPUpdateView

from demo.filters import ProductFilter
from demo.forms import ProductForm
from demo.models import Product
from demo.tables import ProductTable
from mvp_tables.views import MVPTableView

#: What the demo's Configure dialog can change on the table view, as sections
#: of ``(name, label, kind, ((value, label), ...))``. ``kind`` is ``"choice"``
#: (one of a few, drawn as buttons) or ``"toggle"`` (on or off). The first
#: value of each is its default. The demo reads them and nothing in the package
#: does.
SECTIONS = (
    (
        "Page",
        (
            (
                "surface",
                "Surface",
                "choice",
                (("card", "Card"), ("page", "Fills the page")),
            ),
            (
                "fit",
                "Height",
                "choice",
                (("screen", "Fits the screen"), ("content", "Grows with its rows")),
            ),
            (
                "filters",
                "Filters",
                "choice",
                (("drawer", "Drawer"), ("beside", "Beside the table"), ("off", "None")),
            ),
        ),
    ),
    (
        "Parts",
        (
            ("title_bar", "Title bar", "toggle", (("on", "On"), ("off", "Off"))),
            ("add", "Add button", "toggle", (("on", "On"), ("off", "Off"))),
            ("toolbar", "Toolbar", "toggle", (("on", "On"), ("off", "Off"))),
            ("search", "Search", "toggle", (("on", "On"), ("off", "Off"))),
            (
                "buttons",
                "Extra toolbar buttons",
                "toggle",
                (("off", "Off"), ("on", "On")),
            ),
            ("pager", "Pager", "toggle", (("on", "On"), ("off", "Off"))),
            ("totals", "Totals row", "toggle", (("on", "On"), ("off", "Off"))),
        ),
    ),
    (
        "Data",
        (
            ("rows", "Rows", "choice", (("all", "60"), ("few", "5"), ("none", "None"))),
            (
                "page_size",
                "Rows per page",
                "choice",
                (("25", "25"), ("10", "10"), ("50", "50")),
            ),
            ("columns", "Columns", "choice", (("all", "All"), ("few", "Five"))),
        ),
    ),
)
OPTIONS = tuple(option for section in SECTIONS for option in section[1])
#: The columns the "Five" choice keeps.
FEW_COLUMNS = ("name", "sku", "category", "price", "status")
SESSION_KEY = "table_demo_config"
#: The columns the multiple-tables page shows, so each table fits beside another.
SHORT_COLUMNS = ("name", "sku", "category", "stock", "status")


def exclude_except(keep):
    """List the product columns to leave out of a table.

    Args:
        keep: The names of the columns the table shows.

    Returns:
        The name of every other column of ``ProductTable``.
    """
    return [name for name in ProductTable.base_columns if name not in keep]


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
    create_form_class = ProductForm
    page_title = "Products"
    # A list page's filterset, sort included. The column headings sort the table,
    # so the view drops the sort.
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status", "category", "o"]

    def get(self, request, *args, **kwargs):
        """Store a submitted configuration, then show the page without it."""
        names = {option[0] for option in OPTIONS}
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
        """Answer the Configure form, which swaps the page's content, alone."""
        # htmx sends the target's id and <main> has none, so the form says so itself.
        return "X-Table-Demo" in self.request.headers or super().is_region_request()

    @cached_property
    def config(self):
        """Return the chosen value of every option, the default where none is."""
        stored = self.request.session.get(SESSION_KEY, {})
        return {
            option[0]: (
                stored[option[0]]
                if stored.get(option[0]) in dict(option[3])
                else option[3][0][0]
            )
            for option in OPTIONS
        }

    @property
    def table_layout(self):
        """In a card, or straight on the page."""
        return "fill" if self.config["surface"] == "page" else "card"

    @property
    def table_fit(self):
        """The height choice."""
        return self.config["fit"]

    @property
    def table_filters_as(self):
        """Beside the table, or in a drawer."""
        return "beside" if self.config["filters"] == "beside" else "drawer"

    @property
    def show_create_action(self):
        """Whether the Add button is on."""
        return self.config["add"] == "on"

    def get_table_kwargs(self):
        """Leave out every column the five-column choice does not keep."""
        kwargs = super().get_table_kwargs()
        if self.config["columns"] == "few":
            kwargs["exclude"] = exclude_except(FEW_COLUMNS)
        return kwargs

    def get_table(self, **kwargs):
        """Build the table, leaving out its footer row when the totals row is off.

        django-tables2 draws the footer row when a column declares one and the
        table's ``show_footer`` is true, so turning that off for this request's
        table hides the row without touching the table class.
        """
        table = super().get_table(**kwargs)
        table.show_footer = self.config["totals"] == "on"
        return table

    def get_paginate_by(self, queryset):
        """Return no page size when the pager is left out."""
        return None if self.config["pager"] == "off" else int(self.config["page_size"])

    def get_queryset(self):
        """Return all, five or none of the products."""
        products = super().get_queryset()
        if self.config["rows"] == "none":
            return products.none()
        if self.config["rows"] == "few":
            return products.filter(
                pk__in=list(products.values_list("pk", flat=True)[:5])
            )
        return products

    def get_context_data(self, **kwargs):
        """Add the choices the template and its form read."""
        context = super().get_context_data(**kwargs)
        context["demo_config"] = self.config
        # The toolbar's own value for "no filters" is the text "false".
        context["demo_filter"] = (
            "false" if self.config["filters"] == "off" else context.get("filter")
        )
        # The page template table_layout chooses, which this template extends.
        context["demo_base"] = self.base_template_name
        context["demo_sections"] = [
            {
                "title": title,
                "options": [
                    {
                        "name": name,
                        "label": label,
                        "toggle": kind == "toggle",
                        "on": self.config[name] == "on",
                        "choices": [
                            {
                                "value": value,
                                "label": text,
                                "checked": value == self.config[name],
                            }
                            for value, text in choices
                        ],
                    }
                    for name, label, kind, choices in options
                ],
            }
            for title, options in SECTIONS
        ]
        return context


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
        """Build a product table with five columns, paged when ``per_page`` is given."""
        table = ProductTable(
            queryset, prefix=prefix, exclude=exclude_except(SHORT_COLUMNS)
        )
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
