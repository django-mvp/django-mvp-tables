"""The cells the package's columns draw, and the helpers they share."""

import django_tables2 as tables
import pytest
from bs4 import BeautifulSoup
from django.utils.translation import trans_real
from easy_icons.exceptions import IconNotFoundError

from demo.models import Product
from demo.samples.models import Sample
from mvp_tables.columns import BadgesColumn, CellValues, ChoiceBadgeColumn, IconColumn
from mvp_tables.templatetags.mvp_tables import column_alignment_class
from tests.factories import KeywordFactory, ProductFactory, SampleFactory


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


class TestTableLevelAttrs:
    @staticmethod
    def table_with(column):
        """A table whose ``Meta.attrs`` set a ``td`` class and attribute."""

        class AttrsTable(tables.Table):
            value = column

            class Meta:
                attrs = {"td": {"class": "tablewide", "data-t": "1"}}

        return AttrsTable([{"value": "open"}])

    def test_a_plain_column_keeps_the_tables_td_attrs(self):
        table = self.table_with(tables.Column())

        assert table.columns["value"].attrs["td"]["data-t"] == "1"

    def test_a_package_column_takes_its_td_attrs_from_its_own_attrs(self):
        column = IconColumn(
            icons={"open": "unlock"}, attrs={"td": {"class": "mine", "data-c": "2"}}
        )

        td = self.table_with(column).columns["value"].attrs["td"]

        assert (td["data-c"], "data-t" in td) == ("2", False)
        assert {"mine", "text-center"} <= set(td["class"].split())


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
        assert cell(table).get_text(strip=True) == ""

    @pytest.mark.parametrize("empty", ["", None])
    def test_an_empty_value_draws_nothing_not_the_tables_default(self, empty):
        table = icon_table([{"value": empty}], icons={"open": "unlock"})

        assert cell(table).get_text(strip=True) == ""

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

    @staticmethod
    def open_table(count=3):
        """A table of ``count`` products with a fixed icon and no label."""

        class OpenTable(tables.Table):
            open = IconColumn(icon="view", verbose_name="Open product")

            class Meta:
                model = Product
                fields = ()

        return OpenTable(ProductFactory.create_batch(count))

    @pytest.mark.django_db
    def test_a_fixed_icon_over_model_rows_is_named_by_the_heading_on_every_row(self):
        table = self.open_table()

        names = [cell(table, "open", row).select_one("span") for row in range(3)]

        assert [span["aria-label"] for span in names] == ["Open product"] * 3

    @pytest.mark.django_db
    def test_a_fixed_icon_over_model_rows_exports_the_heading_on_every_row(self):
        rows = list(self.open_table().as_values())

        assert rows[1:] == [["Open product"]] * 3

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
        table = icon_table(
            [{"value": "open"}], icon="view", label="Open", accessor="value"
        )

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
        assert "mvp-col-shrink" in column.attrs["td"]["class"].split()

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


def sample_table(samples, **columns):
    """A table over ``samples`` with a ``BadgesColumn`` on their keywords."""

    class SamplesTable(tables.Table):
        keywords = BadgesColumn(**columns)

        class Meta:
            model = Sample
            fields = ("keywords",)

    return SamplesTable(samples)


def sample_with(count, **fields):
    """A sample tagged with ``count`` keywords named ``Keyword 0``, ``Keyword 1`` ..."""
    keywords = [KeywordFactory(name=f"Keyword {n}", **fields) for n in range(count)]
    return SampleFactory(keywords=keywords)


def row_badges(html):
    """The badges drawn in the row itself, not those in the popover."""
    container = html.select_one(".mvp-badges")
    return [
        child
        for child in container.find_all(["span", "a"], recursive=False)
        if "badge" in child["class"]
    ]


