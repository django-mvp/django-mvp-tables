"""The cells the package's columns draw, and the helpers they share."""

import django_tables2 as tables
import pytest
from bs4 import BeautifulSoup
from easy_icons.exceptions import IconNotFoundError

from demo.models import Product
from mvp_tables.columns import CellValues, ChoiceBadgeColumn, IconColumn
from tests.factories import ProductFactory


def bound_column(rows, **columns):
    """The bound ``value`` column of a table over ``rows``, and its first record."""

    class RowsTable(tables.Table):
        value = tables.Column(**columns)

    table = RowsTable(rows)
    return table.columns["value"], table.data[0]


class TestCellValues:
    class TestSetting:
        def test_a_constant_is_the_setting(self):
            assert CellValues.setting("success", "open") == "success"

        def test_none_is_no_setting(self):
            assert CellValues.setting(None, "open") is None

        def test_a_mapping_is_read_by_the_stored_value(self):
            assert CellValues.setting({"open": "success"}, "open") == "success"

        def test_a_mapping_is_read_by_the_string_of_the_stored_value(self):
            assert CellValues.setting({"1": "success"}, 1) == "success"

        def test_a_mapping_miss_is_none(self):
            assert CellValues.setting({"open": "success"}, "closed") is None

        def test_a_callable_takes_the_value(self):
            spec = lambda value: f"is-{value}"

            assert CellValues.setting(spec, "open") == "is-open"

        def test_a_callable_takes_any_combination_of_value_record_and_table(self):
            both = lambda record, table: (record, table)
            all_three = lambda value, record, table: (value, record, table)

            assert CellValues.setting(both, "v", record="r", table="t") == ("r", "t")
            assert CellValues.setting(all_three, "v", record="r", table="t") == (
                "v",
                "r",
                "t",
            )

    class TestStored:
        @pytest.mark.django_db
        def test_a_choice_field_gives_its_stored_value_not_its_label(self):
            product = ProductFactory(status="draft")
            column, record = bound_column([product], accessor="status")

            assert CellValues.stored(column, record, "Draft") == "draft"

        def test_a_row_with_no_such_value_gives_the_displayed_value(self):
            column, record = bound_column([{"other": 1}], accessor="value")

            assert CellValues.stored(column, record, "shown") == "shown"

        def test_any_other_error_reaches_the_developer(self):
            class Row:
                @property
                def value(self):
                    raise RuntimeError("not a missing value")

            column, record = bound_column([Row()], accessor="value")

            with pytest.raises(RuntimeError):
                CellValues.stored(column, record, "shown")

    class TestValueClass:
        def test_column_and_value_are_slugified_with_hyphens(self):
            column, _ = bound_column([{"value": 1}], accessor="value")

            assert CellValues.value_class(column, "in_review") == "mvp-value-in-review"

        def test_an_underscore_in_the_column_name_becomes_a_hyphen(self):
            class NamedTable(tables.Table):
                review_status = tables.Column()

            column = NamedTable([{"review_status": "x"}]).columns["review_status"]

            assert CellValues.value_class(column, "In Review") == (
                "mvp-review-status-in-review"
            )

        @pytest.mark.parametrize("empty", [None, ""])
        def test_an_empty_value_gives_no_class(self, empty):
            column, _ = bound_column([{"value": 1}])

            assert CellValues.value_class(column, empty) == ""

    class TestMergeAttrs:
        def test_the_columns_classes_come_first_in_td_and_th(self):
            merged = CellValues.merge_attrs(
                {"td": "a b", "th": "c"},
                {"td": {"class": "mine"}, "th": {"class": "theirs"}},
            )

            assert merged["td"]["class"] == "a b mine"
            assert merged["th"]["class"] == "c theirs"

        def test_every_other_attribute_of_the_developer_is_kept(self):
            merged = CellValues.merge_attrs(
                {"td": "a"},
                {"td": {"class": "mine", "data-x": "1"}, "tr": {"data-y": "2"}},
            )

            assert merged["td"]["data-x"] == "1"
            assert merged["tr"] == {"data-y": "2"}

        def test_no_attrs_gives_the_columns_classes(self):
            assert CellValues.merge_attrs({"td": "a", "th": "b"}, None) == {
                "td": {"class": "a"},
                "th": {"class": "b"},
            }

        def test_the_attrs_given_are_not_changed(self):
            attrs = {"td": {"class": "mine"}}

            CellValues.merge_attrs({"td": "a"}, attrs)

            assert attrs == {"td": {"class": "mine"}}

        def test_a_developers_alignment_replaces_the_columns(self):
            merged = CellValues.merge_attrs(
                {"td": "text-center shrink"}, {"td": {"class": "text-end extra"}}
            )

            assert merged["td"]["class"].split() == ["shrink", "text-end", "extra"]

        @pytest.mark.parametrize(
            ("columns", "theirs", "kept"),
            [
                ("mvp-col-nowrap", "mvp-col-wrap", ["mvp-col-wrap"]),
                ("mvp-col-wrap", "mvp-col-nowrap", ["mvp-col-nowrap"]),
            ],
        )
        def test_a_developers_wrap_class_replaces_the_columns(
            self, columns, theirs, kept
        ):
            merged = CellValues.merge_attrs({"td": columns}, {"td": {"class": theirs}})

            assert merged["td"]["class"].split() == kept

        def test_a_cell_part_stands_in_for_a_missing_td(self):
            merged = CellValues.merge_attrs({"td": "a"}, {"cell": {"class": "mine"}})

            assert merged["td"]["class"] == "a mine"

        def test_a_callable_class_gets_the_columns_classes_in_front(self):
            merged = CellValues.merge_attrs(
                {"td": "text-center shrink"},
                {"td": {"class": lambda record: f"row-{record}"}},
            )

            result = merged["td"]["class"](record=7, value="ignored")

            assert result == "text-center shrink row-7"

        def test_a_callable_class_naming_an_alignment_replaces_the_columns(self):
            merged = CellValues.merge_attrs(
                {"td": "text-center shrink"},
                {"td": {"class": lambda: "text-end"}},
            )

            assert merged["td"]["class"]().split() == ["shrink", "text-end"]


