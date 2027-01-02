"""The table view: ordering, pagination and the filterset it shares with a list page."""

import django_filters
import pytest
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.test.utils import CaptureQueriesContext
from mvp.config import MVP_CONFIG
from mvp.filters import SearchFilter, SortFilter
from mvp.views.list import MVPListView

from demo.models import Product
from demo.tables import ProductTable
from mvp_tables.views import MVPTableView
from tests.factories import ProductFactory


def _plain_table_view_class():
    """A table view declared exactly as a project would, no ordering."""

    class PlainTableView(MVPTableView):
        model = Product
        table_class = ProductTable

    return PlainTableView


def _prefetching_table_view_class(paginate_by=5, table_pagination=None):
    """A paginated table view whose queryset carries a prefetch, so a repeated
    row query shows up as a repeated prefetch too."""

    resolved_paginate_by = paginate_by
    resolved_table_pagination = table_pagination

    class PrefetchingTableView(MVPTableView):
        model = Product
        table_class = ProductTable
        paginate_by = resolved_paginate_by
        table_pagination = resolved_table_pagination

        def get_queryset(self):
            return super().get_queryset().prefetch_related("category")

    return PrefetchingTableView


def _table_view_context(rf, query="", **kwargs):
    """Dispatch a table view and return the context it built."""
    view = _prefetching_table_view_class(**kwargs)()
    view.setup(rf.get(f"/{query}"))
    view.request.user = AnonymousUser()
    return view.get(view.request).context_data


class TestTableViewOrdering:
    def test_the_message_names_the_class_and_where_the_ordering_belongs(self):

        with pytest.raises(ImproperlyConfigured) as excinfo:

            class BadlyOrderedTableView(MVPTableView):
                model = Product
                table_class = ProductTable
                order_by = [("name_asc", "Name (A-Z)", "name")]

        message = str(excinfo.value)
        assert "BadlyOrderedTableView" in message
        assert "Meta.order_by" in message


class TestTableViewPagination:
    def test_query_count_does_not_grow_with_the_rows_on_the_page(
        self, db, rf, django_assert_num_queries
    ):
        def render_page():
            view = _prefetching_table_view_class()()
            view.setup(rf.get("/"))
            view.request.user = AnonymousUser()
            view.get(view.request).render()

        ProductFactory()
        render_page()  # warms the caches, so the count below is steady
        with CaptureQueriesContext(connection) as one_row:
            render_page()

        ProductFactory.create_batch(2)
        with django_assert_num_queries(len(one_row)):
            render_page()

    def test_only_the_rows_on_the_page_are_fetched(self, db, rf):
        ProductFactory.create_batch(8)

        with CaptureQueriesContext(connection) as queries:
            view = _prefetching_table_view_class()()
            view.setup(rf.get("/"))
            view.request.user = AnonymousUser()
            view.get(view.request).render()

        row_queries = [
            query["sql"]
            for query in queries
            if 'FROM "demo_product"' in query["sql"] and "COUNT(" not in query["sql"]
        ]
        assert row_queries
        assert all("LIMIT" in sql for sql in row_queries)

    def test_result_count_counts_every_page_of_the_table(self, db, rf):
        ProductFactory.create_batch(8)

        context = _table_view_context(rf)

        assert context["result_count"] == 8

    def test_result_count_of_an_unpaginated_table_is_its_row_count(self, db, rf):
        ProductFactory.create_batch(8)

        context = _table_view_context(rf, paginate_by=None)

        assert context["result_count"] == 8

    @pytest.mark.parametrize("query", ["", "?sort=name"])
    def test_footer_describes_the_rows_that_are_on_the_page(self, db, rf, query):
        ProductFactory.create_batch(8)
        context = _table_view_context(rf, query)

        assert context["page_obj"] is context["table"].page
        assert context["page_obj"].paginator.count == 8
        assert (context["page_obj"].start_index(), context["page_obj"].end_index()) == (
            1,
            5,
        )

    @pytest.mark.parametrize(
        "page,expected_slice", [(1, slice(0, 5)), (2, slice(5, 8))]
    )
    def test_a_column_sort_orders_the_page_the_footer_counts(
        self, db, rf, page, expected_slice
    ):

        ProductFactory.create_batch(8)
        context = _table_view_context(rf, f"?sort=name&page={page}")

        rendered = [row.record.name for row in context["page_obj"].object_list]
        by_name = list(Product.objects.order_by("name").values_list("name", flat=True))
        assert rendered == by_name[expected_slice]

    @pytest.mark.parametrize("page", ["999", "0", "not-a-number"])
    def test_a_page_that_does_not_exist_is_a_missing_page(self, db, rf, page):
        from django.http import Http404

        ProductFactory.create_batch(8)

        with pytest.raises(Http404):
            _table_view_context(rf, f"?page={page}")

    def test_an_empty_page_parameter_is_the_first_page(self, db, rf):
        ProductFactory.create_batch(8)
        context = _table_view_context(rf, "?page=")

        assert context["page_obj"].number == 1

    @pytest.mark.parametrize(
        "config",
        [{"table_pagination": False}, {"paginate_by": None}],
        ids=["pagination-off", "no-page-size"],
    )
    def test_an_unpaginated_view_paginates_nowhere(self, db, rf, config):
        ProductFactory.create_batch(8)
        context = _table_view_context(rf, "", **config)

        assert context["page_obj"] is None
        assert context["is_paginated"] is False
        assert len(context["table"].rows) == 8


