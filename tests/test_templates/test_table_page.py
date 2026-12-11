"""The table page as rendered: the page template, the table area, the template pack.

The table area (``<c-mvp-tables.django-table>``) and the view template
(``table_view.html``) together give a table view its own scrolling region
inside the app shell, instead of scrolling the whole window.
"""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import django_filters
import django_tables2 as tables
import pytest
from django.utils.translation import override
from mvp.config import MVP_CONFIG
from mvp.filters import SearchFilter
from mvp.fixtures import _beautiful_soup

from demo.forms import ProductForm
from demo.models import Product
from demo.tables import ProductTable
from mvp_tables.views import MVPTableView
from tests.factories import ProductFactory

REPO_ROOT = Path(__file__).resolve().parents[2]


def _empty_product_table():

    return ProductTable([])


class ProductTableFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name"])
    status = django_filters.ChoiceFilter(choices=Product.STATUS_CHOICES)
    is_featured = django_filters.BooleanFilter()

    class Meta:
        model = Product
        fields: list[str] = []


def _table_view_class(table_class=None, paginate_by=25, **attrs):
    """A table view declared against the current integration: model +
    table_class only, plus what's needed to make its actions visible."""

    resolved_table_class = table_class or ProductTable
    resolved_paginate_by = paginate_by

    class DemoTableView(MVPTableView):
        model = Product
        table_class = resolved_table_class
        paginate_by = resolved_paginate_by
        filterset_class = ProductTableFilter
        toolbar_filters = ["q"]
        show_create_action = True

    for name, value in attrs.items():
        setattr(DemoTableView, name, value)
    return DemoTableView


def _render_table_view(rf, template_name=None, query="", **kwargs):
    """Instantiate, dispatch and fully render a table view, returning HTML."""
    view_class = _table_view_class(**kwargs)
    view = view_class()
    if template_name:
        view.template_name = template_name
    view.setup(rf.get(f"/products/{query}"))
    response = view.get(view.request)
    response.render()
    return response.content.decode()


class TestTableArea:
    def _render(self, cotton_render_string):
        table = _empty_product_table()
        return cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />", context={"table": table}
        )

    def test_carries_the_pinned_row_class(self, cotton_render_string):
        html = self._render(cotton_render_string)
        region = _beautiful_soup()(html, "html.parser").find(attrs={"role": "region"})
        assert region is not None
        assert "table-pin-rows" in region.get("class", [])

    def test_accessible_name_can_be_set_by_the_caller(self, cotton_render_string):
        table = _empty_product_table()
        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' label='Products' />",
            context={"table": table},
        )
        region = _beautiful_soup()(html, "html.parser").find(attrs={"role": "region"})
        assert region["aria-label"] == "Products"

    def test_accessible_name_falls_back_to_a_default(self, cotton_render_string):
        html = self._render(cotton_render_string)
        region = _beautiful_soup()(html, "html.parser").find(attrs={"role": "region"})
        assert region["aria-label"]

    def test_is_a_keyboard_reachable_tab_stop(self, cotton_render_string):
        html = self._render(cotton_render_string)
        assert 'tabindex="0"' in html


