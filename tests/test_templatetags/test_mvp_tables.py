"""The template tags the table template pack draws each cell with."""

import django_tables2 as tables
import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import models
from django.test.utils import isolate_apps

from demo.models import Product
from mvp_tables.templatetags.mvp_tables import (
    column_alignment_class,
    row_header_columns,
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