class TestTableViewActions:
    def _render(self, rf, **attrs):
        view_class = _plain_table_view_class()
        view = type("RenderedTableView", (view_class,), attrs)()
        view.setup(rf.get("/"))
        response = view.get(view.request)
        response.render()
        return response.content.decode()

    def test_search_still_draws_when_the_view_configures_it(self, rf, db):
        assert 'name="q"' in self._render(
            rf, filterset_class=SortedProductFilter, toolbar_filters=["q"]
        )
        assert 'name="q"' not in self._render(rf)


class SortedProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name"])
    o = SortFilter(
        options=[
            ("name", "Name (A-Z)", ["name", "pk"]),
            ("-name", "Name (Z-A)", ["-name", "-pk"]),
        ]
    )

    class Meta:
        model = Product
        fields = ["status"]


class TestTableViewDropsTheSort:
    """One filterset serves a list page and a table page; the table drops its sort."""

    def _table_view(self, rf, query="", **attrs):
        view_class = type(
            "SortedTableView",
            (_plain_table_view_class(),),
            {"filterset_class": SortedProductFilter, **attrs},
        )
        view = view_class()
        view.setup(rf.get(f"/{query}"))
        view.request.user = AnonymousUser()
        return view

    def _render(self, view):
        response = view.get(view.request)
        response.render()
        return response.content.decode()

    def test_a_table_on_a_filterset_with_a_sort_renders_no_sort_control(self, rf, db):
        ProductFactory(name="Lamp")

        html = self._render(self._table_view(rf))

        assert 'name="o"' not in html

    def test_a_sort_value_is_ignored_and_the_tables_ordering_stands(self, rf, db):
        for name in ("Bowl", "Chair", "Atlas"):
            ProductFactory(name=name)
        view = self._table_view(rf, "?o=name", ordering=["-name"])

        context = view.get(view.request).context_data

        rows = [row.record.name for row in context["table"].rows]
        assert rows == ["Chair", "Bowl", "Atlas"]

    def test_a_column_sort_still_orders_the_rows(self, rf, db):
        for name in ("Bowl", "Chair", "Atlas"):
            ProductFactory(name=name)
        view = self._table_view(rf, "?o=-name&sort=name")

        context = view.get(view.request).context_data

        rows = [row.record.name for row in context["table"].rows]
        assert rows == ["Atlas", "Bowl", "Chair"]

    def test_the_sort_named_for_the_toolbar_is_skipped_silently(self, rf, db):
        ProductFactory(name="Lamp")
        view = self._table_view(rf, "?o=name", toolbar_filters=["q", "o"])

        html = self._render(view)

        assert 'name="q"' in html
        assert 'name="o"' not in html

    def test_the_same_filterset_on_a_list_view_still_sorts(self, rf, db):
        for name in ("Bowl", "Chair", "Atlas"):
            ProductFactory(name=name)
        view_class = type(
            "SortedListView",
            (MVPListView,),
            {
                "model": Product,
                "filterset_class": SortedProductFilter,
                "toolbar_filters": ["q", "o"],
                "list_item_template": "tests/product_list_item.html",
            },
        )
        view = view_class()
        view.setup(rf.get("/?o=name"))
        view.request.user = AnonymousUser()

        response = view.get(view.request)
        response.render()

        names = [product.name for product in response.context_data["object_list"]]
        assert names == ["Atlas", "Bowl", "Chair"]
        assert 'name="o"' in response.content.decode()


class TestTableViewRefusesListSettings:
    def test_a_table_view_declaring_order_by_is_pointed_at_its_table(self):
        with pytest.raises(ImproperlyConfigured) as excinfo:
            type(
                "StaleTableView",
                (MVPTableView,),
                {"model": Product, "order_by": [("name", "Name", "name")]},
            )

        message = str(excinfo.value)
        assert "StaleTableView" in message
        assert "Meta.order_by" in message
        assert "SortFilter" not in message

    def test_a_table_view_declaring_search_fields_is_pointed_at_the_filterset(self):
        with pytest.raises(ImproperlyConfigured, match="SearchFilter"):
            type(
                "StaleTableView",
                (MVPTableView,),
                {"model": Product, "search_fields": ["name"]},
            )


