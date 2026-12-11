"""The demo project's pages, asserted as rendered."""

# Everything in the demo fails quietly: an unresolvable component renders empty
# and a menu entry whose URL will not resolve is dropped from the tree.

import html
import inspect
import re

import pytest
from bs4 import BeautifulSoup
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.shortcuts import resolve_url
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from demo.samples.models import Sample
from demo.samples.tables import GALLERY, SampleTable
from demo.tables import ProductTable
from tests.factories import (
    CategoryFactory,
    KeywordFactory,
    PersonFactory,
    ProductFactory,
    SampleFactory,
)

# The address a page guarded by LoginRequiredMixin sends an anonymous visitor to.
SIGN_IN_URL = resolve_url(settings.LOGIN_URL)


class TestSignIn:
    def test_the_sign_in_page_renders(self, client, db) -> None:
        assert client.get(SIGN_IN_URL).status_code == 200

    def test_a_seeded_account_can_sign_in(self, client, django_user_model) -> None:
        django_user_model.objects.create_user(
            username="regular.user@example.com", password="password"
        )
        response = client.post(
            SIGN_IN_URL,
            {"username": "regular.user@example.com", "password": "password"},
        )
        assert response.status_code == 302
        assert "_auth_user_id" in client.session


@pytest.fixture
def signed_in_client(client, django_user_model):
    """The test client, signed in as the standard user."""
    client.force_login(
        django_user_model.objects.create_user(
            username="regular.user@example.com", password="password"
        )
    )
    return client


@pytest.fixture
def table_demo_page(signed_in_client) -> str:
    """The single-table demo page, fetched signed in."""
    ProductFactory.create_batch(3)
    return signed_in_client.get(reverse("djangotables2")).content.decode()


@pytest.mark.django_db
class TestTableDemoPage:
    def test_the_shell_wraps_it(self, table_demo_page: str) -> None:
        # A template that fails to extend the shell still returns 200.
        assert 'aria-label="Main navigation"' in table_demo_page

    def test_the_sidebar_links_the_demo_pages(self, table_demo_page: str) -> None:
        sidebar = table_demo_page.split('aria-label="Main navigation"', 1)[1]
        sidebar = sidebar.split("</nav>", 1)[0]
        for name in ("djangotables2", "table-multiple"):
            assert f'href="{reverse(name)}"' in sidebar

    def test_a_choice_is_kept_in_the_session_and_reset_clears_it(
        self, signed_in_client
    ) -> None:
        client = signed_in_client
        client.get(reverse("djangotables2"), {"fit": "content"})
        kept = client.get(reverse("djangotables2")).context["table_fit"]
        client.get(reverse("djangotables2"), {"reset": "1"})
        reset = client.get(reverse("djangotables2")).context["table_fit"]

        assert (kept, reset) == ("content", "screen")

    def test_a_configure_request_from_htmx_is_answered_with_the_page_itself(
        self, signed_in_client
    ) -> None:
        client = signed_in_client
        response = client.get(
            reverse("djangotables2"),
            {"rows": "none"},
            headers={"HX-Request": "true", "X-Table-Demo": "1"},
        )

        assert response.status_code == 200
        assert len(response.context["table"].rows) == 0


@pytest.mark.django_db
class TestTableDemoPageIds:
    @pytest.mark.parametrize("choices", [{}, {"filters": "beside"}])
    def test_no_id_repeats(self, signed_in_client, choices) -> None:
        ProductFactory.create_batch(3)
        signed_in_client.get(reverse("djangotables2"), choices)

        page = signed_in_client.get(reverse("djangotables2")).content.decode()

        ids = re.findall(r'\sid="([^"]+)"', page)
        assert sorted({found for found in ids if ids.count(found) > 1}) == []


