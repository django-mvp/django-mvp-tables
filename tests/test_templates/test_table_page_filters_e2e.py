"""A table page's sort, search, filters, print-out and surfaces, in a real browser.

The column headings write the order into the address, and the filter form and
the filter panel submit only their own fields. Whether one keeps what the other
chose is only visible once the requests have actually been made.
"""

import re
from urllib.parse import parse_qs, urlparse

import pytest

from tests.factories import ProductFactory

pytestmark = pytest.mark.usefixtures("chromium")

TABLE_PAGE = "/django-tables2/"
BARE_TABLE_PAGE = "/django-tables2/bare/"
DESKTOP = {"width": 1440, "height": 900}
A4_WIDTH = 794


def _open(page, live_server, path):
    page.set_viewport_size(DESKTOP)
    page.goto(f"{live_server.url}{path}")
    # A click before Alpine wires a trigger follows its link instead.
    page.wait_for_function(
        "() => window.Alpine && Alpine.version"
        " && [...document.querySelectorAll('[x-data]')].every(el => el._x_dataStack)"
    )


def _query(page):
    return parse_qs(urlparse(page.url).query, keep_blank_values=True)


def _wait_for_query(page, expected):
    page.wait_for_url(
        lambda url: parse_qs(urlparse(url).query, keep_blank_values=True) == expected
    )


def _panel(page):
    return page.locator("#filters")


def _mark_the_document(page):
    page.evaluate("window.mvpProbe = true")


def _same_document(page):
    return page.evaluate("window.mvpProbe === true")


@pytest.fixture
def products(db):
    return ProductFactory.create_batch(15, status="published", is_featured=False)


@pytest.mark.django_db
class TestTheColumnSortOnATablePage:
    def test_a_sort_chosen_after_applying_a_filter_survives_clearing_it(
        self, page, live_server, products
    ):
        _open(page, live_server, TABLE_PAGE)
        _panel(page).locator("input[name=price_min]").fill("5")
        _panel(page).locator("button[type=submit]").click()
        _wait_for_query(page, {"price_min": ["5"]})

        page.locator("thead a").first.click()
        page.wait_for_url(lambda url: "sort=" in url)
        sort = _query(page)["sort"]
        _panel(page).locator(".mvp-filter-panel-foot a").click()

        _wait_for_query(page, {"sort": sort})

    def test_a_column_heading_sorts_the_table_without_loading_the_page(
        self, page, live_server, products
    ):
        _open(page, live_server, TABLE_PAGE)
        _mark_the_document(page)

        page.locator("thead a").first.click()

        page.wait_for_url(lambda url: "sort=" in url)
        assert _same_document(page)

    def test_a_search_keeps_the_column_sort(self, page, live_server, products):
        _open(page, live_server, f"{TABLE_PAGE}?sort=name")

        field = page.locator("#filterForm input[name=q]")
        field.fill("a")
        field.press("Enter")

        _wait_for_query(page, {"sort": ["name"], "q": ["a"]})


@pytest.mark.django_db
class TestPrintingATablePage:
    @pytest.mark.parametrize(
        "path", [TABLE_PAGE, BARE_TABLE_PAGE], ids=["toolbar", "bare"]
    )
    def test_every_row_is_in_the_printed_flow(self, page, live_server, path):
        ProductFactory.create_batch(30)
        page.set_viewport_size({"width": A4_WIDTH, "height": 900})
        page.goto(f"{live_server.url}{path}")
        page.emulate_media(media="print")

        printed = page.evaluate("""
            () => {
              const region = document.querySelector('.mvp-table-region');
              const rows = region.querySelectorAll('tbody tr:not(.mvp-table-filler)');
              const last = rows[rows.length - 1].getBoundingClientRect();
              return {
                rows: rows.length,
                hidden: region.scrollHeight - region.clientHeight,
                lastRowBottom: last.bottom + window.scrollY,
                pageBottom: document.documentElement.scrollHeight,
              };
            }
        """)

        assert printed["rows"] >= 25
        assert printed["hidden"] == 0
        assert printed["lastRowBottom"] <= printed["pageBottom"]

    def test_a_long_table_runs_on_to_more_sheets(self, page, live_server):
        ProductFactory.create_batch(60)
        page.set_viewport_size({"width": A4_WIDTH, "height": 900})
        page.goto(f"{live_server.url}{BARE_TABLE_PAGE}")

        sheets = len(re.findall(rb"/Type\s*/Page\b", page.pdf(format="A4")))

        assert sheets > 1


@pytest.mark.django_db
class TestATablePageIsOnThePage:
    def test_the_toolbar_and_heading_row_share_the_pages_ground(
        self, page, live_server, products
    ):
        _open(page, live_server, TABLE_PAGE)

        fills = page.evaluate("""
            () => {
              const fill = sel =>
                getComputedStyle(document.querySelector(sel)).backgroundColor;
              return {
                page: getComputedStyle(document.documentElement).backgroundColor,
                toolbar: fill('.mvp-table-toolbar'),
                heading: fill('.mvp-table-region thead tr'),
              };
            }
        """)

        assert fills["toolbar"] == fills["page"]
        assert fills["heading"] == fills["page"]
