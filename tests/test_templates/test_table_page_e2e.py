"""The table area owns its own scrolling, in a real browser.

A rendered-HTML test can only assert which classes are on which element.
The claim this feature makes is about *computed layout and scroll
behaviour* — that the window never scrolls, that the heading and footer
rows stay pinned against the scroll container as it scrolls, and that the
pagination bar stays reachable without scrolling the window — and only a
browser can settle that.

Both viewports run, and that is the point rather than a detail: at desktop
widths the shell's height comes from the sidebar beside the page, and below
the sidebar breakpoint it comes from the `100dvh` floor instead, since the
sidebar is a drawer there and contributes nothing. A regression in either
mechanism only shows up at the viewport that depends on it.
"""

import re

import pytest
from playwright.sync_api import expect

from tests.factories import ProductFactory

pytestmark = pytest.mark.usefixtures("chromium")

TABLE_PAGE = "/table/"
# The table straight on the page, with no title bar and no toolbar.
BARE_TABLE_PAGE = "/table/?surface=page&title_bar=off&toolbar=off"

VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "mobile": {"width": 390, "height": 844},
}

at_every_viewport = pytest.mark.parametrize(
    "viewport", VIEWPORTS.values(), ids=list(VIEWPORTS)
)

# More than one page (paginate_by=25 on DataTablesView), so the page has
# enough rows to overflow the table area at both viewports and pagination
# has a second page to link to.
PRODUCT_COUNT = 30


def _scroll_and_measure(page, url, viewport):
    """Load the table page, scroll its rows end to end, and report what the
    browser computed."""
    page.set_viewport_size(viewport)
    page.goto(url)
    return page.evaluate("""
        () => {
          const region = document.querySelector('[role="region"]');
          // The row, not the section. DaisyUI pins `thead tr` and `tfoot tr`
          // — the <thead> and <tfoot> boxes themselves stay with the table
          // and travel off-screen with it, so measuring those reports a
          // heading that scrolled away even while the visible one is pinned.
          const thead = region.querySelector('thead tr');
          const tfoot = region.querySelector('tfoot tr');
          const pagination = document.querySelector(
            'nav[aria-label="Navigation page results"]'
          );

          const before = window.scrollY;
          region.scrollTop = region.scrollHeight;

          const regionRect = region.getBoundingClientRect();
          const theadRect = thead.getBoundingClientRect();
          const tfootRect = tfoot ? tfoot.getBoundingClientRect() : null;
          const paginationRect = pagination
            ? pagination.getBoundingClientRect()
            : null;

          return {
            viewportHeight: window.innerHeight,
            documentHeight: document.documentElement.scrollHeight,
            scrollYBefore: before,
            scrollYAfter: window.scrollY,
            regionScrolled: Math.round(region.scrollTop),
            regionTop: Math.round(regionRect.top),
            regionBottom: Math.round(regionRect.bottom),
            theadTop: Math.round(theadRect.top),
            theadBottom: Math.round(theadRect.bottom),
            tfootTop: tfootRect ? Math.round(tfootRect.top) : null,
            tfootBottom: tfootRect ? Math.round(tfootRect.bottom) : null,
            paginationTop: paginationRect ? Math.round(paginationRect.top) : null,
            paginationBottom: paginationRect
              ? Math.round(paginationRect.bottom)
              : null,
          };
        }
    """)