class TestTableViewTemplate:
    @pytest.mark.django_db
    def test_the_title_and_the_count_are_in_the_title_bar(self, rf, product):
        soup = _beautiful_soup()(_render_table_view(rf), "html.parser")

        bar = soup.select_one(".mvp-table-title-bar")
        assert len(soup.find_all("h2")) == 1
        assert bar.find("h2") is not None
        assert bar.select_one(".mvp-table-count") is not None
        assert soup.find(class_="page-title") is None

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        ("fit", "fills_the_screen"), [("screen", True), ("content", False)]
    )
    def test_table_fit_decides_whether_the_page_fills_the_screen(
        self, rf, product, fit, fills_the_screen
    ):
        soup = _beautiful_soup()(
            _render_table_view(rf, table_layout="card", table_fit=fit), "html.parser"
        )

        assert (soup.find(class_="mvp-page-fill") is not None) is fills_the_screen
        # The panel's own footer is not the shell's.
        shell_footers = [
            footer
            for footer in soup.find_all("footer")
            if footer.find_parent(class_="mvp-table-filter-panel") is None
        ]
        assert bool(shell_footers) is not fills_the_screen

    @pytest.mark.django_db
    def test_the_table_is_in_a_card_and_the_fill_page_has_none(self, rf, product):
        card = _beautiful_soup()(
            _render_table_view(rf, table_layout="card"), "html.parser"
        )
        fill = _beautiful_soup()(
            _render_table_view(rf, table_layout="fill"), "html.parser"
        )

        assert card.select_one(".mvp-table-page-card .mvp-table") is not None
        assert fill.select_one(".mvp-table-page-card") is None
        assert fill.select_one(".mvp-table-page-fill .mvp-table") is not None

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        ("filters_as", "behaviour"), [("drawer", "overlay"), ("beside", "auto")]
    )
    def test_table_filters_as_decides_where_the_filter_panel_sits(
        self, rf, product, filters_as, behaviour
    ):
        html = _render_table_view(rf, table_filters_as=filters_as)

        panel = _beautiful_soup()(html, "html.parser").select_one(
            ".mvp-table-filter-panel"
        )
        assert panel["data-mvpl-behavior"] == behaviour

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        ("block", "part"),
        [
            ("page.title_bar", ".mvp-table-title-bar"),
            ("page.toolbar", ".mvp-table-toolbar"),
            ("page.pager", ".mvp-table-pager"),
        ],
    )
    def test_emptying_a_parts_block_leaves_the_part_out(self, rf, product, block, part):
        ProductFactory.create_batch(4)
        kept = _render_table_view(
            rf, template_name="tests/table_view_part_override.html", paginate_by=2
        )
        emptied = _render_table_view(
            rf,
            template_name="tests/table_view_part_override.html",
            paginate_by=2,
            extra_context={"override": block},
        )

        assert _beautiful_soup()(kept, "html.parser").select_one(part) is not None
        assert _beautiful_soup()(emptied, "html.parser").select_one(part) is None

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        "block", ["replace.title_bar", "replace.table", "replace.table_container"]
    )
    def test_a_project_can_replace_a_block_and_keep_the_rest(self, rf, product, block):
        html = _render_table_view(
            rf,
            template_name="tests/table_view_part_override.html",
            extra_context={"override": block},
        )

        soup = _beautiful_soup()(html, "html.parser")
        assert soup.find(id="replacement") is not None
        assert soup.find(class_="mvp-table-page-region") is not None

    @pytest.mark.django_db
    def test_pagination_bar_carries_the_range_being_shown(self, rf, product):
        ProductFactory.create_batch(4)
        html = _render_table_view(rf, paginate_by=2, query="?page=2")
        soup = _beautiful_soup()(html, "html.parser")
        count = soup.find(class_="mvp-list-footer").find(
            string=re.compile(r"\d+\u2013\d+")
        )
        assert count is not None, "the pagination bar did not render"
        assert "3–4" in count  # noqa: RUF001 - the range is drawn with an en dash
        assert "5" in count

    @pytest.mark.django_db
    def test_a_single_page_renders_no_pagination_bar(self, rf, product):
        soup = _beautiful_soup()(_render_table_view(rf), "html.parser")
        assert soup.find(class_="mvp-list-footer") is None

    @pytest.mark.django_db
    def test_unpaginated_view_renders_no_pagination_bar(self, rf, product):
        soup = _beautiful_soup()(
            _render_table_view(rf, paginate_by=None), "html.parser"
        )
        count = soup.find(class_="mvp-page-fill").find(
            string=re.compile(r"\d+\u2013\d+")
        )
        assert count is None

    @pytest.mark.django_db
    def test_a_table_with_no_footer_renders_no_footer_row(self, rf, product):

        class FooterlessProductTable(tables.Table):
            name = tables.Column()

            class Meta:
                model = Product
                template_name = "django_tables2/bootstrap5-mvp.html"
                fields = ("name",)

        html = _render_table_view(rf, table_class=FooterlessProductTable)
        assert "<tfoot" not in html

    @pytest.mark.django_db
    def test_a_table_declaring_a_footer_renders_its_footer_row(self, rf, product):

        class FootedProductTable(tables.Table):
            name = tables.Column(footer="Total")

            class Meta:
                model = Product
                template_name = "django_tables2/bootstrap5-mvp.html"
                fields = ("name",)

        html = _render_table_view(rf, table_class=FootedProductTable)
        assert "<tfoot" in html
        assert "Total" in html

    @pytest.mark.django_db
    def test_footer_cells_are_styled_like_the_cells_above_them(self, rf, product):

        class FootedProductTable(tables.Table):
            price = tables.Column(footer="Total")

            class Meta:
                model = Product
                template_name = "django_tables2/bootstrap5-mvp.html"
                fields = ("price",)

        html = _render_table_view(rf, table_class=FootedProductTable)
        soup = _beautiful_soup()(html, "html.parser")
        cell = soup.find("tfoot").find("td")
        assert "text-end" in cell.get("class", []), "DecimalField, so trailing"
        assert "mvp-col-nowrap" in cell.get("class", [])


