"""The cells the package's columns draw, and the helpers they share."""

import django_tables2 as tables
import pytest

from mvp_tables.columns import CellValues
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
