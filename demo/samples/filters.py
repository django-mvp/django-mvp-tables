"""The samples table's filters, which a keyword or person badge links to."""

import django_filters
from mvp.filters import SearchFilter
from mvp_forms.widgets import TomSelectMultiple

from demo.samples.models import Keyword, Person, Sample


class SampleFilter(django_filters.FilterSet):
    """Search and filter the samples by status, type, keyword and collector."""

    q = SearchFilter(fields=["code", "name", "keywords__name", "contributors__name"])
    status = django_filters.MultipleChoiceFilter(
        choices=Sample.STATUS_CHOICES,
        label="Status",
        widget=TomSelectMultiple(counted=True, none_text="Status"),
    )
    kind = django_filters.MultipleChoiceFilter(
        choices=Sample.KIND_CHOICES,
        label="Type",
        widget=TomSelectMultiple(counted=True, none_text="Type"),
    )
    keywords = django_filters.ModelMultipleChoiceFilter(
        queryset=Keyword.objects.all(),
        label="Keyword",
        widget=TomSelectMultiple(counted=True, none_text="Keyword"),
    )
    contributors = django_filters.ModelMultipleChoiceFilter(
        queryset=Person.objects.all(),
        label="Collected by",
        widget=TomSelectMultiple(counted=True, none_text="Collected by"),
    )

    class Meta:
        model = Sample
        fields: list[str] = []
