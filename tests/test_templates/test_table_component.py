"""The table component (``<c-mvp-tables.table>``) as rendered.

The component wraps a table and arranges the parts declared inside it. These
tests place it with plain markup where a part goes, so they hold the wrapper to
what it does on its own: draw the rows, give the region its id, name and
height, and put each part where it belongs round them.
"""

import re

import django_tables2 as tables
import pytest
from bs4 import BeautifulSoup
from django import forms
from django.core.paginator import Paginator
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
        return render(source, **{"request": request, **context})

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

    def test_parts_written_in_any_order_draw_in_the_same_document_order(self, render):
        names = ("title-bar", "toolbar", "filter-panel", "pager")
        orders = (names, names[::-1], names[1:] + names[:1])
        drawn = []
        for order in orders:
            slot = "".join(marked(name, name.upper()) for name in order)
            html = render(
                f"<c-mvp-tables.table :table='table'>{slot}</c-mvp-tables.table>",
                table=plain_table(),
            )
            drawn.append(
                re.findall(r"TITLE-BAR|TOOLBAR|FILTER-PANEL|PAGER|Anvil", html)
            )

        expected = ["TITLE-BAR", "TOOLBAR", "Anvil", "FILTER-PANEL", "PAGER"]
        assert drawn[0] == drawn[1] == drawn[2] == expected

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
        assert re.search(r"mvp-table-count[^>]*>\s*7342\s*<", html)

    def test_a_bare_title_bar_reads_the_pages_title_and_count(self, render):
        html = self.render_bar(
            render,
            page={"title_args": {"title": "Page heading"}},
            result_count=7342,
        )

        assert "Page heading" in html
        assert re.search(r"mvp-table-count[^>]*>\s*7342\s*<", html)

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
            render,
            "<c-mvp-tables.table.title-bar title='Gadgets' />"
            "<c-mvp-tables.table.filter-panel />",
            **filtering_context(),
        )

        assert "mvp-table-filter-toggle" in html
        assert "<!--mvp-table" not in html


class PanelForm(forms.Form):
    brand = forms.CharField(required=False)
    colour = forms.CharField(required=False)


def filtering_context(**overrides):
    """What a django-mvp list view with a filterset publishes."""

    form = PanelForm()
    context = {
        "filter": object(),
        "toolbar_fields": [
            {"kind": "search", "name": "q", "label": "Search", "value": ""},
            {"kind": "text", "name": "maker", "label": "Maker", "value": ""},
        ],
        "table_sort": "-name",
        "panel_fields": [form["brand"], form["colour"]],
        "panel_applied_count": 5,
        "clear_panel_url": "/products/?cleared=1",
        "refinements": [
            {"label": "Maker", "value": "Acme", "remove_url": "/products/?r=1"}
        ],
        "clear_refinements_url": "/products/?cleared=all",
    }
    context.update(overrides)
    return context


def toggle_count(html):
    return html.count("mvp-table-filter-toggle")