@pytest.mark.django_db
class TestTableDemoPageInABrowser:
    # Only what a real browser can measure belongs here. A check that works on
    # rendered HTML goes in the class above, which cannot skip.

    def test_the_page_loads_without_a_console_error(
        self, chromium, live_server, page
    ) -> None:
        # A script that throws leaves the markup intact and the page broken.
        errors: list[str] = []
        page.on("pageerror", lambda exception: errors.append(str(exception)))

        page.goto(live_server.url + reverse("djangotables2"))

        assert errors == []


FLEET_ACCOUNTS = (
    {"is_staff": False, "is_superuser": False},
    {"is_staff": True, "is_superuser": False},
    {"is_staff": True, "is_superuser": True},
)


@pytest.fixture(params=FLEET_ACCOUNTS, ids=["regular", "staff", "super"])
def multiple_response(request, client, django_user_model):
    """The multiple-tables page, fetched as each of the three kinds of account."""
    for name in ("Kitchen", "Garden"):
        category = CategoryFactory(name=name)
        ProductFactory.create_batch(3, category=category, is_featured=True)
    ProductFactory.create_batch(8)
    user = django_user_model.objects.create_user(
        username="fleet@example.com", password="password", **request.param
    )
    client.force_login(user)
    return client.get(reverse("table-multiple"))


@pytest.fixture
def multiple_page(multiple_response) -> str:
    return multiple_response.content.decode()


@pytest.mark.django_db
class TestMultipleTablesPage:
    def test_it_responds_to_every_account(self, multiple_response) -> None:
        assert multiple_response.status_code == 200

    def test_the_view_hands_six_tables_to_the_page(self, multiple_response) -> None:
        names = ("low_stock", "recent", "featured", "catalogue", "kitchen", "garden")
        tables = [multiple_response.context[name] for name in names]
        assert all(isinstance(table, ProductTable) for table in tables)
        assert len({table.prefix for table in tables}) == 6

    def test_every_table_is_drawn(self, multiple_page: str) -> None:
        # Each example is drawn live and its source is shown escaped, so only a
        # live table is an element. Several examples place the same table.
        assert multiple_page.count("<table") == 8

    def test_the_sidebar_links_it(self, multiple_page: str) -> None:
        sidebar = multiple_page.split('aria-label="Main navigation"', 1)[1]
        sidebar = sidebar.split("</nav>", 1)[0]
        assert f'href="{reverse("table-multiple")}"' in sidebar

    def test_no_id_repeats(self, multiple_page: str) -> None:
        ids = re.findall(r'\sid="([^"]+)"', multiple_page)
        repeated = sorted({found for found in ids if ids.count(found) > 1})
        assert repeated == []


def repeated_ids(page: str) -> list[str]:
    """The ids that appear on the page more than once."""
    ids = re.findall(r'\sid="([^"]+)"', page)
    return sorted({found for found in ids if ids.count(found) > 1})


def sidebar_of(page: str) -> str:
    """The main navigation's markup."""
    sidebar = page.split('aria-label="Main navigation"', 1)[1]
    return sidebar.split("</nav>", 1)[0]


@pytest.fixture(params=FLEET_ACCOUNTS, ids=["regular", "staff", "super"])
def fleet_client(request, client, django_user_model):
    """The test client, signed in as each of the three kinds of account."""
    client.force_login(
        django_user_model.objects.create_user(
            username="fleet@example.com", password="password", **request.param
        )
    )
    return client


def make_sample(keywords: int = 2, contributors: int = 2) -> Sample:
    """A sample with the given number of keywords and contributors."""
    return SampleFactory(
        keywords=KeywordFactory.create_batch(keywords),
        contributors=PersonFactory.create_batch(contributors),
    )


@pytest.fixture
def debug_on(settings) -> None:
    """Run the test as the demo runs, with DEBUG on."""
    settings.DEBUG = True