class TestBadgesColumn:
    def test_each_item_is_a_badge_with_the_transforms_text_in_the_filters_order(
        self, db
    ):
        sample = sample_with(3)
        table = sample_table(
            [sample],
            transform=lambda keyword: keyword.name.upper(),
            filter=lambda keywords: keywords.order_by("-name"),
        )

        badges = row_badges(cell(table, "keywords"))
        assert [badge.get_text(strip=True) for badge in badges] == [
            "KEYWORD 2",
            "KEYWORD 1",
            "KEYWORD 0",
        ]

    def test_items_over_the_limit_are_folded_into_a_button_naming_the_rest(self, db):
        table = sample_table([sample_with(5)], limit=2)

        html = cell(table, "keywords")
        button = html.select_one("button.mvp-badges-more")
        assert len(row_badges(html)) == 2
        assert button.get_text(strip=True) == "+3"
        assert button["aria-label"].startswith("3 ")
        for name in ("Keyword 2", "Keyword 3", "Keyword 4"):
            assert name in button["aria-label"]
        assert "Keyword 0" not in button["aria-label"]

    def test_the_limit_is_three_by_default(self, db):
        html = cell(sample_table([sample_with(4)]), "keywords")

        assert len(row_badges(html)) == 3
        assert html.select_one("button.mvp-badges-more").get_text(strip=True) == "+1"

    def test_the_popover_lists_every_item_under_a_title_naming_the_row_and_column(
        self, db
    ):
        sample = sample_with(5)
        table = sample_table([sample], limit=2)

        html = cell(table, "keywords")
        popover = html.select_one("[popover]")
        listed = popover.select(":is(span, a).badge")
        assert len(listed) == 5
        title = popover.select_one(".mvp-badges-popover-title").get_text()
        assert str(sample) in title
        assert str(table.columns["keywords"].header) in title

    def test_the_more_label_and_the_title_go_through_translation(self, db):
        class Catalog:
            """A translation that marks what is asked of it."""

            def gettext(self, message):
                return {"{row} · {column}": "{column} of {row}"}.get(message, message)

            def ngettext(self, singular, plural, number):
                return f"[{number} -> {plural if number != 1 else singular}]"

        sample = sample_with(5)
        table = sample_table([sample], limit=2)
        trans_real._active.value = Catalog()
        try:
            html = cell(table, "keywords")
        finally:
            del trans_real._active.value

        popover = html.select_one("[popover]")
        title = popover.select_one(".mvp-badges-popover-title").get_text()
        assert title == f"{table.columns['keywords'].header} of {sample}"
        assert html.select_one("button.mvp-badges-more")["aria-label"].startswith(
            "[3 -> "
        )

    def test_the_button_opens_the_popover_by_its_id(self, db):
        html = cell(sample_table([sample_with(5)], limit=2), "keywords")

        popover = html.select_one("[popover]")
        button = html.select_one("button.mvp-badges-more")
        assert button["popovertarget"] == popover["id"]

    def test_no_limit_draws_every_item_and_no_button(self, db):
        html = cell(sample_table([sample_with(6)], limit=None), "keywords")

        assert len(row_badges(html)) == 6
        assert not html.select_one("button")
        assert not html.select_one("[popover]")

    def test_items_within_the_limit_draw_no_button(self, db):
        html = cell(sample_table([sample_with(3)], limit=3), "keywords")

        assert not html.select_one("button")

    def test_the_default_is_one_line(self, db):
        table = sample_table([sample_with(1)])

        classes = table.columns["keywords"].attrs["td"]["class"].split()
        assert "mvp-col-nowrap" in classes
        assert "mvp-col-wrap" not in classes
        container = cell(table, "keywords").select_one(".mvp-badges")
        assert "mvp-badges-wrap" not in container["class"]

    def test_wrap_lets_the_badges_wrap(self, db):
        table = sample_table([sample_with(1)], wrap=True)

        classes = table.columns["keywords"].attrs["td"]["class"].split()
        assert "mvp-col-wrap" in classes
        assert "mvp-col-nowrap" not in classes
        container = cell(table, "keywords").select_one(".mvp-badges")
        assert "mvp-badges-wrap" in container["class"]

    def test_a_developers_wrap_class_replaces_the_columns(self, db):
        table = sample_table(
            [sample_with(1)], attrs={"td": {"class": "mvp-col-wrap extra"}}
        )

        classes = table.columns["keywords"].attrs["td"]["class"].split()
        assert sorted(classes) == ["extra", "mvp-col-wrap"]

    def test_linkify_item_makes_each_badge_a_link_in_the_row_and_the_popover(self, db):
        table = sample_table(
            [sample_with(5)],
            limit=2,
            linkify_item=lambda record: f"/keywords/{record.pk}/",
        )

        html = cell(table, "keywords")
        assert all(badge.name == "a" for badge in row_badges(html))
        popover = html.select_one("[popover]")
        links = popover.select("a.badge")
        assert len(links) == 5
        assert all(link["href"].startswith("/keywords/") for link in links)

    def test_without_linkify_item_a_badge_is_not_a_link(self, db):
        html = cell(sample_table([sample_with(2)]), "keywords")

        assert not html.select_one("a")

    def test_a_variant_colours_every_badge(self, db):
        html = cell(sample_table([sample_with(2)], variant="info"), "keywords")

        assert all("badge-info" in badge["class"] for badge in row_badges(html))

    def test_a_variant_callable_takes_the_item(self, db):
        table = sample_table(
            [sample_with(2)],
            variant=lambda keyword: "error" if keyword.name.endswith("0") else "info",
        )

        first, second = row_badges(cell(table, "keywords"))
        assert "badge-error" in first["class"]
        assert "badge-info" in second["class"]

    def test_a_color_tints_the_badge_and_wins_over_the_variant(self, db):
        sample = sample_with(1, color="#ff8800")
        html = cell(
            sample_table(
                [sample],
                variant="info",
                color=lambda keyword: keyword.color or None,
            ),
            "keywords",
        )

        badge = row_badges(html)[0]
        assert "--badge-color: #ff8800" in badge["style"]
        assert "badge-info" not in badge["class"]

    def test_a_color_that_returns_nothing_falls_back_to_the_variant(self, db):
        html = cell(
            sample_table(
                [sample_with(1)],
                variant="info",
                color=lambda keyword: keyword.color or None,
            ),
            "keywords",
        )

        badge = row_badges(html)[0]
        assert "badge-info" in badge["class"]
        assert not badge.has_attr("style")

    def test_a_color_that_is_not_a_hex_colour_is_dropped(self, db):
        html = cell(
            sample_table(
                [sample_with(1)],
                variant="info",
                color=lambda keyword: "red; background: url(x)",
            ),
            "keywords",
        )

        badge = row_badges(html)[0]
        assert not badge.has_attr("style")
        assert "badge-info" in badge["class"]

    def test_an_icon_is_drawn_before_each_items_text_and_hidden(self, db):
        html = cell(sample_table([sample_with(2)], icon="unlock"), "keywords")

        for badge in row_badges(html):
            icon = badge.select_one("i")
            assert icon["aria-hidden"] == "true"
            assert icon.find_next_sibling("span") is not None

    def test_an_icon_callable_takes_the_item(self, db):
        table = sample_table(
            [sample_with(2)],
            icon=lambda keyword: "unlock" if keyword.name.endswith("0") else None,
        )

        first, second = row_badges(cell(table, "keywords"))
        assert first.select_one("i")
        assert not second.select_one("i")

    def test_the_default_style_and_size_are_soft_and_sm(self, db):
        html = cell(sample_table([sample_with(1)]), "keywords")

        classes = row_badges(html)[0]["class"]
        assert "badge-soft" in classes
        assert "badge-sm" in classes

    def test_the_style_and_size_are_classes(self, db):
        html = cell(
            sample_table([sample_with(5)], limit=1, style="outline", size="lg"),
            "keywords",
        )

        for badge in html.select(":is(span, a).badge"):
            assert "badge-outline" in badge["class"]
            assert "badge-lg" in badge["class"]

    def test_the_badges_are_aligned_to_the_start_of_the_column(self, db):
        sample_with(1)
        table = sample_table(Sample.objects.all())
        column = table.columns["keywords"]

        declared = column.attrs["td"]["class"].split()
        assert not {"text-center", "text-end"} & set(declared)
        assert column_alignment_class(column, table) == "text-start"

    def test_a_row_with_no_items_shows_the_default(self, db):
        table = sample_table([SampleFactory()], default="no keywords")

        html = cell(table, "keywords")
        assert html.get_text(strip=True) == "no keywords"
        assert not html.select_one(".badge")

    def test_the_export_is_every_item_comma_separated(self, db):
        table = sample_table([sample_with(5)], limit=2)

        header, row = list(table.as_values())[:2]
        assert row[header.index("Keywords")] == (
            "Keyword 0, Keyword 1, Keyword 2, Keyword 3, Keyword 4"
        )

    def test_the_export_honours_transform_and_filter(self, db):
        table = sample_table(
            [sample_with(3)],
            transform=lambda keyword: keyword.name.lower(),
            filter=lambda keywords: keywords.order_by("-name"),
        )

        header, row = list(table.as_values())[:2]
        assert row[header.index("Keywords")] == "keyword 2, keyword 1, keyword 0"

    def test_popover_ids_are_unique_across_rows(self, db):
        table = sample_table([sample_with(5), sample_with(5)], limit=1)

        ids = [
            cell(table, "keywords", row).select_one("[popover]")["id"]
            for row in range(2)
        ]
        assert len(set(ids)) == 2

    def test_popover_ids_are_unique_across_two_tables_on_one_page(self, db):
        samples = [sample_with(5)]

        ids = [
            cell(sample_table(samples, limit=1), "keywords").select_one("[popover]")[
                "id"
            ]
            for _ in range(2)
        ]
        assert len(set(ids)) == 2

    def test_a_filter_that_leaves_no_items_shows_the_default(self, db):
        table = sample_table(
            [sample_with(2)], default="no keywords", filter=lambda items: items.none()
        )

        html = cell(table, "keywords")
        assert html.get_text(strip=True) == "no keywords"
        assert not html.select_one(".badge")

    def test_a_popover_id_has_no_space_when_the_column_name_has_one(self, db):
        class SamplesTable(tables.Table):
            class Meta:
                model = Sample
                fields = ()

        table = SamplesTable(
            [sample_with(5)],
            extra_columns=[("my keywords", BadgesColumn(accessor="keywords", limit=1))],
        )

        popover_id = cell(table, "my keywords").select_one("[popover]")["id"]
        assert " " not in popover_id

    def test_a_popover_id_is_a_valid_name_for_the_column(self, db):
        html = cell(sample_table([sample_with(5)], limit=1), "keywords")

        popover_id = html.select_one("[popover]")["id"]
        assert popover_id.startswith("mvp-more-")
        assert "keywords" in popover_id
        assert " " not in popover_id

    def test_a_table_over_dictionaries_renders_and_names_no_other_value(self, db):
        keywords = sample_with(5).keywords.all()

        class DictsTable(tables.Table):
            tags = BadgesColumn(limit=2)

        table = DictsTable([{"tags": keywords, "secret": "do not show"}])

        html = cell(table, "tags")
        assert not hasattr(table.data[0], "pk")
        assert len(row_badges(html)) == 2
        popover = html.select_one("[popover]")
        title = popover.select_one(".mvp-badges-popover-title").get_text()
        assert "secret" not in title
        assert "do not show" not in title
        assert str(table.columns["tags"].header) in title

    def test_the_text_of_an_item_is_escaped(self, db):
        keyword = KeywordFactory(name="<script>alert(1)</script>")
        table = sample_table([SampleFactory(keywords=[keyword])])

        html = str(table.rows[0].get_cell("keywords"))
        assert "<script>" not in html
        assert "&lt;script&gt;" in html

    def test_an_address_is_escaped(self, db):
        table = sample_table(
            [sample_with(1)], linkify_item=lambda record: '/x/"><script>'
        )

        html = str(table.rows[0].get_cell("keywords"))
        assert "<script>" not in html
