"""Tables placed on a page, worked with in a real browser.

Scrolling, the drawer's focus and the Tab order are properties of a laid-out
page, so only a browser can settle them. The demo's multiple-tables page holds
tables in a card, in a dialog and on the page. A test-only table view holds one
on a page that filters.
"""

from urllib.parse import parse_qs, urlparse

import pytest

from tests.factories import CategoryFactory, ProductFactory

pytestmark = pytest.mark.usefixtures("chromium")

MULTIPLE_PAGE = "/table/multiple/"
FILTERING_PAGE = "/tests/placed-table/"
DESKTOP = {"width": 1440, "height": 900}
PHONE = {"width": 390, "height": 844}

PART_SELECTORS = {
    "title-bar": ".mvp-table-title-bar",
    "toolbar": ".mvp-table-toolbar",
    "region": "[role=region]",
    "pager": ".mvp-table-pager",
}


def open_page(page, live_server, path, viewport=DESKTOP):
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}{path}")
    # A click before Alpine wires a trigger follows its link instead.
    page.wait_for_function(
        "() => window.Alpine && Alpine.version"
        " && [...document.querySelectorAll('[x-data]')].every(el => el._x_dataStack)"
    )


def query_of(page):
    return parse_qs(urlparse(page.url).query, keep_blank_values=True)


def row_count(page):
    """The rows that hold data, not the spacer row that keeps the footer low."""
    return page.evaluate(
        "[...document.querySelectorAll('[role=region] tbody tr')]"
        ".filter(row => row.innerText.trim() !== '').length"
    )


@pytest.fixture
def catalogue(db):
    kitchen = CategoryFactory(name="Kitchen")
    garden = CategoryFactory(name="Garden")
    ProductFactory.create_batch(20, category=kitchen, is_featured=True)
    ProductFactory.create_batch(20, category=garden)


@pytest.fixture
def products(db):
    ProductFactory.create_batch(4, name="Widget", status="published")
    ProductFactory.create_batch(8, status="draft")