@pytest.mark.django_db
class TestSamplesPages:
    def test_the_table_has_a_row_per_sample_and_no_id_repeats(
        self, fleet_client
    ) -> None:
        for _ in range(3):
            make_sample()

        response = fleet_client.get(reverse("samples"))

        assert response.status_code == 200
        assert len(response.context["table"].rows) == 3
        assert repeated_ids(response.content.decode()) == []

    def test_the_seeded_table_holds_a_row_per_sample(
        self, fleet_client, debug_on
    ) -> None:
        call_command("seed_samples", verbosity=0)

        response = fleet_client.get(reverse("samples"))

        table = response.context["table"]
        assert table.paginator.count == Sample.objects.count() > 25
        assert repeated_ids(response.content.decode()) == []

    def test_every_icon_is_named_and_every_badge_has_text(
        self, fleet_client, debug_on
    ) -> None:
        call_command("seed_samples", verbosity=0)

        response = fleet_client.get(reverse("samples"))

        soup = BeautifulSoup(response.content.decode(), "html.parser")
        pks = {str(pk) for pk in Sample.objects.values_list("pk", flat=True)}
        icons = soup.select("[role=img]")
        assert icons
        assert all(icon.get("aria-label") for icon in icons)
        assert not {icon["aria-label"] for icon in icons} & pks
        badges = soup.select(".badge")
        assert badges
        assert all(badge.get_text(strip=True) for badge in badges)

    def test_a_keyword_in_the_query_filters_the_rows(self, signed_in_client) -> None:
        keyword = KeywordFactory()
        tagged = SampleFactory(keywords=[keyword])
        SampleFactory()

        response = signed_in_client.get(reverse("samples"), {"keywords": keyword.pk})

        assert [row.record for row in response.context["table"].rows] == [tagged]

    @pytest.mark.parametrize("name", ["keywords", "contributors"])
    def test_the_toolbar_offers_a_filter_for_the_related_items(
        self, signed_in_client, name
    ) -> None:
        page = signed_in_client.get(reverse("samples")).content.decode()

        toolbar = BeautifulSoup(page, "html.parser").select_one(".mvp-table-toolbar")
        assert toolbar.select(f"[name={name}]")

    def test_a_person_in_the_query_filters_the_rows(self, signed_in_client) -> None:
        person = PersonFactory()
        collected = SampleFactory(contributors=[person])
        SampleFactory()

        response = signed_in_client.get(reverse("samples"), {"contributors": person.pk})

        assert [row.record for row in response.context["table"].rows] == [collected]

    def test_a_samples_page_renders_and_the_open_icon_leads_to_it(
        self, signed_in_client
    ) -> None:
        sample = make_sample()

        table_page = signed_in_client.get(reverse("samples")).content.decode()
        sample_page = signed_in_client.get(sample.get_absolute_url())

        soup = BeautifulSoup(table_page, "html.parser")
        icon_links = soup.select("a:has([role=img])")
        assert [link["href"] for link in icon_links][:1] == [sample.get_absolute_url()]
        assert sample_page.status_code == 200
        assert sample.code in sample_page.content.decode()

    def test_a_keyword_colour_that_is_not_hex_never_reaches_the_detail_page(
        self, signed_in_client
    ) -> None:
        keyword = KeywordFactory(color="red;x:0")
        sample = SampleFactory(keywords=[keyword])

        page = signed_in_client.get(sample.get_absolute_url()).content.decode()

        soup = BeautifulSoup(page, "html.parser")
        badge = soup.select_one("a.badge")
        assert badge.get_text(strip=True) == keyword.name
        assert "x:0" not in page

    def test_a_hex_keyword_colour_is_the_badge_colour_on_the_detail_page(
        self, signed_in_client
    ) -> None:
        keyword = KeywordFactory(color="#aa3300")
        sample = SampleFactory(keywords=[keyword])

        page = signed_in_client.get(sample.get_absolute_url()).content.decode()

        link = BeautifulSoup(page, "html.parser").select_one("a.badge")
        assert "--badge-color: #aa3300" in link["style"]
        assert link["href"] == f"{reverse('samples')}?keywords={keyword.pk}"

    def test_the_queries_do_not_grow_with_the_samples(self, signed_in_client) -> None:
        def queries() -> int:
            with CaptureQueriesContext(connection) as captured:
                signed_in_client.get(reverse("samples"))
            return len(captured)

        make_sample(keywords=3, contributors=3)
        queries()  # The first request fills caches that later requests reuse.
        one = queries()
        make_sample(keywords=3, contributors=3)
        make_sample(keywords=3, contributors=3)

        assert queries() == one

    def test_the_seed_command_is_repeatable(self, debug_on) -> None:
        call_command("seed_samples", verbosity=0)
        first = Sample.objects.count()
        call_command("seed_samples", verbosity=0)

        assert Sample.objects.count() == first > 0

    def test_the_seed_command_refuses_without_debug(self, settings) -> None:
        settings.DEBUG = False

        with pytest.raises(CommandError):
            call_command("seed_samples", verbosity=0)

        assert Sample.objects.count() == 0

    def test_exporting_the_table_writes_no_markup(self) -> None:
        for _ in range(3):
            make_sample()
        table = SampleTable(Sample.objects.prefetch_related("keywords", "contributors"))

        exported = [cell for row in table.as_values() for cell in row]

        assert exported
        assert [cell for cell in exported if "<" in str(cell)] == []

    def test_the_menu_reaches_the_table_and_the_options_page(
        self, signed_in_client
    ) -> None:
        page = signed_in_client.get(reverse("samples")).content.decode()

        for name in ("samples", "columns-gallery"):
            assert f'href="{reverse(name)}"' in sidebar_of(page)


