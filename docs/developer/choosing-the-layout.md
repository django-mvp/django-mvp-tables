# Choosing the layout

A table page has two layouts:

| Layout | Template | The page |
| --- | --- | --- |
| `"fill"` (the default) | `table_view_fill.html` | The table sits straight on the page with no card. It meets the edges of the app shell, takes all the height under the app header and only its rows scroll. It ignores `table_fit` |
| `"card"` | `table_view.html` | The table sits in a card, which fits the screen or grows with its rows as [`table_fit`](fitting-the-screen.md#fitting-the-screen) says |

A project picks one layout for every table page in django-mvp's `MVP_CONFIG`:

```python
MVP_CONFIG = {
    "table": {
        "layout": "card",  # every table page draws its table in a card
    },
}
```

A view that wants the other layout for its own page sets `table_layout`:

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    table_layout = "fill"
```

The view's `table_layout` wins, then the setting, then `"fill"`. Any other value
raises `ImproperlyConfigured`, naming the setting or the view it came from. A
view that sets its own `template_name` renders that template whatever the
layout.

**A reusable app leaves `table_layout` unset**, so its table pages take the
layout of the project that installs it and match the project's own pages.