class TestColumnBehaviourClasses:
    def _table(self):

        class BehaviourTable(tables.Table):
            grow = tables.Column(attrs={"td": {"class": "mvp-col-grow"}})
            shrink = tables.Column(attrs={"td": {"class": "mvp-col-shrink"}})
            wrap = tables.Column(attrs={"td": {"class": "mvp-col-wrap"}})
            nowrap = tables.Column(attrs={"td": {"class": "mvp-col-nowrap"}})
            maxwidth = tables.Column(attrs={"td": {"class": "mvp-col-max-md"}})
            plain = tables.Column()

            class Meta:
                template_name = "django_tables2/bootstrap5-mvp.html"

        return BehaviourTable(
            [
                {
                    "grow": "a",
                    "shrink": "b",
                    "wrap": "c",
                    "nowrap": "d",
                    "maxwidth": "e",
                    "plain": "f",
                }
            ]
        )

    def _row_cells(self, cotton_render_string, table):
        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />", context={"table": table}
        )
        soup = _beautiful_soup()(html, "html.parser")
        row = soup.find("tbody").find("tr")
        return row.find_all("td")

    def test_project_wrap_default_off_applies_to_a_column_declaring_neither_class(
        self, cotton_render_string
    ):
        cells = self._row_cells(cotton_render_string, self._table())
        assert "mvp-col-nowrap" in cells[5].get("class", [])
        assert "mvp-col-wrap" not in cells[5].get("class", [])

    def test_project_wrap_default_on_applies_to_a_column_declaring_neither_class(
        self, cotton_render_string, monkeypatch
    ):

        monkeypatch.setitem(MVP_CONFIG, "table", {"wrap": True})
        cells = self._row_cells(cotton_render_string, self._table())
        assert "mvp-col-wrap" in cells[5].get("class", [])
        assert "mvp-col-nowrap" not in cells[5].get("class", [])

    def test_column_level_class_overrides_the_project_default(
        self, cotton_render_string, monkeypatch
    ):

        monkeypatch.setitem(MVP_CONFIG, "table", {"wrap": True})
        cells = self._row_cells(cotton_render_string, self._table())
        assert "mvp-col-nowrap" in cells[3].get("class", [])
        assert "mvp-col-wrap" not in cells[3].get("class", [])