class TestToolbar:
    def render_toolbar(self, render, toolbar="<c-mvp-tables.table.toolbar />", **kw):
        context = filtering_context(**kw)
        return render(
            table_with("<c-mvp-tables.table.title-bar />" + toolbar),
            table=plain_table(),
            **context,
        )

    def test_the_search_and_toolbar_filters_are_drawn_from_the_page(self, render):
        html = self.render_toolbar(render)

        assert 'name="q"' in html
        assert 'name="maker"' in html

    def test_the_filters_applied_are_drawn(self, render):
        html = self.render_toolbar(render)

        assert "/products/?r=1" in html

    def test_the_panel_is_added_without_being_declared(self, render):
        html = self.render_toolbar(render)

        assert 'name="brand"' in html

    def test_one_toggle_shows_the_applied_count(self, render):
        html = self.render_toolbar(render)

        assert toggle_count(html) == 1
        assert ">5<" in html

    def test_search_false_removes_the_search_only(self, render):
        html = self.render_toolbar(
            render, "<c-mvp-tables.table.toolbar search='false' />"
        )

        assert 'name="q"' not in html
        assert 'name="maker"' in html

    def test_filter_false_removes_filters_toggle_and_panel(self, render):
        html = self.render_toolbar(
            render, "<c-mvp-tables.table.toolbar filter='false' />"
        )

        assert 'name="maker"' not in html
        assert 'name="brand"' not in html
        assert "/products/?r=1" not in html
        assert toggle_count(html) == 0

    def test_actions_are_drawn_before_the_toggle_and_the_toggle_stays(self, render):
        html = self.render_toolbar(
            render,
            "<c-mvp-tables.table.toolbar>"
            "<c-slot name='actions'>BUTTONS</c-slot>"
            "</c-mvp-tables.table.toolbar>",
        )

        assert toggle_count(html) == 1
        assert html.index("BUTTONS") < html.index("mvp-table-filter-toggle")

    def test_nothing_to_show_draws_no_toolbar(self, render):
        html = render(
            table_with("<c-mvp-tables.table.toolbar />"),
            table=plain_table(),
        )

        assert "mvp-table-toolbar" not in html

    def test_a_filterset_with_only_panel_fields_still_draws_toggle_and_applied(
        self, render
    ):
        html = render(
            table_with("<c-mvp-tables.table.toolbar />"),
            table=plain_table(),
            **filtering_context(toolbar_fields=[]),
        )

        assert toggle_count(html) == 1
        assert "/products/?r=1" in html
        assert 'name="q"' not in html

    def test_the_form_keeps_the_column_sort(self, render):
        html = self.render_toolbar(render)

        assert 'name="sort" value="-name"' in html

    def test_actions_are_never_inside_a_boosted_element(self, render):
        html = self.render_toolbar(
            render,
            "<c-mvp-tables.table.toolbar>"
            "<c-slot name='actions'><i id='own'></i></c-slot>"
            "</c-mvp-tables.table.toolbar>",
            list_region_id="products-list",
        )

        buttons = BeautifulSoup(html, "html.parser").select_one("#own")
        assert buttons is not None
        assert buttons.find_parent(attrs={"hx-boost": True}) is None

    def test_the_toolbar_form_and_applied_filters_swap_the_region(self, render):
        html = self.render_toolbar(render, list_region_id="products-list")

        soup = BeautifulSoup(html, "html.parser")
        form = soup.select_one(".mvp-table-toolbar form")
        applied = soup.select_one(".mvp-table-toolbar a[href='/products/?r=1']")
        assert form["hx-select"] == "#products-list"
        assert applied.find_parent(attrs={"hx-select": "#products-list"})

    def test_no_region_attributes_without_a_region(self, render):
        html = self.render_toolbar(render)

        assert "hx-boost" not in html