class TestTheTableAreaOwnsItsScrolling:
    @pytest.mark.django_db
    @at_every_viewport
    def test_the_window_does_not_scroll(self, page, live_server, viewport):
        ProductFactory.create_batch(PRODUCT_COUNT)
        layout = _scroll_and_measure(page, f"{live_server.url}{TABLE_PAGE}", viewport)

        assert layout["scrollYBefore"] == 0
        assert layout["scrollYAfter"] == 0
        assert layout["documentHeight"] == layout["viewportHeight"]

    @pytest.mark.django_db
    @at_every_viewport
    def test_the_heading_row_stays_inside_the_table_area_after_scrolling(
        self, page, live_server, viewport
    ):
        ProductFactory.create_batch(PRODUCT_COUNT)
        layout = _scroll_and_measure(page, f"{live_server.url}{TABLE_PAGE}", viewport)

        # Nothing below this means anything if the rows never moved. An
        # earlier version of the layout let the window scroll instead, so
        # `scrollTop = scrollHeight` was a no-op and every pinning assertion
        # passed against an unscrolled table.
        assert layout["regionScrolled"] > 0, (
            "the table area did not scroll — pinning is untested"
        )
        # Sticky to the container's own top, not merely "somewhere on
        # screen" — a heading that scrolled off with the rows would still
        # be "on screen" by a looser check right up until it wasn't.
        assert layout["theadTop"] == layout["regionTop"]
        assert layout["theadBottom"] <= layout["regionBottom"]

    @pytest.mark.django_db
    @at_every_viewport
    def test_the_footer_row_stays_inside_the_table_area_after_scrolling(
        self, page, live_server, viewport
    ):
        ProductFactory.create_batch(PRODUCT_COUNT)
        layout = _scroll_and_measure(page, f"{live_server.url}{TABLE_PAGE}", viewport)

        assert layout["regionScrolled"] > 0, (
            "the table area did not scroll — pinning is untested"
        )
        assert layout["tfootBottom"] is not None, (
            "no footer rendered — this proves nothing"
        )
        assert layout["tfootBottom"] == layout["regionBottom"]
        assert layout["tfootTop"] >= layout["regionTop"]


class TestPaginationStaysReachable:
    @pytest.mark.django_db
    @at_every_viewport
    def test_pagination_controls_are_visible_without_scrolling(
        self, page, live_server, viewport
    ):
        ProductFactory.create_batch(PRODUCT_COUNT)
        layout = _scroll_and_measure(page, f"{live_server.url}{TABLE_PAGE}", viewport)

        assert layout["paginationTop"] is not None, (
            "no pagination rendered — this proves nothing"
        )
        assert layout["paginationTop"] >= 0
        assert layout["paginationBottom"] <= layout["viewportHeight"]


class TestTheFooterRowSitsAtTheBottom:
    @at_every_viewport
    @pytest.mark.django_db
    def test_a_few_rows_leave_the_footer_row_at_the_bottom_of_the_table_area(
        self, page, live_server, viewport
    ):
        ProductFactory.create_batch(3)
        page.set_viewport_size(viewport)
        page.goto(f"{live_server.url}{TABLE_PAGE}")
        edges = page.evaluate("""
            () => {
              const region = document.querySelector('[role="region"]');
              const bottom = el => Math.round(el.getBoundingClientRect().bottom);
              return {
                region: region.getBoundingClientRect().top + region.clientHeight,
                footerRow: bottom(region.querySelector('tfoot tr')),
                lastRow: bottom(
                  region.querySelector('tbody tr:not(.mvp-table-filler):last-of-type')
                    || region.querySelector('tbody tr')
                ),
              };
            }
        """)

        assert abs(edges["footerRow"] - edges["region"]) <= 1
        assert edges["lastRow"] < edges["footerRow"]


class TestTheRegionNamesTheEdgesWithCellsUnderThem:
    """The stylesheet shadows a pinned edge only while cells are scrolled under
    it, and reads which edges those are from classes the region sets."""

    @staticmethod
    def _open(page, live_server):
        ProductFactory.create_batch(PRODUCT_COUNT)
        page.set_viewport_size({"width": 900, "height": 700})
        page.goto(f"{live_server.url}{TABLE_PAGE}")
        return page.locator('[role="region"]')

    @pytest.mark.django_db
    def test_no_edge_is_named_before_the_table_scrolls(self, page, live_server):
        region = self._open(page, live_server)

        expect(region).not_to_have_class(re.compile(r"mvp-table-over-"))

    @pytest.mark.django_db
    def test_scrolling_down_names_the_top_edge_until_the_table_returns(
        self, page, live_server
    ):
        region = self._open(page, live_server)

        region.evaluate("el => el.scrollTo(0, 200)")
        expect(region).to_have_class(re.compile(r"\bmvp-table-over-top\b"))
        expect(region).not_to_have_class(re.compile(r"\bmvp-table-over-side\b"))

        region.evaluate("el => el.scrollTo(0, 0)")
        expect(region).not_to_have_class(re.compile(r"mvp-table-over-"))

    @pytest.mark.django_db
    def test_scrolling_sideways_names_the_side_edge(self, page, live_server):
        region = self._open(page, live_server)

        region.evaluate("el => el.scrollTo(200, 0)")
        expect(region).to_have_class(re.compile(r"\bmvp-table-over-side\b"))
        expect(region).not_to_have_class(re.compile(r"\bmvp-table-over-top\b"))