class TestDocumentedClassesMatchShipped:
    def _documented_classes(self):
        text = (REPO_ROOT / "README.md").read_text()
        return set(re.findall(r"`(mvp-col-[a-z0-9-]+)`", text))

    def _shipped_classes(self):
        text = (REPO_ROOT / "mvp_tables" / "tailwind" / "tables.css").read_text()
        shipped = set(re.findall(r"\.(mvp-col-[a-z0-9-]+)\s*\{", text))
        assert shipped, "no mvp-col classes found, so the comparison checks nothing"
        return shipped

    def test_every_shipped_class_is_documented(self):
        shipped = self._shipped_classes()
        documented = self._documented_classes()
        assert shipped <= documented, f"undocumented: {shipped - documented}"

    def test_every_documented_class_is_shipped(self):
        shipped = self._shipped_classes()
        documented = self._documented_classes()
        assert documented <= shipped, (
            f"documented but unshipped: {documented - shipped}"
        )


class TestTheFilterFormKeepsTheColumnSort:
    """Searching or filtering keeps the order a column heading chose."""

    def _sort_inputs(self, html, name="sort"):
        form = _beautiful_soup()(html, "html.parser").find("form", id="filterForm")
        return form.find_all("input", attrs={"type": "hidden", "name": name})

    @pytest.mark.django_db
    def test_the_form_submits_the_sort_in_use(self, rf, product):
        inputs = self._sort_inputs(_render_table_view(rf, query="?sort=-name"))

        assert [i["value"] for i in inputs] == ["-name"]

    @pytest.mark.django_db
    def test_the_form_adds_no_sort_when_none_is_chosen(self, rf, product):
        assert self._sort_inputs(_render_table_view(rf)) == []

    @pytest.mark.django_db
    def test_the_sort_goes_under_the_tables_own_parameter(self, rf, product):

        class PrefixedTable(ProductTable):
            class Meta(ProductTable.Meta):
                prefix = "products-"

        html = _render_table_view(
            rf, table_class=PrefixedTable, query="?products-sort=price"
        )

        inputs = self._sort_inputs(html, name="products-sort")
        assert [i["value"] for i in inputs] == ["price"]


class TestInferredAlignment:
    def _table_class(self):

        class AlignmentTable(tables.Table):
            action = tables.Column(orderable=False, empty_values=())
            # IntegerField would normally infer "text-end" -- pinned here to
            # prove the column's own declared class wins over the inference.
            stock = tables.Column(attrs={"td": {"class": "text-start"}})

            class Meta:
                model = Product
                template_name = "django_tables2/bootstrap5-mvp.html"
                fields = ("name", "price", "is_featured", "stock")

        return AlignmentTable

    def _table(self):

        return self._table_class()(Product.objects.all())

    def _render(self, cotton_render_string, table):
        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />", context={"table": table}
        )
        return _beautiful_soup()(html, "html.parser")

    def _cells_by_column(self, soup, table):
        names = list(table.columns.names())
        row = soup.find("tbody").find("tr")
        return dict(zip(names, row.find_all("td"), strict=True))

    def _heads_by_column(self, soup, table):
        names = list(table.columns.names())
        head_row = soup.find("thead").find("tr")
        return dict(zip(names, head_row.find_all("th"), strict=True))

    @pytest.mark.django_db
    def test_heading_carries_the_same_alignment_as_its_cells(
        self, cotton_render_string, product
    ):
        table = self._table()
        soup = self._render(cotton_render_string, table)
        heads = self._heads_by_column(soup, table)
        assert "text-end" in heads["price"].get("class", [])

    @pytest.mark.django_db
    def test_explicit_column_class_wins_over_the_inferred_one(
        self, cotton_render_string, product
    ):
        table = self._table()
        soup = self._render(cotton_render_string, table)
        cells = self._cells_by_column(soup, table)
        assert "text-start" in cells["stock"].get("class", [])
        assert "text-end" not in cells["stock"].get("class", [])

    @pytest.mark.django_db
    def test_an_explicit_class_on_the_cells_carries_to_the_heading(
        self, cotton_render_string, product
    ):
        table = self._table()
        soup = self._render(cotton_render_string, table)
        heads = self._heads_by_column(soup, table)
        assert "text-start" in heads["stock"].get("class", [])
        assert "text-end" not in heads["stock"].get("class", [])

    def test_table_over_non_model_data_renders_unchanged(self, cotton_render_string):
        table_class = self._table_class()
        table = table_class(
            [
                {
                    "name": "a",
                    "price": "1",
                    "is_featured": True,
                    "action": "x",
                    "stock": "5",
                }
            ]
        )
        soup = self._render(cotton_render_string, table)
        cells = self._cells_by_column(soup, table)
        alignment_classes = {"text-start", "text-center", "text-end"}
        for name in ("name", "price", "is_featured", "action"):
            assert not alignment_classes & set(cells[name].get("class", []))
        # "stock" keeps its own declared class -- untouched either way.
        assert "text-start" in cells["stock"].get("class", [])


