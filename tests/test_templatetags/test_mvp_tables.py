"""The template tags the table template pack draws each cell with."""

import django_tables2 as tables
import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import models
from django.test.utils import isolate_apps
from django.utils.safestring import SafeString

from demo.models import Product
from mvp_tables.badges import Badge
from mvp_tables.templatetags.mvp_tables import (
    column_alignment_class,
    region_swap,
    row_header_columns,
    table_parts,
)


class TestColumnAlignment:
    def _table_class(self):

        class AlignmentTable(tables.Table):
            action = tables.Column(orderable=False, empty_values=())
            undetermined = tables.Column(empty_values=())

            class Meta:
                model = Product
                fields = ("name", "price", "stock", "rating", "is_featured")

        return AlignmentTable

    def _table(self):
        """An AlignmentTable over an (empty) Product queryset, so
        ``table.data.model`` resolves to Product."""

        return self._table_class()(Product.objects.none())

    def _tag(self):

        return column_alignment_class

    @pytest.mark.django_db
    def test_text_field_is_leading(self):
        table = self._table()
        assert self._tag()(table.columns["name"], table) == "text-start"

    @pytest.mark.django_db
    def test_integer_field_is_trailing(self):
        table = self._table()
        assert self._tag()(table.columns["stock"], table) == "text-end"

    @pytest.mark.django_db
    def test_decimal_field_is_trailing(self):
        table = self._table()
        assert self._tag()(table.columns["price"], table) == "text-end"

    @isolate_apps("demo")
    def test_float_field_is_trailing(self):

        class Measurement(models.Model):
            weight = models.FloatField()

            class Meta:
                app_label = "demo"

        class MeasurementTable(tables.Table):
            class Meta:
                model = Measurement
                fields = ("weight",)

        table = MeasurementTable(Measurement.objects.none())
        assert self._tag()(table.columns["weight"], table) == "text-end"

    @pytest.mark.django_db
    def test_boolean_field_is_centred(self):
        table = self._table()
        assert self._tag()(table.columns["is_featured"], table) == "text-center"

    @pytest.mark.django_db
    def test_unresolvable_non_orderable_column_is_centred(self):
        table = self._table()
        assert self._tag()(table.columns["action"], table) == "text-center"

    @pytest.mark.django_db
    def test_unresolvable_orderable_column_gets_no_alignment(self):
        table = self._table()
        assert self._tag()(table.columns["undetermined"], table) == ""

    def test_no_model_gets_no_alignment(self):
        table = self._table_class()([{"name": "a", "price": "1"}])
        assert self._tag()(table.columns["name"], table) == ""


class TestRowHeaderColumns:
    def _table(self, declared=..., **meta):

        attrs = {
            "icon": tables.Column(),
            "name": tables.Column(),
            "Meta": type(
                "Meta", (), {} if declared is ... else {"row_headers": declared}
            ),
        }
        table_class = type("RowHeaderTable", (tables.Table,), attrs)
        return table_class([{"icon": "i", "name": "a"}])

    def _tag(self):

        return row_header_columns

    def test_a_table_declaring_nothing_has_no_row_headers(self):
        assert self._tag()(self._table()) == ()

    def test_a_table_with_no_meta_at_all_has_no_row_headers(self):

        class Bare(tables.Table):
            icon = tables.Column()

        assert self._tag()(Bare([{"icon": "i"}])) == ()

    def test_declared_names_are_returned_in_order(self):
        assert self._tag()(self._table(("name", "icon"))) == ("name", "icon")

    def test_a_single_name_may_be_given_as_a_string(self):
        assert self._tag()(self._table("icon")) == ("icon",)

    def test_a_list_is_accepted(self):
        assert self._tag()(self._table(["icon"])) == ("icon",)

    def test_an_unknown_name_is_refused(self):

        with pytest.raises(ImproperlyConfigured) as raised:
            self._tag()(self._table(("icon", "nonexistent")))
        message = str(raised.value)
        assert "nonexistent" in message

    def test_a_hidden_column_may_still_be_named(self):

        class Hidden(tables.Table):
            icon = tables.Column(visible=False)
            name = tables.Column()

            class Meta:
                row_headers = ("icon",)

        assert self._tag()(Hidden([{"icon": "i", "name": "a"}])) == ("icon",)