class TestTableViewLayout:
    @staticmethod
    def set_layout(monkeypatch, **table):
        """Stand in for a project's ``MVP_CONFIG["table"]``."""
        monkeypatch.setitem(MVP_CONFIG, "table", table)

    @staticmethod
    def template_names(view_class):
        view = view_class()
        view.object_list = Product.objects.none()
        return view.get_template_names()

    def test_with_no_setting_a_table_page_fills_the_page(self, monkeypatch):
        self.set_layout(monkeypatch)

        assert MVPTableView().table_layout == "fill"

    def test_the_setting_chooses_the_layout_of_every_table_page(self, monkeypatch):
        self.set_layout(monkeypatch, layout="card")

        assert MVPTableView().table_layout == "card"

    def test_a_view_overrides_the_setting_for_its_own_page(self, monkeypatch):
        self.set_layout(monkeypatch, layout="fill")

        class CardTableView(MVPTableView):
            model = Product
            table_class = ProductTable
            table_layout = "card"

        assert CardTableView().table_layout == "card"
        assert self.template_names(CardTableView)[-1] == "table_view.html"

    @pytest.mark.parametrize(
        ("layout", "template"),
        [("fill", "table_view_fill.html"), ("card", "table_view.html")],
    )
    def test_the_layout_chooses_the_page_template(self, monkeypatch, layout, template):
        self.set_layout(monkeypatch, layout=layout)

        names = self.template_names(_plain_table_view_class())

        assert names[-1] == template
        assert "table_view.html" not in names[:-1]
        assert "table_view_fill.html" not in names[:-1]

    def test_a_view_naming_its_own_template_still_renders_it(self, monkeypatch):
        self.set_layout(monkeypatch, layout="card")

        class OwnTemplateTableView(MVPTableView):
            model = Product
            table_class = ProductTable
            template_name = "table_view_fill.html"

        assert self.template_names(OwnTemplateTableView)[0] == "table_view_fill.html"

    def test_an_unknown_setting_is_refused_naming_the_setting(self, monkeypatch):
        self.set_layout(monkeypatch, layout="grid")

        with pytest.raises(
            ImproperlyConfigured, match=r'MVP_CONFIG\["table"\]\["layout"\]'
        ):
            self.template_names(_plain_table_view_class())

    def test_an_unknown_view_value_is_refused_naming_the_view(self, monkeypatch):
        self.set_layout(monkeypatch, layout="card")

        class GridTableView(MVPTableView):
            model = Product
            table_class = ProductTable
            table_layout = "grid"

        with pytest.raises(ImproperlyConfigured, match=r"GridTableView\.table_layout"):
            self.template_names(GridTableView)


class TestTableViewTemplatePack:
    """The table page draws its table with the package's template pack by default."""

    PACK = "django_tables2/bootstrap5-mvp.html"

    def build_table(self, view_class, rf):
        view = view_class()
        view.setup(rf.get("/"))
        view.request.user = AnonymousUser()
        view.object_list = view.get_queryset()
        return view.get_table()

    def view_for(self, table_class):
        class View(MVPTableView):
            model = Product

        View.table_class = table_class
        return View

    def table_class_for(self, **meta):
        import django_tables2 as tables

        Meta = type("Meta", (), {"model": Product, "fields": ("name",), **meta})
        return type("PackTable", (tables.Table,), {"Meta": Meta})

    def test_a_table_that_names_no_template_is_drawn_with_the_pack(
        self, db, rf, settings
    ):
        if hasattr(settings, "DJANGO_TABLES2_TEMPLATE"):
            del settings.DJANGO_TABLES2_TEMPLATE
        table = self.build_table(self.view_for(self.table_class_for()), rf)

        assert table.template_name == self.PACK

    def test_a_template_named_on_the_table_is_kept(self, db, rf):
        table_class = self.table_class_for(template_name="django_tables2/table.html")
        table = self.build_table(self.view_for(table_class), rf)

        assert table.template_name == "django_tables2/table.html"

    def test_the_project_wide_template_setting_is_kept(self, db, rf, settings):
        settings.DJANGO_TABLES2_TEMPLATE = "django_tables2/semantic.html"
        table = self.build_table(self.view_for(self.table_class_for()), rf)

        assert table.template_name == "django_tables2/semantic.html"
