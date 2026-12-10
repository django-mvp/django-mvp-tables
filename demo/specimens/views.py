"""PROTOTYPE: the samples table, a sample's page and the gallery of column options."""

import inspect
import textwrap

from django.db.models import Count

from django_tables2 import RequestConfig
from mvp.views import MVPDetailView, MVPTemplateView

from demo.specimens.filters import SampleFilter
from demo.specimens.models import Sample
from demo.specimens.tables import GALLERY, SampleTable
from mvp_tables.views import MVPTableView


def samples():
    return Sample.objects.prefetch_related("keywords", "contributors")


class SampleTableView(MVPTableView):
    model = Sample
    table_class = SampleTable
    filterset_class = SampleFilter
    toolbar_filters = ["q", "status", "kind", "keywords", "contributors"]
    page_title = "Samples"
    paginate_by = 25

    def get_queryset(self):
        return samples()


class SampleDetailView(MVPDetailView):
    model = Sample
    template_name = "specimens/detail.html"

    def get_queryset(self):
        return samples()

    def get_page_title(self):
        return f"{self.object.code} · {self.object.name}"


def table_source(table_class):
    """The table's declaration as it reads in tables.py, for the page to show."""
    return textwrap.dedent(inspect.getsource(table_class)).strip()


class ColumnsGalleryView(MVPTemplateView):
    template_name = "specimens/gallery.html"
    page_title = "Icon and badge columns"
    page_lead = (
        "Three columns for django-tables2 tables: an icon, a choice as a badge, "
        "and a row's related items as badges. Each example is a live table with "
        "its declaration underneath."
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # One sample of each type, with as many keywords as possible, so every
        # icon, colour and the +N fold show in six rows.
        rows = []
        for kind, _label in Sample.KIND_CHOICES:
            pick = (
                samples()
                .filter(kind=kind)
                .annotate(n=Count("keywords"))
                .order_by("-n" if len(rows) % 2 else "n", "code")
                .first()
            )
            if pick:
                rows.append(pick)
        groups = []
        for group_title, examples in GALLERY:
            items = []
            for i, (title, description, table_class) in enumerate(examples):
                prefix = f"{table_class.__name__.lower()}-"
                table = table_class(rows, prefix=prefix)
                RequestConfig(self.request, paginate=False).configure(table)
                items.append(
                    {
                        "id": table_class.__name__.lower(),
                        "title": title,
                        "description": description,
                        "table": table,
                        "source": table_source(table_class),
                    }
                )
            groups.append({"title": group_title, "examples": items})
        context["groups"] = groups
        return context
