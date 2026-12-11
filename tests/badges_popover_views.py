"""Pages whose table holds a keywords column with more items than it shows."""

from django_tables2 import Table

from demo.samples.models import Sample
from mvp_tables.columns import BadgesColumn
from mvp_tables.views import MVPTableView


class KeywordsTable(Table):
    keywords = BadgesColumn(limit=2)

    class Meta:
        model = Sample
        fields = ("code", "keywords")


class KeywordsPageView(MVPTableView):
    """The table as the page's own table."""

    model = Sample
    table_class = KeywordsTable
    paginate_by = 25


class KeywordsComponentView(KeywordsPageView):
    """The table placed on the page through the table component."""

    template_name = "tests/keywords_component_page.html"
