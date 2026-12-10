"""The samples table, a sample's page and the page of column options."""

from django.db.models import Count
from django_tables2 import RequestConfig
from mvp.views import MVPDetailView, MVPTemplateView

from demo.samples.filters import SampleFilter
from demo.samples.models import Sample
from demo.samples.tables import DECLARATIONS, GALLERY, VALUE_CLASS_RULE, SampleTable
from mvp_tables.views import MVPTableView


def samples_with_related():
    """Every sample, with its keywords and contributors fetched in two queries."""
    return Sample.objects.prefetch_related("keywords", "contributors")


class SampleTableView(MVPTableView):
    """The samples in a table, filtered by the toolbar and by a badge's link."""

    model = Sample
    table_class = SampleTable
    filterset_class = SampleFilter
    toolbar_filters = ["q", "status", "kind", "keywords", "contributors"]
    page_title = "Samples"
    paginate_by = 25

    def get_queryset(self):
        """Return the samples with their related items prefetched."""
        return samples_with_related()


class SampleDetailView(MVPDetailView):
    """One sample, where an icon column's link lands."""

    model = Sample
    template_name = "samples/detail.html"

    def get_queryset(self):
        """Return the samples with their related items prefetched."""
        return samples_with_related()

    def get_page_title(self):
        """Return the sample's code and name."""
        return f"{self.object.code} · {self.object.name}"


class ColumnsGalleryView(MVPTemplateView):
    """Every option of the three columns, each a live table beside its declaration."""

    template_name = "samples/gallery.html"
    page_title = "Icon and badge columns"
    page_lead = (
        "Three columns for django-tables2 tables: an icon, a choice as a badge, "
        "and a row's related items as badges. Each example is a live table with "
        "its declaration underneath."
    )

    def example_rows(self):
        """Pick one sample of each type, with as many keywords as possible.

        Every icon, colour and the +N fold then show in six rows.
        """
        rows = []
        for kind, _label in Sample.KIND_CHOICES:
            pick = (
                samples_with_related()
                .filter(kind=kind)
                .annotate(keyword_count=Count("keywords"))
                .order_by(
                    "-keyword_count" if len(rows) % 2 else "keyword_count", "code"
                )
                .first()
            )
            if pick:
                rows.append(pick)
        return rows

    def get_context_data(self, **kwargs):
        """Add each group of examples: a table and its declaration."""
        context = super().get_context_data(**kwargs)
        rows = self.example_rows()
        groups = []
        for group_title, examples in GALLERY:
            items = []
            for title, description, table_class in examples:
                name = table_class.__name__
                table = table_class(rows, prefix=f"{name.lower()}-")
                RequestConfig(self.request, paginate=False).configure(table)
                items.append(
                    {
                        "id": name.lower(),
                        "title": title,
                        "description": description,
                        "table": table,
                        "source": DECLARATIONS[name],
                    }
                )
            groups.append({"title": group_title, "examples": items})
        context["groups"] = groups
        context["value_class_rule"] = VALUE_CLASS_RULE
        return context
