"""The demo project's pages, asserted as rendered."""

# Everything in the demo fails quietly: an unresolvable component renders empty
# and a menu entry whose URL will not resolve is dropped from the tree.

import re

import pytest
from django.conf import settings
from django.shortcuts import resolve_url
from django.urls import reverse

from demo.tables import ProductTable
from tests.factories import CategoryFactory, ProductFactory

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