def marked(name, body=""):
    """Markup as a part draws it: the body between its pair of markers."""

    return f"<!--mvp-table:{name}-->{body}<!--/mvp-table-->"


def safe_parts(*parts):
    return SafeString("".join(parts))


def draw(written):
    """The slot arranged round the rows, as the component draws it."""

    arranged = table_parts(written)
    return arranged.head + "ROWS" + arranged.tail


class TestTableParts:
    def test_parts_in_any_order_come_out_in_one_order(self):
        written = safe_parts(
            marked("pager", "PAGER"),
            marked("filter-panel", "PANEL"),
            marked("toolbar", "TOOLBAR"),
            marked("title-bar", "TITLE"),
        )

        out = draw(written)

        positions = [out.index(text) for text in ("TITLE", "TOOLBAR", "PANEL", "PAGER")]
        assert positions == sorted(positions)

    def test_a_stray_element_stays_before_the_rows(self):
        written = safe_parts(
            marked("pager", "PAGER"),
            "<div>STRAY</div>",
            marked("title-bar", "TITLE"),
        )

        out = draw(written)

        assert out.index("STRAY") < out.index("TITLE") < out.index("PAGER")

    def test_head_and_tail_are_separated_by_the_rows_marker(self):
        written = safe_parts(marked("pager", "PAGER"), marked("title-bar", "TITLE"))

        arranged = table_parts(written)
        head, tail = arranged.head, arranged.tail

        assert "TITLE" in head and "PAGER" not in head
        assert "PAGER" in tail and "TITLE" not in tail

    def test_the_markers_are_not_left_in_the_output(self):
        written = safe_parts(
            marked("title-bar", marked("toggle-title-bar", "TOGGLE")),
            marked("toolbar", marked("toolbar-form", "FORM")),
            marked("filter-panel", marked("panel-form-open", "<form>")),
            marked("pager", "PAGER"),
        )

        assert "mvp-table" not in draw(written)

    def test_a_toolbar_written_before_the_title_bar_comes_after_it(self):
        written = safe_parts(marked("toolbar", "TOOLBAR"), marked("title-bar", "TITLE"))

        out = draw(written)

        assert out.index("TITLE") < out.index("TOOLBAR")

    def test_a_pager_written_before_the_panel_comes_after_it(self):
        written = safe_parts(marked("pager", "PAGER"), marked("filter-panel", "PANEL"))

        out = draw(written)

        assert out.index("PANEL") < out.index("PAGER")

    def test_the_toolbar_toggle_is_the_one_that_survives(self):
        written = safe_parts(
            marked("title-bar", marked("toggle-title-bar", "TITLETOGGLE")),
            marked("toolbar", marked("toggle-toolbar", "BARTOGGLE")),
            marked("filter-panel-auto", "PANEL"),
        )

        out = draw(written)

        assert "BARTOGGLE" in out
        assert "TITLETOGGLE" not in out

    def test_the_title_bar_toggle_survives_without_a_toolbar_toggle(self):
        written = safe_parts(
            marked("title-bar", marked("toggle-title-bar", "TITLETOGGLE")),
            marked("filter-panel", "PANEL"),
        )

        assert "TITLETOGGLE" in draw(written)

    def test_no_toggle_survives_without_a_filter_panel(self):
        written = safe_parts(
            marked("title-bar", marked("toggle-title-bar", "TITLETOGGLE")),
            marked("toolbar", marked("toggle-toolbar", "BARTOGGLE")),
        )

        out = draw(written)

        assert "TITLETOGGLE" not in out
        assert "BARTOGGLE" not in out

    def test_a_declared_panel_replaces_the_toolbars_own(self):
        written = safe_parts(
            marked("toolbar", "TOOLBAR"),
            marked("filter-panel-auto", "AUTOPANEL"),
            marked("filter-panel", "DECLAREDPANEL"),
        )

        out = draw(written)

        assert "DECLAREDPANEL" in out
        assert "AUTOPANEL" not in out

    def test_the_toolbars_own_panel_is_drawn_when_none_is_declared(self):
        written = safe_parts(
            marked("toolbar", "TOOLBAR"), marked("filter-panel-auto", "AUTOPANEL")
        )

        assert "AUTOPANEL" in draw(written)

    def test_the_panels_form_is_dropped_when_the_toolbar_drew_one(self):
        written = safe_parts(
            marked("toolbar", marked("toolbar-form", "TOOLBARFORM")),
            marked(
                "filter-panel",
                marked("panel-form-open", "<form>")
                + "FIELDS"
                + marked("panel-form-close", "</form>"),
            ),
        )

        out = draw(written)

        assert "FIELDS" in out
        assert "<form>" not in out
        assert "</form>" not in out

    def test_the_panels_form_is_kept_when_the_toolbar_drew_none(self):
        written = safe_parts(
            marked(
                "filter-panel",
                marked("panel-form-open", "<form>")
                + "FIELDS"
                + marked("panel-form-close", "</form>"),
            ),
        )

        out = draw(written)

        assert "<form>FIELDS</form>" in out

    def test_unsafe_text_is_escaped(self):
        out = draw("<script>alert(1)</script>")

        assert "<script>" not in out
        assert "&lt;script&gt;" in out

    def test_markup_marked_safe_is_not_escaped_again(self):
        out = draw(safe_parts(marked("title-bar", "<b>TITLE</b>")))

        assert "<b>TITLE</b>" in out

    def test_markers_in_unsafe_text_are_inert(self):
        out = draw(marked("pager", "PAGER") + "<i>first</i>")

        assert "&lt;!--mvp-table:pager--&gt;" in out

    def test_the_result_is_safe_markup(self):
        arranged = table_parts(
            safe_parts(marked("pager", "P"), marked("title-bar", "T"))
        )

        assert isinstance(arranged.head, SafeString)
        assert isinstance(arranged.tail, SafeString)

    def test_an_empty_slot_gives_nothing(self):
        assert draw("") == "ROWS"

    def test_a_close_marker_with_nothing_open_is_left_as_text(self):
        out = draw(SafeString("A<!--/mvp-table-->B"))

        assert "A" in out and "B" in out


