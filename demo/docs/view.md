# Table view

`MVPTableView` serves a table page: a page whose content is one [table layout](layout/index.md). It is django-mvp's list view with django-tables2's `SingleTableMixin`.

## Declaring a view

Give it a model and a django-tables2 table class, and a title for the page:

```python
from mvp_tables.views import MVPTableView


class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    page_title = "Products"
```

Route it like any class-based view:

```python
path("products/", ProductTableView.as_view(), name="products")
```

That page has a title bar with the title and the row count, and the rows. Each setting below adds to it.

## Configuring it

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    filterset_class = ProductFilter
    # In the toolbar. The rest go in the filter panel.
    toolbar_filters = ["q", "status", "category"]
    table_filters_as = "drawer"  # or "beside"
    table_fit = "screen"  # or "content"
    paginate_by = 25
    show_create_action = True  # Add, in the title bar
    create_form_class = ProductForm  # Add opens this form in a dialog
    page_title = "Products"  # also the title bar's title
    page_eyebrow = "Catalogue"
    page_lead = "Every product, sortable by any column."
```

| Attribute | What it does to the page |
|---|---|
| `table_class`, `model` or `queryset` | the header row, the body and the footer row |
| `page_title` | the page's title and the title bar's title |
| `filterset_class` | the toolbar and the filter panel. No filterset, no filters and no filter panel. |
| `toolbar_filters` | which filters sit in the toolbar. The rest go in the filter panel. |
| `table_filters_as` | the filter panel as a `drawer` (the default) or `beside` the rows on a wide screen |
| `table_fit` | how the page meets the height of the screen. `screen` (the default) fits the whole card under the app header, so the page doesn't scroll and only the rows do, with the heading row and the pager in sight. `content` lets the card be as tall as its rows, so the page scrolls and the table doesn't. |
| `paginate_by` | the pager. Unset, no pager. |
| `show_create_action`, `create_form_class` | Add, in the title bar |
| `template_name` | the page template: see below |

### Page templates

Two page templates draw the same table. Only what it sits in changes.

| Template | Looks like | Choose it with |
|---|---|---|
| `table_view.html` | django-mvp's standard page: the table in a card, with the page's title in the card's title bar. The **Single table view** demo page. | the default |
| `table_view_fill.html` | the table straight on the page, filling it edge to edge, like an application screen. The page takes the card's background, so the table looks as it does in a card. Choose **Fills the page** for the Surface in the demo's Configure form. | `template_name = "table_view_fill.html"` |

## Using the components

The view's template declares the table components, and each fills itself from what the view provides. To change one, extend the template and override its block. Empty a block and the part is gone. What each component takes is on its own page under [](layout/index.md).

| Block | Holds |
|---|---|
| `page.title_bar` | `<c-mvp-tables.table.title-bar />` |
| `page.toolbar` | `<c-mvp-tables.table.toolbar />`, which brings the filter panel |
| `page.pager` | `<c-mvp-tables.table.pager />` |
| `page.table` | the whole table layout |
| `page.table_container` | what the table layout sits in: the card |

Name your template on the view:

```python
class ProductTableView(MVPTableView):
    ...
    template_name = "products/product_table.html"
```

Then override the blocks you want to change:

```html
{% extends "table_view.html" %}

{# Export next to Filters #}
{% block page.toolbar %}
  <c-mvp-tables.table.toolbar>
    <c-slot name="actions"><c-button size="sm" text="Export" href="?export=csv" /></c-slot>
  </c-mvp-tables.table.toolbar>
{% endblock %}

{# No title bar #}
{% block page.title_bar %}{% endblock %}
```

In the **Single table view** demo page, the Configure form's Parts section turns each part off and on this way.