class TestFilterPanel:
    def render_panel(self, render, parts, **kw):
        return render(table_with(parts), table=plain_table(), **filtering_context(**kw))

    def test_a_panel_declared_alone_puts_the_one_toggle_in_the_title_bar(self, render):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar title='Gadgets' />"
            "<c-mvp-tables.table.filter-panel />",
        )

        assert toggle_count(html) == 1
        assert ">5<" in html
        assert html.index("mvp-table-filter-toggle") < html.index('name="brand"')
        assert html.index("mvp-table-filter-toggle") < html.index("Anvil")

    def test_a_panel_alone_submits_through_its_own_form(self, render):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar /><c-mvp-tables.table.filter-panel />",
        )

        assert html.count('id="filterForm"') == 1
        assert 'name="sort" value="-name"' in html
        opened = html.index('id="filterForm"')
        assert opened < html.index('name="brand"') < html.index("</form>", opened)

    def test_a_panel_declared_next_to_a_toolbar_draws_one_panel_and_one_form(
        self, render
    ):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar />"
            "<c-mvp-tables.table.toolbar />"
            "<c-mvp-tables.table.filter-panel />",
        )

        assert html.count('name="brand"') == 1
        assert html.count('id="filterForm"') == 1
        assert toggle_count(html) == 1

    def test_the_panel_after_a_toolbar_without_filters_is_the_declared_one(
        self, render
    ):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar />"
            "<c-mvp-tables.table.toolbar filter='false' />"
            "<c-mvp-tables.table.filter-panel />",
        )

        assert html.count('name="brand"') == 1
        assert toggle_count(html) == 1

    def test_no_toggle_is_drawn_without_a_filter_panel(self, render):
        html = self.render_panel(render, "<c-mvp-tables.table.title-bar />")

        assert toggle_count(html) == 0

    def test_the_default_slot_replaces_the_filtersets_fields(self, render):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar />"
            "<c-mvp-tables.table.filter-panel>"
            '<input name="own">'
            "</c-mvp-tables.table.filter-panel>",
        )

        assert 'name="own"' in html
        assert 'name="brand"' not in html

    def test_the_footer_slot_replaces_apply_and_clear(self, render):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar />"
            "<c-mvp-tables.table.filter-panel>"
            "<c-slot name='footer'>OWNFOOT</c-slot>"
            "</c-mvp-tables.table.filter-panel>",
        )

        assert "OWNFOOT" in html
        assert "/products/?cleared=1" not in html

    def test_clear_is_drawn_only_when_a_panel_filter_is_applied(self, render):
        parts = "<c-mvp-tables.table.title-bar /><c-mvp-tables.table.filter-panel />"

        applied = self.render_panel(render, parts)
        none_applied = self.render_panel(render, parts, clear_panel_url="")

        def foot_links(html):
            soup = BeautifulSoup(html, "html.parser")
            return soup.select(".mvp-table-filter-panel-foot a")

        assert [a["href"] for a in foot_links(applied)] == ["/products/?cleared=1"]
        assert foot_links(none_applied) == []
        soup = BeautifulSoup(none_applied, "html.parser")
        assert len(soup.select(".mvp-table-filter-panel-foot :is(a, button)")) == 1

    def test_a_panel_with_no_fields_is_not_drawn(self, render):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar /><c-mvp-tables.table.filter-panel />",
            panel_fields=[],
        )

        assert "mvp-table-filter-panel" not in html
        assert toggle_count(html) == 0

    def test_a_page_with_no_filterset_draws_no_panel(self, render):
        html = render(
            table_with(
                "<c-mvp-tables.table.title-bar />"
                "<c-mvp-tables.table.toolbar />"
                "<c-mvp-tables.table.filter-panel />"
            ),
            table=plain_table(),
        )

        assert "mvp-table-filter-panel" not in html
        assert toggle_count(html) == 0

    def test_clear_swaps_the_region_only_with_one(self, render):
        parts = "<c-mvp-tables.table.title-bar /><c-mvp-tables.table.filter-panel />"

        inside = self.render_panel(render, parts, list_region_id="products-list")
        outside = self.render_panel(render, parts)

        soup = BeautifulSoup(inside, "html.parser")
        clear = soup.select_one(".mvp-table-filter-panel-foot a")
        assert clear.find_parent(attrs={"hx-select": "#products-list"})
        assert "hx-boost" not in outside

    def panel_attrs(self, render, attrs):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar />"
            f"<c-mvp-tables.table.filter-panel {attrs} />",
        )
        return BeautifulSoup(html, "html.parser").select_one(".mvp-table-filter-panel")

    def test_beside_and_drawer_differ(self, render):
        drawer = self.panel_attrs(render, "as='drawer'")
        beside = self.panel_attrs(render, "as='beside'")

        assert drawer["data-mvpl-behavior"] != beside["data-mvpl-behavior"]

    def panel_behavior(self, render, attrs, **context):
        html = self.render_panel(
            render,
            "<c-mvp-tables.table.title-bar />"
            f"<c-mvp-tables.table.filter-panel {attrs} />",
            **context,
        )
        panel = BeautifulSoup(html, "html.parser").select_one(".mvp-table-filter-panel")
        return panel["data-mvpl-behavior"]

    def test_an_unset_mode_follows_the_pages_filter_mode(self, render):
        beside = self.panel_behavior(render, "as='beside'")
        drawer = self.panel_behavior(render, "as='drawer'")

        assert self.panel_behavior(render, "", table_filters_as="beside") == beside
        assert self.panel_behavior(render, "") == drawer

    def test_the_breakpoint_is_passed_on(self, render):
        panel = self.panel_attrs(render, "as='beside' breakpoint='xl'")

        assert panel["data-mvpl-breakpoint"] == "xl"


def page_of(count, per_page=2, number=1):
    return Paginator(list(range(count)), per_page).page(number)