def normalised(source: str) -> str:
    """The source with every run of whitespace collapsed to one space."""
    return " ".join(source.split())


@pytest.fixture
def gallery_response(signed_in_client):
    """The column options page, fetched signed in over a few seeded samples."""
    for _ in range(6):
        make_sample(keywords=5)
    return signed_in_client.get(reverse("columns-gallery"))


@pytest.mark.django_db
class TestColumnOptionsPage:
    def test_it_renders_every_option_group_table(self, gallery_response) -> None:
        page = gallery_response.content.decode()
        examples = [example for _, group in GALLERY for example in group]

        assert gallery_response.status_code == 200
        assert page.count("<table") == len(examples)

    def test_each_declaration_sits_beside_its_table(self, gallery_response) -> None:
        shown = [
            example
            for group in gallery_response.context["groups"]
            for example in group["examples"]
        ]
        page = html.unescape(gallery_response.content.decode())

        assert shown
        for example in shown:
            assert example["source"] in page

    def test_each_held_declaration_equals_the_tables_source(
        self, gallery_response
    ) -> None:
        # inspect.getsource is the independent expected value: the page holds
        # text, and the text has to stay the code it shows.
        declared = {
            example["id"]: example["source"]
            for group in gallery_response.context["groups"]
            for example in group["examples"]
        }
        for _, group in GALLERY:
            for _, _, table_class in group:
                expected = normalised(inspect.getsource(table_class))
                assert normalised(declared[table_class.__name__.lower()]) == expected

    def test_the_page_never_reads_source_when_asked_for(
        self, signed_in_client, monkeypatch
    ) -> None:
        make_sample()

        def refuse(*args, **kwargs):
            raise AssertionError("source was read at request time")

        monkeypatch.setattr(inspect, "getsource", refuse)

        assert signed_in_client.get(reverse("columns-gallery")).status_code == 200

    def test_no_id_repeats(self, gallery_response) -> None:
        assert repeated_ids(gallery_response.content.decode()) == []

    def test_a_projects_own_rule_on_a_value_class_is_shown(
        self, gallery_response
    ) -> None:
        page = html.unescape(gallery_response.content.decode())

        assert ".mvp-status-retracted" in page
        assert "demo/samples.css" in page
