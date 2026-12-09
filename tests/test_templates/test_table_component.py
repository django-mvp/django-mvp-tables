"""The table component (``<c-mvp-tables.table>``) as rendered.

The component wraps a table and arranges the parts declared inside it. These
tests place it with plain markup where a part goes, so they hold the wrapper to
what it does on its own: draw the rows, give the region its id, name and
height, and put each part where it belongs round them.
"""

import re

import django_tables2 as tables
import pytest
from django.test import RequestFactory

from tests.test_templatetags.test_mvp_tables import marked

PART_CLASSES = (
    "mvp-table-title-bar",
    "mvp-table-toolbar",
    "mvp-table-filter-panel",
    "mvp-table-pager",
)


@pytest.fixture
def render(render):
    """Render with a request in the context, as the table's heading links need."""

    request = RequestFactory().get("/products/")

    def render_with_request(source, **context):
        return render(source, request=request, **context)

    return render_with_request


class PlainTable(tables.Table):
    name = tables.Column()


def plain_table():
    return PlainTable([{"name": "Anvil"}, {"name": "Bolt"}])


def region_ids(html):
    """Every id the wrapper's layout and region carry."""

    return re.findall(r'\bid="([^"]+)"', html)


class TestTableComponent:
    def test_the_rows_are_drawn(self, render):
        html = render("<c-mvp-tables.table :table='table' />", table=plain_table())

        assert "Anvil" in html and "Bolt" in html

    def test_no_part_is_drawn_when_none_is_declared(self, render):
        html = render("<c-mvp-tables.table :table='table' />", table=plain_table())

        for part_class in PART_CLASSES:
            assert part_class not in html

    def test_the_height_reaches_the_layout(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' height='32rem' />",
            table=plain_table(),
        )

        assert "height: 32rem" in html

    def test_no_height_is_written_when_none_is_given(self, render):
        html = render("<c-mvp-tables.table :table='table' />", table=plain_table())

        assert "height:" not in html

    def test_an_id_is_generated_and_two_tables_do_not_share_one(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' />"
            "<c-mvp-tables.table :table='table' />",
            table=plain_table(),
        )

        ids = region_ids(html)
        assert ids
        assert len(ids) == len(set(ids))

    def test_a_given_id_is_the_layouts_id(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' id='products' />",
            table=plain_table(),
        )

        assert 'id="products"' in html

    def test_the_label_names_the_scrolling_region(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' label='Products' />",
            table=plain_table(),
        )

        assert 'aria-label="Products"' in html

    def test_a_class_is_added_to_the_root(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' class='extra' />",
            table=plain_table(),
        )

        assert re.search(r'class="mvp-table[^"]*\bextra\b', html)

    def test_the_stylesheet_is_sent_to_the_head(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' /><c-portal name='head' />",
            table=plain_table(),
        )

        assert "mvp_tables/tables.css" in html

    def test_a_part_written_after_the_rows_is_drawn_before_them(self, render):
        slot = marked("title-bar", "TITLEBAR")
        html = render(
            f"<c-mvp-tables.table :table='table'>{slot}</c-mvp-tables.table>",
            table=plain_table(),
        )

        assert html.index("TITLEBAR") < html.index("Anvil")

    def test_a_pager_is_drawn_after_the_rows_whatever_order_it_was_written(
        self, render
    ):
        slot = marked("pager", "PAGER") + marked("title-bar", "TITLEBAR")
        html = render(
            f"<c-mvp-tables.table :table='table'>{slot}</c-mvp-tables.table>",
            table=plain_table(),
        )

        assert html.index("TITLEBAR") < html.index("Anvil") < html.index("PAGER")

    def test_markup_written_in_the_slot_is_drawn_before_the_rows(self, render):
        html = render(
            "<c-mvp-tables.table :table='table'><p>NOTE</p></c-mvp-tables.table>",
            table=plain_table(),
        )

        assert html.index("NOTE") < html.index("Anvil")

    def test_the_markers_do_not_reach_the_page(self, render):
        slot = marked("title-bar", "TITLEBAR")
        html = render(
            f"<c-mvp-tables.table :table='table'>{slot}</c-mvp-tables.table>",
            table=plain_table(),
        )

        assert "<!--mvp-table" not in html


class Directory:
    """The create address a django-mvp list view publishes."""

    create_url = "/products/new/"


def table_with(parts):
    return f"<c-mvp-tables.table :table='table'>{parts}</c-mvp-tables.table>"


class TestTitleBar:
    def render_bar(self, render, tag="<c-mvp-tables.table.title-bar />", **context):
        return render(table_with(tag), table=plain_table(), **context)

    def test_a_given_title_and_count_are_drawn(self, render):
        html = self.render_bar(
            render,
            "<c-mvp-tables.table.title-bar title='Gadgets' result_count='7342' />",
        )

        assert "Gadgets" in html
        assert "7342" in html

    def test_a_bare_title_bar_reads_the_pages_title_and_count(self, render):
        html = self.render_bar(
            render,
            page={"title_args": {"title": "Page heading"}},
            result_count=7342,
        )

        assert "Page heading" in html
        assert "7342" in html

    def test_a_given_title_wins_over_the_pages(self, render):
        html = self.render_bar(
            render,
            "<c-mvp-tables.table.title-bar title='Gadgets' />",
            page={"title_args": {"title": "Page heading"}},
        )

        assert "Gadgets" in html
        assert "Page heading" not in html

    def test_no_count_is_drawn_when_there_is_none(self, render):
        html = self.render_bar(
            render, "<c-mvp-tables.table.title-bar title='Gadgets' />"
        )

        assert "mvp-table-count" not in html

    def test_the_create_action_is_drawn_when_the_view_offers_one(self, render):
        html = self.render_bar(render, directory=Directory())

        assert 'href="/products/new/"' in html

    def test_no_create_action_is_drawn_when_the_view_offers_none(self, render):
        html = self.render_bar(render)

        assert "/products/new/" not in html

    def test_slots_are_drawn_where_they_belong(self, render):
        html = self.render_bar(
            render,
            "<c-mvp-tables.table.title-bar title='Gadgets' result_count='7342'>"
            "AFTERTITLE"
            "<c-slot name='badges'>BADGES</c-slot>"
            "<c-slot name='actions'>BUTTONS</c-slot>"
            "</c-mvp-tables.table.title-bar>",
            directory=Directory(),
        )

        order = ["Gadgets", "AFTERTITLE", "7342", "BADGES", "BUTTONS", "/products/new/"]
        positions = [html.index(text) for text in order]
        assert positions == sorted(positions)

    def test_a_developers_buttons_do_not_replace_the_create_action(self, render):
        html = self.render_bar(
            render,
            "<c-mvp-tables.table.title-bar>"
            "<c-slot name='actions'>BUTTONS</c-slot>"
            "</c-mvp-tables.table.title-bar>",
            directory=Directory(),
        )

        assert "BUTTONS" in html
        assert "/products/new/" in html

    def test_a_page_with_no_page_context_renders(self, render):
        html = self.render_bar(
            render,
            "<c-mvp-tables.table.title-bar />",
        )

        assert "Anvil" in html

    def test_a_title_bar_is_not_drawn_inside_the_rows_region(self, render):
        html = self.render_bar(
            render, "<c-mvp-tables.table.title-bar title='Gadgets' />"
        )

        assert html.index("Gadgets") < html.index("Anvil")

    def test_the_markers_do_not_reach_the_page(self, render):
        html = self.render_bar(
            render, "<c-mvp-tables.table.title-bar title='Gadgets' />"
        )

        assert "<!--mvp-table" not in html
