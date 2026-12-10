"""The popover of a keywords column, worked with in a real browser.

A popover sits in the top layer, out of the table's scrolling region, so where
it opens, whether it stays on the screen and what closes it are properties of a
laid-out page that only a browser can settle.
"""

import pytest

from tests.factories import KeywordFactory, SampleFactory

pytestmark = pytest.mark.usefixtures("chromium")

PAGES = {
    "page": "/tests/keywords-page/",
    "component": "/tests/keywords-component/",
}
VIEWPORTS = {
    "desktop": {"width": 1280, "height": 800},
    "phone": {"width": 390, "height": 844},
}
KEYWORD_COUNT = 6
OPEN_POPOVER = ".mvp-badges-popover:popover-open"

on_each_page = pytest.mark.parametrize("path", PAGES.values(), ids=list(PAGES))
at_each_width = pytest.mark.parametrize(
    "viewport", VIEWPORTS.values(), ids=list(VIEWPORTS)
)


@pytest.fixture
def samples(db):
    keywords = [KeywordFactory(name=f"Keyword {n}") for n in range(KEYWORD_COUNT)]
    return [SampleFactory(keywords=keywords) for _ in range(30)]


def open_popover(page, live_server, path, viewport):
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}{path}")
    page.locator("button[popovertarget]").first.click()
    page.wait_for_selector(OPEN_POPOVER)


def open_popover_from(page, live_server, path, button_style):
    """Open the popover from a button moved to ``button_style`` first."""
    page.set_viewport_size(VIEWPORTS["desktop"])
    page.goto(f"{live_server.url}{path}")
    page.evaluate(
        """(style) => {
            const button = document.querySelector("button[popovertarget]");
            button.style.cssText = style;
            button.click();
        }""",
        button_style,
    )
    page.wait_for_selector(OPEN_POPOVER)


class TestBadgesPopover:
    @on_each_page
    def test_activating_the_button_opens_the_popover_under_it_listing_every_item(
        self, page, live_server, samples, path
    ):
        open_popover(page, live_server, path, VIEWPORTS["desktop"])

        button = page.locator("button[popovertarget]").first.bounding_box()
        popover = page.locator(OPEN_POPOVER)
        box = popover.bounding_box()
        assert box["y"] >= button["y"] + button["height"]
        assert popover.locator(".badge").count() == KEYWORD_COUNT

    @on_each_page
    @at_each_width
    def test_the_popover_stays_inside_the_viewport(
        self, page, live_server, samples, path, viewport
    ):
        open_popover(page, live_server, path, viewport)

        box = page.locator(OPEN_POPOVER).bounding_box()
        assert box["x"] >= 0
        assert box["y"] >= 0
        assert box["x"] + box["width"] <= viewport["width"]
        assert box["y"] + box["height"] <= viewport["height"]

    @on_each_page
    def test_scrolling_closes_the_popover(self, page, live_server, samples, path):
        open_popover(page, live_server, path, VIEWPORTS["desktop"])

        page.evaluate(
            "() => { const r = document.querySelector('[role=region]');"
            " r.scrollTop = r.scrollHeight; }"
        )

        page.wait_for_selector(OPEN_POPOVER, state="detached")

    @on_each_page
    def test_escape_closes_the_popover(self, page, live_server, samples, path):
        open_popover(page, live_server, path, VIEWPORTS["desktop"])

        page.keyboard.press("Escape")

        page.wait_for_selector(OPEN_POPOVER, state="detached")

    @on_each_page
    def test_a_click_outside_closes_the_popover(self, page, live_server, samples, path):
        open_popover(page, live_server, path, VIEWPORTS["desktop"])

        page.mouse.click(2, 2)

        page.wait_for_selector(OPEN_POPOVER, state="detached")

    @on_each_page
    def test_a_button_at_the_left_edge_keeps_the_popover_on_the_screen(
        self, page, live_server, samples, path
    ):
        open_popover_from(
            page, live_server, path, "position: fixed; left: -40px; top: 100px"
        )

        assert page.locator(OPEN_POPOVER).bounding_box()["x"] >= 0

    @on_each_page
    def test_a_button_at_the_bottom_edge_keeps_the_popover_on_the_screen(
        self, page, live_server, samples, path
    ):
        open_popover_from(
            page,
            live_server,
            path,
            "position: fixed; left: 100px; top: calc(100vh - 30px)",
        )

        box = page.locator(OPEN_POPOVER).bounding_box()
        assert box["y"] + box["height"] <= VIEWPORTS["desktop"]["height"]

    @on_each_page
    def test_scrolling_inside_the_popover_leaves_it_open(
        self, page, live_server, samples, path
    ):
        open_popover(page, live_server, path, VIEWPORTS["desktop"])

        page.evaluate(
            "() => document.querySelector('.mvp-badges-popover:popover-open')"
            ".dispatchEvent(new Event('scroll'))"
        )

        assert page.locator(OPEN_POPOVER).count() == 1