class TestRowHeaderCells:
    def _table(self, row_headers=None):

        declared = row_headers

        class RowHeaderTable(tables.Table):
            icon = tables.Column(attrs={"td": {"class": "mvp-col-shrink"}})
            name = tables.Column()
            price = tables.Column()

            class Meta:
                template_name = "django_tables2/bootstrap5-mvp.html"
                if declared is not None:
                    row_headers = declared

        return RowHeaderTable([{"icon": "i", "name": "a", "price": "1"}])

    def _row(self, cotton_render_string, table):
        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />", context={"table": table}
        )
        return _beautiful_soup()(html, "html.parser").find("tbody").find("tr")

    def test_a_declared_column_renders_as_a_row_header(self, cotton_render_string):
        row = self._row(cotton_render_string, self._table(("icon",)))
        headers = row.find_all("th")
        assert len(headers) == 1
        assert headers[0].get("scope") == "row"
        assert headers[0].get_text(strip=True) == "i"

    def test_every_other_column_stays_a_data_cell(self, cotton_render_string):
        row = self._row(cotton_render_string, self._table(("icon",)))
        cells = row.find_all("td")
        assert [cell.get_text(strip=True) for cell in cells] == ["a", "1"]

    def test_a_table_declaring_none_renders_no_row_headers(self, cotton_render_string):
        row = self._row(cotton_render_string, self._table())
        assert row.find_all("th") == []
        assert len(row.find_all("td")) == 3

    def test_a_row_header_keeps_the_column_behaviour_classes_of_its_cells(
        self, cotton_render_string
    ):
        row = self._row(cotton_render_string, self._table(("icon",)))
        classes = row.find("th").get("class", [])
        assert "mvp-col-shrink" in classes

    def test_several_columns_can_be_declared(self, cotton_render_string):
        row = self._row(cotton_render_string, self._table(("icon", "name")))
        assert [th.get_text(strip=True) for th in row.find_all("th")] == ["i", "a"]

    def test_the_column_heading_is_still_a_column_header(self, cotton_render_string):
        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />",
            context={"table": self._table(("icon",))},
        )
        soup = _beautiful_soup()(html, "html.parser")
        headings = soup.find("thead").find_all("th")
        assert [heading.get("scope") for heading in headings] == ["col"] * 3

    @pytest.mark.parametrize(
        ("localize", "value"),
        [
            (None, Decimal("12345.6")),
            (True, Decimal("12345.6")),
            (False, Decimal("12345.6")),
            (None, date(2026, 9, 15)),
        ],
    )
    def test_a_row_header_renders_its_value_the_way_a_data_cell_does(
        self, cotton_render_string, localize, value
    ):

        class ParityTable(tables.Table):
            pinned = tables.Column(localize=localize)
            plain = tables.Column(localize=localize)

            class Meta:
                template_name = "django_tables2/bootstrap5-mvp.html"
                row_headers = ("pinned",)

        table = ParityTable([{"pinned": value, "plain": value}])
        with override("de"):
            row = self._row(cotton_render_string, table)
        assert row.find("th").get_text(strip=True) == row.find("td").get_text(
            strip=True
        )


