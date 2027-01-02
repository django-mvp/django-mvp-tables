# On a list page

On a django-mvp list page, put the component inside the list region and
empty the three blocks that draw the page's own toolbar, filter panel and pager, so
they are not drawn twice:

```django
{% block page.toolbar %}{% endblock page.toolbar %}
{% block page.side %}{% endblock page.side %}
{% block page.footer %}{% endblock page.footer %}
```

On a page that publishes `list_region_id`, the toolbar's form, the filters
applied, Clear and the pager replace that region only. Without it they navigate
by ordinary page loads.
