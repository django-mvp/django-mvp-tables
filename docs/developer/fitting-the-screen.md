# Fitting the screen

`table_fit` on the view decides how the card meets the height of the screen, in
the `"card"` layout:

| `table_fit` | The page |
| --- | --- |
| `"screen"` (the default) | The card takes the height under the app header, so the page never scrolls and only the rows do, with the heading row and the pager in sight. The app footer is left out |
| `"content"` | The card is as tall as its rows, so the page scrolls and the table never does |

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    table_layout = "card"
    table_fit = "content"
```