class TestFalseyColumnHeading:
    def _headings(self, cotton_render_string):

        class HeadingTable(tables.Table):
            named = tables.Column()
            false_heading = tables.Column(verbose_name=False)
            empty_heading = tables.Column(verbose_name="")
            unsortable = tables.Column(verbose_name=False, orderable=False)

            class Meta:
                template_name = "django_tables2/bootstrap5-mvp.html"

        table = HeadingTable(
            [
                {
                    "named": "a",
                    "false_heading": "b",
                    "empty_heading": "c",
                    "unsortable": "d",
                }
            ]
        )
        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />", context={"table": table}
        )
        soup = _beautiful_soup()(html, "html.parser")
        return soup.find("thead").find_all("th")

    def test_a_false_heading_prints_nothing(self, cotton_render_string):
        assert self._headings(cotton_render_string)[1].get_text(strip=True) == ""

    def test_an_empty_heading_prints_nothing(self, cotton_render_string):
        assert self._headings(cotton_render_string)[2].get_text(strip=True) == ""

    def test_a_false_heading_on_an_unsortable_column_prints_nothing(
        self, cotton_render_string
    ):
        assert self._headings(cotton_render_string)[3].get_text(strip=True) == ""

    def test_the_heading_cell_itself_is_still_rendered(self, cotton_render_string):
        assert len(self._headings(cotton_render_string)) == 4

    def test_an_orderable_column_keeps_its_sort_control(self, cotton_render_string):
        heading = self._headings(cotton_render_string)[1]
        assert heading.find("a") is not None


class TestTableCreateDialog:
    @pytest.mark.django_db
    def test_the_create_dialog_is_drawn_once_on_an_empty_table(self, rf):

        html = _render_table_view(rf, create_form_class=ProductForm)
        soup = _beautiful_soup()(html, "html.parser")

        assert len(soup.find_all(id="createModal")) == 1
        empty = soup.find("tbody").find(class_="mvp-list-empty")
        assert "createModal.showModal()" in str(empty.find("button"))


class TestTableFilterPanelRefresh:
    @pytest.mark.django_db
    def test_clear_all_in_the_empty_table_refreshes_the_panel(self, rf):
        soup = _beautiful_soup()(
            _render_table_view(rf, query="?q=nothing"), "html.parser"
        )

        empty = soup.find("tbody").find(class_="mvp-list-empty")
        clear = empty.find("a", href="/products/")
        assert clear.parent["hx-select-oob"] == "#filters"


class TestTableFillerRow:
    @pytest.mark.django_db
    def test_a_table_with_rows_ends_in_a_filler_row_hidden_from_readers(
        self, rf, product
    ):
        soup = _beautiful_soup()(_render_table_view(rf), "html.parser")

        rows = soup.find("tbody").find_all("tr")
        assert "mvp-table-filler" in rows[-1]["class"]
        assert rows[-1].get("aria-hidden") == "true"
        assert rows[-1].get_text(strip=True) == ""

    @pytest.mark.django_db
    def test_the_filler_cell_spans_every_column(self, rf, product):
        soup = _beautiful_soup()(_render_table_view(rf), "html.parser")

        cell = soup.find(class_="mvp-table-filler").find("td")
        assert int(cell["colspan"]) == len(soup.find("thead").find_all("th"))

    @pytest.mark.django_db
    def test_a_table_with_no_records_offers_the_create_action_in_its_body(self, rf):
        soup = _beautiful_soup()(_render_table_view(rf), "html.parser")

        filler = soup.find("tbody").find(class_="mvp-table-filler")
        assert filler.get("aria-hidden") is None
        assert filler.find("a", href="/products/create/") is not None

    @pytest.mark.django_db
    def test_a_search_matching_nothing_offers_to_clear_it_in_the_body(
        self, rf, product
    ):
        html = _render_table_view(rf, query="?q=zzzz&sort=name")
        soup = _beautiful_soup()(html, "html.parser")

        empty = soup.find("tbody").find(class_="mvp-list-empty")
        assert empty.find("a", href="/products/?sort=name") is not None
        assert empty.find("a", href="/products/create/") is None