def cell(table, name="value", row=0):
    """The drawn cell of ``name`` in row ``row`` of ``table``, as a soup element."""
    html = str(table.rows[row].get_cell(name))
    return BeautifulSoup(html, "html.parser")


def icon_table(rows, **columns):
    """A table over ``rows`` with one ``IconColumn`` named ``value``."""

    class IconsTable(tables.Table):
        value = IconColumn(**columns)

    return IconsTable(rows)


class TestIconColumn:
    def test_a_fixed_icon_draws_on_every_row(self):
        table = icon_table([{"x": 1}, {"x": 2}], icon="view", label="Open")

        assert all(cell(table, row=n).select_one("i") for n in (0, 1))

    def test_a_fixed_icon_is_not_sortable(self):
        table = icon_table([{"x": 1}], icon="view", label="Open")

        assert not table.columns["value"].orderable

    def test_a_fixed_icon_sorts_when_the_developer_says_so(self):
        table = icon_table([{"x": 1}], icon="view", label="Open", orderable=True)

        assert table.columns["value"].orderable

    def test_a_fixed_icon_given_an_accessor_reads_it(self):
        table = icon_table([{"value": ""}], icon="view", label="Open", accessor="value")

        assert not cell(table).select_one("i")

    def test_a_mapped_value_draws_its_icon(self):
        table = icon_table([{"value": "open"}], icons={"open": "unlock"})

        assert cell(table).select_one("i")

    def test_a_value_the_mapping_lacks_draws_nothing(self):
        table = icon_table([{"value": "other"}], icons={"open": "unlock"})

        assert not cell(table).select_one("i")

    def test_the_mapping_is_read_by_the_stored_value_of_a_choice(self, db):
        class ProductsTable(tables.Table):
            status = IconColumn(icons={"draft": "edit"}, variant={"draft": "info"})

            class Meta:
                model = Product

        table = ProductsTable([ProductFactory(status="draft")])

        span = cell(table, "status").select_one("span")
        assert span.select_one("i")
        assert "mvp-status-draft" in span["class"]
        assert span["aria-label"] == "Draft"

    def test_a_boolean_maps_only_what_is_given(self, db):
        class ProductsTable(tables.Table):
            is_featured = IconColumn(icons={True: "check"})

            class Meta:
                model = Product

        table = ProductsTable(
            [ProductFactory(is_featured=True), ProductFactory(is_featured=False)]
        )

        assert cell(table, "is_featured", 0).select_one("i")
        assert not cell(table, "is_featured", 1).select_one("i")

    def test_the_icon_is_hidden_from_assistive_technology(self):
        table = icon_table([{"value": "open"}], icons={"open": "unlock"})

        span = cell(table).select_one("span")
        assert span.select_one("i")["aria-hidden"] == "true"
        assert span["role"] == "img"

    def test_the_name_and_tooltip_are_the_label_string(self):
        table = icon_table([{"value": "open"}], icons={"open": "unlock"}, label="Free")

        span = cell(table).select_one("span")
        assert span["aria-label"] == span["title"] == "Free"

    def test_the_label_may_be_a_mapping_of_stored_values(self):
        table = icon_table(
            [{"value": "open"}],
            icons={"open": "unlock"},
            label={"open": "Free to read"},
        )

        assert cell(table).select_one("span")["aria-label"] == "Free to read"

    def test_the_label_may_be_a_callable_of_value_record_and_table(self):
        table = icon_table(
            [{"value": "open", "n": 7}],
            icons={"open": "unlock"},
            label=lambda value, record: f"{value} {record['n']}",
        )

        assert cell(table).select_one("span")["aria-label"] == "open 7"

    def test_without_a_label_the_name_is_the_displayed_value(self):
        table = icon_table([{"value": "open"}], icons={"open": "unlock"})

        assert cell(table).select_one("span")["aria-label"] == "open"

    def test_without_a_label_a_fixed_icon_is_named_by_the_heading(self):
        table = icon_table([{"x": 1}], icon="view", verbose_name="Open sample")

        assert cell(table).select_one("span")["aria-label"] == "Open sample"

    def test_a_label_with_markup_is_escaped_in_the_name_and_the_tooltip(self):
        table = icon_table(
            [{"value": "open"}], icons={"open": "unlock"}, label='"><b>x</b>'
        )

        markup = str(table.rows[0].get_cell("value"))
        assert "<b>" not in markup
        assert cell(table).select_one("span")["title"] == '"><b>x</b>'

    def test_a_displayed_value_with_markup_is_escaped(self):
        table = icon_table([{"value": "<b>x</b>"}], icons={"<b>x</b>": "unlock"})

        assert "<b>" not in str(table.rows[0].get_cell("value"))

    def test_a_variant_constant_gives_the_text_class(self):
        table = icon_table([{"x": 1}], icon="view", label="Open", variant="success")

        assert "text-success" in cell(table).select_one("span")["class"]

    def test_a_variant_mapping_is_read_by_the_stored_value(self):
        table = icon_table(
            [{"value": "open"}, {"value": "shut"}],
            icons={"open": "unlock", "shut": "lock"},
            variant={"open": "success", "shut": "error"},
        )

        assert "text-error" in cell(table, row=1).select_one("span")["class"]

    def test_a_variant_callable_is_asked_for_each_row(self):
        table = icon_table(
            [{"value": "open"}],
            icons={"open": "unlock"},
            variant=lambda value: "warning" if value == "open" else None,
        )

        assert "text-warning" in cell(table).select_one("span")["class"]

    def test_no_variant_gives_no_text_class(self):
        table = icon_table([{"x": 1}], icon="view", label="Open")

        classes = cell(table).select_one("span")["class"]
        assert not [name for name in classes if name.startswith("text-")]

    @pytest.mark.parametrize("size", ["sm", "md", "lg"])
    def test_the_size_is_a_class(self, size):
        table = icon_table([{"x": 1}], icon="view", label="Open", size=size)

        assert f"mvp-icon-cell-{size}" in cell(table).select_one("span")["class"]

    def test_the_default_size_is_md(self):
        table = icon_table([{"x": 1}], icon="view", label="Open")

        assert "mvp-icon-cell-md" in cell(table).select_one("span")["class"]

    def test_an_icon_chosen_by_value_carries_the_value_class(self):
        table = icon_table([{"value": "in_review"}], icons={"in_review": "unlock"})

        assert "mvp-value-in-review" in cell(table).select_one("span")["class"]

    def test_a_fixed_icon_carries_no_value_class(self):
        table = icon_table([{"x": 1}], icon="view", label="Open")

        classes = cell(table).select_one("span")["class"]
        assert not [name for name in classes if name.startswith("mvp-value")]

    def test_linkify_makes_the_icon_the_link(self):
        table = icon_table(
            [{"value": "open"}],
            icons={"open": "unlock"},
            linkify=lambda: "/samples/1/",
        )

        link = cell(table).select_one("a")
        assert link["href"] == "/samples/1/"
        assert link.select_one("span i")

    def test_an_empty_linkify_result_with_empty_values_leaves_the_cell_empty(self):
        table = icon_table(
            [{"value": ""}],
            icons={"": "unlock"},
            empty_values=(None, ""),
            linkify=lambda value: None,
        )

        assert not cell(table).select_one("i")

    def test_the_cell_and_heading_are_centred_and_shrink(self):
        table = icon_table([{"x": 1}], icon="view", label="Open")

        column = table.columns["value"]
        for part in (column.attrs["td"], column.attrs["th"]):
            assert sorted(part["class"].split()) == ["mvp-col-shrink", "text-center"]

    def test_the_developers_classes_are_added_and_their_alignment_wins(self):
        table = icon_table(
            [{"x": 1}],
            icon="view",
            label="Open",
            attrs={"td": {"class": "text-end mine", "data-x": "1"}},
        )

        td = table.columns["value"].attrs["td"]
        assert sorted(td["class"].split()) == ["mine", "mvp-col-shrink", "text-end"]
        assert td["data-x"] == "1"

    def test_the_export_is_the_label(self):
        table = icon_table([{"value": "open"}], icons={"open": "unlock"}, label="Free")

        assert next(table.as_values()) == ["Value"]
        assert list(table.as_values())[1] == ["Free"]

    def test_the_export_without_a_label_is_the_displayed_value(self):
        table = icon_table([{"value": "open"}], icons={"open": "unlock"})

        assert list(table.as_values())[1] == ["open"]

    def test_the_export_is_never_markup(self):
        table = icon_table([{"x": 1}], icon="view", label="Open")

        assert "<" not in list(table.as_values())[1][0]

    @pytest.mark.parametrize("silently", [True, False])
    def test_an_unknown_icon_behaves_as_django_easy_icons_is_configured(
        self, settings, silently
    ):
        settings.EASY_ICONS_FAIL_SILENTLY = silently
        table = icon_table([{"x": 1}], icon="no-such-icon", label="Open")

        if silently:
            assert not cell(table).select_one("i")
        else:
            with pytest.raises(IconNotFoundError):
                cell(table)


