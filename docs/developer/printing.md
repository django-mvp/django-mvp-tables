# Printing

A table page prints every row of the page being viewed, running across as many
sheets as it needs, with the heading and footer rows repeated on each.

A table fits the width of the paper with all of its columns. Its text and
padding get smaller, and every cell wraps, inside a word if it has to,
including a column that names `mvp-col-nowrap`. A table with many columns
reads better printed in landscape. To leave a column off the printout, name
`print:hidden` on each of its cells:

```python
class ProductTable(tables.Table):
    barcode = tables.Column(
        attrs={
            "th": {"class": "print:hidden"},
            "td": {"class": "print:hidden"},
            "tf": {"class": "print:hidden"},
        }
    )
```