class TestPager:
    def render_pager(self, render, pager="<c-mvp-tables.table.pager />", **context):
        return render(table_with(pager), table=plain_table(), **context)

    def test_a_pager_is_drawn_under_the_rows_for_more_than_one_page(self, render):
        html = self.render_pager(render, page_obj=page_of(6))

        assert "mvp-table-pager" in html
        assert html.index("Anvil") < html.index("mvp-table-pager")

    @pytest.mark.parametrize("pages", [1, 0])
    def test_a_single_page_or_none_draws_nothing(self, render, pages):
        html = self.render_pager(render, page_obj=page_of(pages))

        assert "mvp-table-pager" not in html
        assert "<footer" not in html

    def test_unpaged_rows_draw_nothing(self, render):
        html = self.render_pager(render)

        assert "mvp-table-pager" not in html
        assert "<footer" not in html

    def test_the_links_keep_the_other_query_parameters(self, render):
        request = RequestFactory().get("/products/?q=anvil&new-page=2")
        html = render(
            table_with("<c-mvp-tables.table.pager param='new-page' />"),
            table=plain_table(),
            request=request,
            page_obj=page_of(6, number=2),
        )

        assert "new-page=3" in html
        assert "q=anvil" in html

    def test_the_default_slot_replaces_the_pager(self, render):
        html = self.render_pager(
            render,
            "<c-mvp-tables.table.pager><nav>OWN</nav></c-mvp-tables.table.pager>",
            page_obj=page_of(6),
        )

        assert "OWN" in html
        assert "mvp-list-footer" not in html

    def test_the_region_attributes_come_with_a_region(self, render):
        html = self.render_pager(
            render, page_obj=page_of(6), list_region_id="products-list"
        )

        assert 'hx-select="#products-list"' in html

    def test_no_region_attributes_without_a_region(self, render):
        html = self.render_pager(render, page_obj=page_of(6))

        assert "hx-select" not in html


class TestPlacedOnAFilteringPage:
    """The component inside a table view's list region, with real page context."""

    @pytest.fixture
    def page_html(self, client, django_user_model):
        from django.urls import reverse

        from tests.factories import ProductFactory

        ProductFactory.create_batch(12)
        client.force_login(
            django_user_model.objects.create_user(
                username="placed@example.com", password="password"
            )
        )
        return client.get(reverse("placed-table")).content.decode()

    @pytest.mark.django_db
    def test_the_title_bar_shows_the_pages_title_and_count(self, page_html):
        title_bar = re.search(
            r'<header class="[^"]*mvp-table-title-bar.*?</header>', page_html, re.S
        )

        assert title_bar is not None
        assert re.search(r"mvp-table-count[^>]*>\s*12\s*<", title_bar.group(0))
        assert "<h1" in title_bar.group(0) or "<h2" in title_bar.group(0)

    @pytest.mark.django_db
    def test_the_toolbar_shows_the_pages_search(self, page_html):
        toolbar = BeautifulSoup(page_html, "html.parser").select_one(
            ".mvp-table-toolbar"
        )

        assert toolbar is not None
        assert toolbar.select_one("input[name=q]") is not None

    @pytest.mark.django_db
    def test_the_pager_pages_the_rows(self, page_html):
        assert "mvp-table-pager" in page_html
        assert "page=2" in page_html

    @pytest.mark.django_db
    def test_each_part_is_drawn_once(self, page_html):
        for part_class in (
            "mvp-table-title-bar",
            "mvp-table-toolbar ",
            "mvp-table-pager",
        ):
            assert len(re.findall(rf'class="[^"]*{part_class}', page_html)) == 1


class TestNoStylesheetLink:
    def test_the_component_links_no_stylesheet(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' /><c-portal name='head' />",
            table=plain_table(),
        )

        assert '<link rel="stylesheet"' not in html

    def test_the_django_tables2_template_links_no_stylesheet(self, render):
        html = render(
            "{% include 'django_tables2/bootstrap5-mvp.html' %}"
            "<c-portal name='head' />",
            table=plain_table(),
        )

        assert '<link rel="stylesheet"' not in html


class TestColumnsScript:
    def test_the_component_sends_the_columns_script_to_the_head(self, render):
        html = render(
            "<c-mvp-tables.table :table='table' /><c-portal name='head' />",
            table=plain_table(),
        )

        assert "mvp_tables/columns.js" in html

    def test_the_django_tables2_template_sends_the_columns_script_to_the_head(
        self, render
    ):
        html = render(
            "{% include 'django_tables2/bootstrap5-mvp.html' %}"
            "<c-portal name='head' />",
            table=plain_table(),
        )

        assert "mvp_tables/columns.js" in html