def badge_table(rows, **columns):
    """A table over ``rows`` with one ``ChoiceBadgeColumn`` named ``value``."""

    class BadgesTable(tables.Table):
        value = ChoiceBadgeColumn(**columns)

    return BadgesTable(rows)


def products_table(rows, **columns):
    """A table over product rows with a ``ChoiceBadgeColumn`` on their status."""

    class ProductsTable(tables.Table):
        status = ChoiceBadgeColumn(**columns)

        class Meta:
            model = Product

    return ProductsTable(rows)


class TestChoiceBadgeColumn:
    def test_each_cell_is_one_badge_with_the_choices_label_as_text(self, db):
        table = products_table([ProductFactory(status="draft")])

        badges = cell(table, "status").select(".badge")
        assert len(badges) == 1
        assert badges[0].get_text(strip=True) == "Draft"

    def test_a_variants_mapping_colours_the_badge_by_the_stored_value(self, db):
        table = products_table(
            [ProductFactory(status="draft")], variants={"draft": "info"}
        )

        assert "badge-info" in cell(table, "status").select_one(".badge")["class"]

    def test_a_variants_callable_is_asked_for_each_row(self):
        table = badge_table(
            [{"value": "a"}, {"value": "b"}],
            variants=lambda value: "success" if value == "a" else "error",
        )

        assert "badge-success" in cell(table, row=0).select_one(".badge")["class"]
        assert "badge-error" in cell(table, row=1).select_one(".badge")["class"]

    def test_a_value_the_variants_lack_is_neutral(self):
        table = badge_table([{"value": "other"}], variants={"open": "success"})

        assert "badge-neutral" in cell(table).select_one(".badge")["class"]

    def test_no_variants_is_neutral(self):
        table = badge_table([{"value": "open"}])

        assert "badge-neutral" in cell(table).select_one(".badge")["class"]

    def test_a_mapped_icon_is_drawn_before_the_label_and_hidden(self):
        table = badge_table([{"value": "open"}], icons={"open": "unlock"})

        badge = cell(table).select_one(".badge")
        icon = badge.select_one("i")
        assert icon["aria-hidden"] == "true"
        assert icon.find_next_sibling("span").get_text() == "open"

    def test_a_value_the_icons_lack_draws_no_icon(self):
        table = badge_table([{"value": "other"}], icons={"open": "unlock"})

        assert not cell(table).select_one("i")

    def test_the_default_style_and_size_are_soft_and_sm(self):
        table = badge_table([{"value": "open"}])

        classes = cell(table).select_one(".badge")["class"]
        assert "badge-soft" in classes
        assert "badge-sm" in classes

    @pytest.mark.parametrize("style", ["outline", "dash", "ghost"])
    def test_the_style_is_a_class(self, style):
        table = badge_table([{"value": "open"}], style=style)

        assert f"badge-{style}" in cell(table).select_one(".badge")["class"]

    def test_a_solid_badge_has_no_style_class(self):
        table = badge_table([{"value": "open"}], style="solid")

        classes = cell(table).select_one(".badge")["class"]
        assert classes == ["badge", "badge-sm", "badge-neutral", "mvp-value-open"]

    @pytest.mark.parametrize("size", ["xs", "md", "lg"])
    def test_the_size_is_a_class(self, size):
        table = badge_table([{"value": "open"}], size=size)

        assert f"badge-{size}" in cell(table).select_one(".badge")["class"]

    def test_the_cell_and_heading_are_centred_by_default(self):
        table = badge_table([{"value": "open"}])

        column = table.columns["value"]
        assert "text-center" in column.attrs["td"]["class"].split()
        assert "text-center" in column.attrs["th"]["class"].split()

    @pytest.mark.parametrize("align", ["start", "end"])
    def test_align_moves_the_cell_and_heading_to_that_edge(self, align):
        table = badge_table([{"value": "open"}], align=align)

        column = table.columns["value"]
        for part in (column.attrs["td"], column.attrs["th"]):
            assert f"text-{align}" in part["class"].split()
            assert "text-center" not in part["class"].split()

    def test_the_developers_alignment_class_wins_over_align(self):
        table = badge_table(
            [{"value": "open"}],
            align="start",
            attrs={"td": {"class": "text-end mine"}},
        )

        classes = table.columns["value"].attrs["td"]["class"].split()
        assert "text-end" in classes
        assert "mine" in classes
        assert "text-start" not in classes

    def test_the_badge_carries_the_value_class(self, db):
        table = products_table([ProductFactory(status="draft")])

        assert "mvp-status-draft" in cell(table, "status").select_one(".badge")["class"]

    def test_sorting_is_by_the_stored_value(self, db):
        table = products_table(
            [ProductFactory(status="published"), ProductFactory(status="draft")]
        )
        table.order_by = "status"

        assert table.columns["status"].orderable
        assert [row.get_cell_value("status") for row in table.rows] == [
            "Draft",
            "Published",
        ]

    def test_an_empty_value_shows_the_columns_default_and_no_badge(self, db):
        table = products_table([ProductFactory(status=None)], default="none given")

        html = cell(table, "status")
        assert not html.select_one(".badge")
        assert html.get_text(strip=True) == "none given"

    def test_the_export_is_the_label(self, db):
        table = products_table([ProductFactory(status="draft")])

        header, row = list(table.as_values(exclude_columns=("id",)))[:2]
        assert row[header.index("Status")] == "Draft"

    def test_the_label_is_escaped(self):
        table = badge_table([{"value": "<script>alert(1)</script>"}])

        html = str(table.rows[0].get_cell("value"))
        assert "<script>" not in html
        assert "&lt;script&gt;" in html