class TestRowHeaderFooterCell:
    def _render(self, cotton_render_string, row_headers):

        class TotalledTable(tables.Table):
            name = tables.Column(footer="Total")
            price = tables.Column(footer="30")

            class Meta:
                template_name = "django_tables2/bootstrap5-mvp.html"

        TotalledTable.Meta.row_headers = row_headers
        TotalledTable._meta.row_headers = row_headers
        table = TotalledTable([{"name": "Lamp", "price": 30}])
        html = cotton_render_string(
            '<c-mvp-tables.django-table :table="table" />', context={"table": table}
        )
        return _beautiful_soup()(html, "html.parser")

    def test_the_footer_cell_of_a_row_header_column_is_a_row_header(
        self, cotton_render_string
    ):
        soup = self._render(cotton_render_string, ("name",))

        cells = soup.find("tfoot").find("tr").find_all(["th", "td"])
        assert [cell.name for cell in cells] == ["th", "td"]
        assert cells[0]["scope"] == "row"

    def test_the_heading_of_a_row_header_column_is_marked(self, cotton_render_string):
        soup = self._render(cotton_render_string, ("name",))

        headings = soup.find("thead").find_all("th")
        assert headings[0].has_attr("data-row-header")
        assert not headings[1].has_attr("data-row-header")

    def test_a_table_with_no_row_headers_keeps_plain_footer_cells(
        self, cotton_render_string
    ):
        soup = self._render(cotton_render_string, ())

        cells = soup.find("tfoot").find("tr").find_all(["th", "td"])
        assert [cell.name for cell in cells] == ["td", "td"]


class TestTablePageUpdatesInPlace:
    SWAP = {
        "hx-boost": "true",
        "hx-target": "#mvp-list",
        "hx-select": "#mvp-list",
        "hx-swap": "outerHTML",
    }

    def _page(self, rf, query="", headers=None, **attrs):
        view = _table_view_class(**attrs)()
        view.setup(rf.get(f"/products/{query}", headers=headers))
        response = view.get(view.request)
        response.render()
        return _beautiful_soup()(response.content.decode(), "html.parser")

    def _swaps(self, element):
        return all(element.get(name) == value for name, value in self.SWAP.items())

    def test_a_request_for_the_list_region_gets_it_without_the_shell(self, rf, db):
        ProductFactory(name="Lamp")

        soup = self._page(rf, headers={"HX-Request": "true", "HX-Target": "mvp-list"})

        assert soup.find(id="mvp-list").find("table") is not None
        assert soup.find("body") is None

    def test_the_column_headings_and_filter_form_swap_the_region(self, rf, db):
        ProductFactory(name="Lamp")

        soup = self._page(rf)

        assert self._swaps(soup.find("thead"))
        assert self._swaps(soup.find("form", id="filterForm"))

    def test_a_row_inherits_no_swap(self, rf, db):
        ProductFactory(name="Lamp")

        soup = self._page(rf)

        row = soup.find("tbody").find("tr")
        assert not any(ancestor.get("hx-target") for ancestor in row.find_parents())

    def test_a_table_outside_a_list_page_sorts_with_a_page_load(
        self, cotton_render_string, db
    ):

        ProductFactory(name="Lamp")
        table = ProductTable(Product.objects.all())

        html = cotton_render_string(
            "<c-mvp-tables.django-table :table='table' />", context={"table": table}
        )

        thead = _beautiful_soup()(html, "html.parser").find("thead")
        assert thead.get("hx-boost") is None


class TestColumnsScript:
    @pytest.mark.django_db
    def test_the_table_page_sends_the_columns_script_to_the_head(self, rf, product):
        soup = _beautiful_soup()(_render_table_view(rf), "html.parser")

        scripts = [tag["src"] for tag in soup.head.find_all("script", src=True)]
        assert any(src.endswith("mvp_tables/columns.js") for src in scripts)
