"""Table views: django-mvp's list page, with a django-tables2 table for its results.

Usage::

    from mvp_tables.views import MVPTableView


    class ProductTableView(MVPTableView):
        model = Product
        table_class = ProductTable
"""

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.paginator import InvalidPage
from django.http import Http404
from django.utils.translation import gettext_lazy as _
from django.views.generic.list import ListView
from django_tables2.views import SingleTableMixin
from mvp.config import MVP_CONFIG
from mvp.filters import SortFilter
from mvp.views.list import MVPListViewMixin

#: The django-tables2 template that draws a table in django-mvp's markup.
TEMPLATE_PACK = "django_tables2/bootstrap5-mvp.html"

#: The page template each ``table_layout`` renders.
LAYOUT_TEMPLATES = {"fill": "table_view_fill.html", "card": "table_view.html"}


class MVPTableViewMixin(MVPListViewMixin, SingleTableMixin):
    """Combines MVP list behavior (filterset/pagination) with django-tables2 rendering.

    Ordering belongs to the table: a table already has its own whitelisted
    ``order_by`` mechanism and sortable column headers. A view that declares
    ``order_by`` is refused as the class is defined, with a message pointing at
    the table class's own ``order_by`` or ``Meta.order_by``. A ``SortFilter``
    on the view's filterset is dropped without an error, so the filterset a
    list page uses serves the table page unchanged.

    Pagination follows the same rule. The table paginates; the list view does
    not, and the page context the footer reads is republished from the table's
    own page. ``paginate_by`` is the one control: it sets the page size, and
    leaving it unset means no pagination rather than a size nobody chose.

    The page is drawn in one of two layouts, ``table_layout``: ``"fill"``
    puts the table straight on the page, ``"card"`` puts it in a card. The
    project sets it once in ``MVP_CONFIG["table"]["layout"]``; a view sets
    ``table_layout`` as a class attribute to override it for its own page.
    """

    page_class = "mvp-table-page"
    #: A table is as wide as the page allows: its columns need the room.
    page_width = "full"
    #: Where the filters that are not in the toolbar sit: ``"drawer"`` keeps
    #: them in a drawer over the table, opened from the Filters button, and
    #: ``"beside"`` puts them in a column next to the table on a wide screen.
    table_filters_as = "drawer"
    #: How the table page meets the height of the screen: ``"screen"`` fits
    #: the whole card inside the screen under the app header, so the page
    #: never scrolls and only the rows do, with the heading row and the pager
    #: in sight; ``"content"`` lets the card be as tall as its rows, so the
    #: page scrolls and the table never does.
    table_fit = "screen"

    @property
    def table_layout(self):
        """The project's table page layout, ``"fill"`` when it names none.

        Read from ``MVP_CONFIG["table"]["layout"]``. A reusable app leaves
        this alone so the host project decides; a view that wants one layout
        whatever the project says sets ``table_layout = "card"`` (or
        ``"fill"``) as a class attribute.
        """
        return MVP_CONFIG.get("table", {}).get("layout", "fill")

    @property
    def base_template_name(self):
        """The page template for ``table_layout``.

        django-mvp tries a view's ``template_name`` and the model's own
        templates first, so a view that names its template keeps it.

        Raises:
            ImproperlyConfigured: ``table_layout`` is neither ``"fill"`` nor
                ``"card"``. The message names the setting when the value came
                from it, and the view when the view set it.
        """
        layout = self.table_layout
        try:
            return LAYOUT_TEMPLATES[layout]
        except KeyError:
            if type(self).table_layout is MVPTableViewMixin.table_layout:
                source = 'MVP_CONFIG["table"]["layout"]'
            else:
                source = f"{type(self).__name__}.table_layout"
            choices = " or ".join(f'"{name}"' for name in LAYOUT_TEMPLATES)
            raise ImproperlyConfigured(
                f"{source} is {layout!r}; a table page layout is {choices}."
            ) from None

    def __init_subclass__(cls, **kwargs):
        """Refuse ``order_by`` on the view as the class is defined.

        A list view sorts through a ``SortFilter`` and refuses ``order_by`` with
        a message saying so. On a table view the advice is different, so this
        check runs first and names the table class instead.

        Raises:
            ImproperlyConfigured: The class declares ``order_by``.
        """
        if getattr(cls, "order_by", None):
            raise ImproperlyConfigured(
                f"{cls.__name__} declares 'order_by', which table views do not "
                "read. Ordering belongs on the table class, via its own 'order_by' "
                "or Meta.order_by."
            )
        super().__init_subclass__(**kwargs)

    def get_table_pagination(self, table):
        """Let the view's own configuration decide, including against.

        django-tables2 falls back to a page size of its own when a view names
        none, so a view that set neither ``paginate_by`` nor
        ``table_pagination`` was paginated at a size it had never chosen.
        Here that means no pagination at all.

        Args:
            table: The table being built.

        Returns:
            django-tables2's pagination options, or ``False`` for none.
        """
        if self.table_pagination is None and self.get_paginate_by(table.data) is None:
            return False
        pagination = super().get_table_pagination(table)
        if not isinstance(pagination, dict):  # table_pagination = False
            return False
        # Report an out-of-range page rather than landing quietly on the last
        # one — get_table turns that into the 404 a django-mvp list view
        # answers the same URL with.
        pagination["silent"] = False
        return pagination

    def get_table(self, **kwargs):
        """Build the table, answering a page that cannot exist with a 404.

        The table is drawn with ``TEMPLATE_PACK`` unless the table or the
        project names a template of its own.

        Left to itself, django-tables2 ignores a page number it cannot read
        and falls back to the last page for one past the end, where a
        django-mvp list view raises 404 for both. An absent or empty ``page``
        is page one, as it is anywhere else.
        """
        page = self.request.GET.get(getattr(self, "page_kwarg", "page"))
        if page and not page.isdigit():
            raise Http404(_("Page %(page)s is not a page number.") % {"page": page})
        try:
            table = super().get_table(**kwargs)
        except InvalidPage as e:
            raise Http404(str(e)) from e
        if self.table_names_no_template(table):
            table.template_name = TEMPLATE_PACK
        return table

    @staticmethod
    def table_names_no_template(table):
        """Whether neither the table nor the project chose the table's template.

        A table names one with ``Meta.template_name`` and a project with the
        ``DJANGO_TABLES2_TEMPLATE`` setting. With neither, the table page draws
        the table with ``TEMPLATE_PACK`` instead of django-tables2's default.

        Args:
            table: The table the view built.

        Returns:
            True when no template was named by the table or the project.
        """
        meta = getattr(type(table), "Meta", None)
        return (
            getattr(meta, "template_name", None) is None
            and getattr(settings, "DJANGO_TABLES2_TEMPLATE", None) is None
        )

    def paginate_queryset(self, queryset, page_size):
        """Leave the queryset whole — the table is the only paginator here.

        Two paginators over one queryset means two slices, and a slice is a
        new queryset with an empty result cache: the row query and every
        prefetch on it run again for the second slice. The table's page is
        also the ordered one, since a column sort is applied when the table
        is built, after the list view would have taken its slice.

        Args:
            queryset: The view's rows.
            page_size: The page size the list view would have used. Unused.

        Returns:
            Django's paginator tuple with no paginator and no page.
        """
        return None, None, queryset, False

    def get_result_count(self, context):
        """Count the table's rows without fetching them.

        The list view hands its queryset over whole and never paginates it,
        so measuring that queryset would load every row of the table to
        count them. The table counts its own data with one query, and its
        paginator reuses the answer.

        Args:
            context: The page context, holding the built table.

        Returns:
            The number of rows in the table, across every page.
        """
        return len(context["table"].rows)

    def get_filterset(self, filterset_class=None):
        """Return this request's filterset with every sort filter taken out.

        The table's column headers sort the rows, so a ``SortFilter`` on the
        filterset is neither drawn nor applied, and raises nothing: one
        filterset can serve a list page and a table page. The sort filters are
        removed from this instance before its form is built, and their names
        kept on ``dropped_filters`` so ``toolbar_filters`` can name them.

        Args:
            filterset_class: The class to build. Defaults to
                ``get_filterset_class()``.

        Returns:
            The bound filterset without its sort filters, or ``None`` when the
            view has none.
        """
        if hasattr(self, "_filterset"):
            return self._filterset
        filterset = super().get_filterset(filterset_class)
        self.dropped_filters = []
        if filterset is not None:
            self.dropped_filters = [
                name
                for name, flt in filterset.filters.items()
                if isinstance(flt, SortFilter)
            ]
            for name in self.dropped_filters:
                del filterset.filters[name]
            # The page also draws the create form, and a model's field is
            # named alike in both forms: without a prefix of its own the two
            # would share an element id.
            filterset.form.auto_id = "id_filter_%s"
        return filterset

    def get_context_data(self, **kwargs):
        """Republish the table's page under the names the page chrome reads.

        Also publishes ``table_sort``, the order the column headings chose for
        this request, or ``""``. The filter form submits only its own fields,
        so the page carries the order in it to keep a search or a filter from
        dropping it.
        """
        context = super().get_context_data(**kwargs)
        table = context["table"]
        context["table_sort"] = self.request.GET.get(table.prefixed_order_by_field, "")
        context["table_filters_as"] = self.table_filters_as
        context["table_fit"] = self.table_fit
        # A table with pagination turned off has no page, and then neither does
        # the view.
        page = getattr(table, "page", None)
        if page is not None:
            context["paginator"] = page.paginator
            context["page_obj"] = page
            context["is_paginated"] = page.has_other_pages()
        return context


class MVPTableView(MVPTableViewMixin, ListView):
    """Concrete table view — subclass with ``model`` and ``table_class``."""