@pytest.mark.django_db
class TestPlacedTables:
    def test_rows_scroll_inside_a_fixed_height_and_the_window_does_not(
        self, page, live_server, catalogue
    ):
        open_page(page, live_server, MULTIPLE_PAGE)
        measured = page.evaluate("""
            () => {
              const region = document
                .querySelector('#a-fixed-height [role=region]');
              region.scrollTop = region.scrollHeight;
              const box = region.getBoundingClientRect();
              const head = region.querySelector('thead tr').getBoundingClientRect();
              const foot = region.querySelector('tfoot tr').getBoundingClientRect();
              return {
                windowScroll: window.scrollY,
                scrolled: region.scrollTop,
                headAtTop: Math.abs(head.top - box.top) <= 2,
                footAtBottom: Math.abs(foot.bottom - box.bottom) <= 2,
              };
            }
        """)

        assert measured["scrolled"] > 0
        assert measured["windowScroll"] == 0
        assert measured["headAtTop"]
        assert measured["footAtBottom"]

    def test_a_wide_table_scrolls_inside_its_region_on_a_phone(
        self, page, live_server, products
    ):
        open_page(page, live_server, FILTERING_PAGE, PHONE)
        measured = page.evaluate("""
            () => {
              const region = document.querySelector('[role=region]');
              region.scrollLeft = region.scrollWidth;
              return {
                regionOverflows: region.scrollWidth > region.clientWidth,
                regionScrolled: region.scrollLeft > 0,
                pageOverflows:
                  document.documentElement.scrollWidth > window.innerWidth,
                tableOverflows: [...document.querySelectorAll('.mvp-table')]
                  .some(el => el.getBoundingClientRect().right > window.innerWidth),
              };
            }
        """)

        assert measured["regionOverflows"]
        assert measured["regionScrolled"]
        assert not measured["pageOverflows"]
        assert not measured["tableOverflows"]

    def test_the_demo_page_gains_no_sideways_scroll_on_a_phone(
        self, page, live_server, catalogue
    ):
        open_page(page, live_server, MULTIPLE_PAGE, PHONE)

        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        assert page.evaluate(
            "[...document.querySelectorAll('.mvp-table')]"
            ".every(el => el.getBoundingClientRect().right <= window.innerWidth)"
        )

    def test_paging_one_table_leaves_the_others_where_they_were(
        self, page, live_server, catalogue
    ):
        open_page(page, live_server, f"{MULTIPLE_PAGE}?low-sort=name")
        first_page = page.locator("#paged [role=region] tbody tr td").first.inner_text()

        page.locator("#paged .mvp-table-pager a[href*='new-page=2']").first.click()
        page.wait_for_url(lambda url: "new-page=2" in url)

        assert query_of(page)["low-sort"] == ["name"]
        assert (
            page.locator("#paged [role=region] tbody tr td").first.inner_text()
            != first_page
        )

    def test_searching_replaces_only_the_region_and_filters_the_rows(
        self, page, live_server, products
    ):
        open_page(page, live_server, FILTERING_PAGE)
        page.evaluate("window.mvpProbe = true")
        page.evaluate("document.querySelector('[role=region]').dataset.before = 'yes'")

        page.locator(".mvp-table-toolbar input[name=q]").fill("Widget")
        page.keyboard.press("Enter")
        page.wait_for_url(lambda url: "q=Widget" in url)
        page.wait_for_function(
            "() => !document.querySelector('[role=region]').dataset.before"
        )

        assert page.evaluate("window.mvpProbe === true")
        assert row_count(page) == 4

    def test_applying_panel_filters_filters_the_rows_and_counts_them(
        self, page, live_server, products
    ):
        open_page(page, live_server, FILTERING_PAGE)
        toggle = page.locator(".mvp-table-filter-toggle")
        toggle.first.click()
        panel = page.locator(".mvp-table-filter-panel")
        panel.locator("select[name=status]").select_option("published")
        panel.locator("button[type=submit]").click()
        page.wait_for_url(lambda url: "status=published" in url)

        assert row_count(page) == 4
        assert toggle.first.locator(".badge").inner_text().strip() == "1"

    def test_clearing_the_panel_keeps_the_search(self, page, live_server, products):
        open_page(page, live_server, f"{FILTERING_PAGE}?q=Widget&status=published")
        page.locator(".mvp-table-filter-toggle").first.click()

        page.locator(".mvp-table-filter-panel-foot a").click()
        page.wait_for_url(lambda url: "status" not in url)

        assert query_of(page) == {"q": ["Widget"]}

    @pytest.mark.parametrize("closer", ["button", "escape"])
    def test_the_drawer_closes_and_focus_returns_to_the_toggle(
        self, page, live_server, products, closer
    ):
        open_page(page, live_server, FILTERING_PAGE)
        toggle = page.locator(".mvp-table-filter-toggle").first
        panel = page.locator(".mvp-table-filter-panel")
        toggle.click()
        panel.locator("select[name=status]").wait_for(state="visible")

        if closer == "button":
            panel.locator("button[data-mvpl-close]").click()
        else:
            page.keyboard.press("Escape")

        panel.locator("select[name=status]").wait_for(state="hidden")
        assert page.evaluate(
            "(el) => document.activeElement === el", toggle.element_handle()
        )

    def test_tab_follows_reading_order_whatever_order_the_parts_were_written(
        self, page, live_server, products
    ):
        # The page writes the pager first and the title bar last.
        open_page(page, live_server, FILTERING_PAGE)
        page.evaluate("document.activeElement && document.activeElement.blur()")
        seen: list[str] = []
        for _ in range(80):
            page.keyboard.press("Tab")
            part = page.evaluate(
                """(parts) => {
                  for (const [name, selector] of Object.entries(parts)) {
                    if (document.activeElement.closest(selector)) return name;
                  }
                  return '';
                }""",
                PART_SELECTORS,
            )
            if part and (not seen or seen[-1] != part):
                seen.append(part)
            if part == "pager":
                break

        assert seen == ["title-bar", "toolbar", "region", "pager"]

    def test_a_table_in_a_dialog_fills_it_and_its_buttons_are_reachable(
        self, page, live_server, catalogue
    ):
        open_page(page, live_server, MULTIPLE_PAGE)
        page.get_by_role("button", name="Show featured products").click()
        dialog = page.locator("#featured_dialog")
        dialog.locator("[role=region]").wait_for(state="visible")

        filled = page.evaluate("""
            () => {
              const dialog = document.querySelector('#featured_dialog');
              const box = dialog.querySelector('.mvp-table').getBoundingClientRect();
              const frame = dialog.querySelector('.modal-box, dialog')
                .getBoundingClientRect();
              return Math.abs(box.width - frame.width) <= 2;
            }
        """)
        assert filled

        for _ in range(40):
            page.keyboard.press("Tab")
            if page.evaluate(
                "document.activeElement.closest('.mvp-table-title-bar') !== null"
            ):
                break
        assert page.evaluate(
            "document.activeElement.closest('.mvp-table-title-bar') !== null"
        )
        page.keyboard.press("Enter")
        dialog.locator("[role=region]").wait_for(state="hidden")