class TestRegionSwap:
    def test_a_region_id_gives_the_four_attributes(self):
        out = region_swap("results")

        assert 'hx-boost="true"' in out
        assert 'hx-target="#results"' in out
        assert 'hx-select="#results"' in out
        assert 'hx-swap="outerHTML"' in out

    @pytest.mark.parametrize("region_id", ["", None])
    def test_no_region_id_gives_nothing(self, region_id):
        assert region_swap(region_id) == ""

    def test_the_id_is_escaped(self):
        out = region_swap('x"><script>')

        assert "<script>" not in out

    def test_the_result_is_safe_markup(self):
        assert isinstance(region_swap("results"), SafeString)


class TestBadgeClasses:
    @pytest.mark.parametrize(
        ("arguments", "expected"),
        [
            ("'success' 'soft' 'sm'", Badge.class_list("success", "soft", "sm")),
            ("'error' 'outline' 'lg'", Badge.class_list("error", "outline", "lg")),
            ("'info' 'solid' 'md'", Badge.class_list("info", "solid", "md")),
        ],
    )
    def test_the_tag_prints_the_class_list_a_badge_gives(
        self, render, arguments, expected
    ):
        markup = render(f"{{% load mvp_tables %}}{{% badge_classes {arguments} %}}")

        assert markup == expected