class TestAPageThatGrowsWithItsRows:
    @pytest.mark.django_db
    @at_every_viewport
    def test_the_page_scrolls_and_the_rows_do_not(self, page, live_server, viewport):
        ProductFactory.create_batch(PRODUCT_COUNT)
        page.set_viewport_size(viewport)
        page.goto(f"{live_server.url}{TABLE_PAGE}?fit=content")

        measured = page.evaluate("""
            () => {
              const region = document.querySelector('.mvp-table-region');
              return {
                hiddenRows: region.scrollHeight - region.clientHeight,
                pageOverflow: document.documentElement.scrollHeight
                  - window.innerHeight,
              };
            }
        """)

        assert measured["hiddenRows"] <= 1
        assert measured["pageOverflow"] > 0


class TestTheFilterPanelBesideTheTable:
    @pytest.mark.django_db
    def test_the_panel_is_the_height_of_the_rows(self, page, live_server):
        ProductFactory.create_batch(PRODUCT_COUNT)
        page.set_viewport_size(VIEWPORTS["desktop"])
        page.goto(f"{live_server.url}{TABLE_PAGE}?filters=beside")

        measured = page.evaluate("""
            () => {
              const box = (selector) => {
                const r = document.querySelector(selector).getBoundingClientRect();
                return {top: r.top, bottom: r.bottom, left: r.left, right: r.right};
              };
              return {
                panel: box('.mvp-table-filter-panel'),
                rows: box('.mvp-table-region'),
              };
            }
        """)

        assert measured["panel"]["top"] == pytest.approx(measured["rows"]["top"], abs=1)
        assert measured["panel"]["bottom"] == pytest.approx(
            measured["rows"]["bottom"], abs=1
        )
        assert measured["rows"]["right"] <= measured["panel"]["left"] + 1


# What is left of a sheet inside the browser's default margins, as print sees
# it. The portrait width is under the narrow-screen breakpoint, the landscape
# width is over it.
PAPER_WIDTHS = {"a4-portrait": 718, "a4-landscape": 1047}

at_every_paper_width = pytest.mark.parametrize(
    "width", PAPER_WIDTHS.values(), ids=list(PAPER_WIDTHS)
)


@pytest.mark.e2e
@pytest.mark.django_db
class TestPrintingAWideTable:
    """Paper can't scroll, so a column past the sheet's edge is lost."""

    @at_every_paper_width
    @pytest.mark.parametrize(
        "path", [TABLE_PAGE, BARE_TABLE_PAGE], ids=["card", "bare"]
    )
    def test_every_column_is_on_the_sheet(self, page, live_server, width, path):
        ProductFactory.create_batch(5)
        ProductFactory(barcode="1234567890" * 10, short_description="x" * 300)
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{path}")
        page.emulate_media(media="print")
        page.set_viewport_size({"width": width, "height": 900})

        printed = page.evaluate("""
            () => {
              const headings = [
                ...document.querySelectorAll('.mvp-table-region thead th'),
              ];
              return {
                columns: headings.length,
                rightmost: Math.max(
                  ...headings.map(th => th.getBoundingClientRect().right)
                ),
                sheet: document.documentElement.clientWidth,
              };
            }
        """)

        assert printed["columns"] == 16
        assert printed["rightmost"] <= printed["sheet"]

    @at_every_paper_width
    def test_a_row_header_is_printed_in_full(self, page, live_server, width):
        ProductFactory(name="A product with a name too long for one narrow column")
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{TABLE_PAGE}")
        page.emulate_media(media="print")
        page.set_viewport_size({"width": width, "height": 900})

        cell = page.locator(".mvp-table-region tbody th").first

        assert cell.evaluate("el => el.scrollWidth <= el.clientWidth")
        assert cell.evaluate("el => getComputedStyle(el).textOverflow") == "clip"
