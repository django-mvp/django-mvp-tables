# Width and wrapping

A column says how it competes for width and treats its text by naming one or
more of these classes in its `attrs`:

```python
class ProductTable(tables.Table):
    name = tables.Column(attrs={"td": {"class": "mvp-col-grow"}})
    sku = tables.Column(attrs={"td": {"class": "mvp-col-shrink"}})
    description = tables.Column(
        attrs={"td": {"class": "mvp-col-wrap mvp-col-max-md"}}
    )
```

| Class | Effect |
| --- | --- |
| `mvp-col-grow` | Claims whatever width is left over once every other column has taken the width it needs. |
| `mvp-col-shrink` | Takes no more width than the column's own content needs, so a short code or date column never stretches to match a longer neighbour. |
| `mvp-col-wrap` | Lets a cell's text wrap onto more than one line instead of stretching the column to fit it on one. |
| `mvp-col-nowrap` | Keeps a cell's text on a single line rather than wrapping the row taller. On paper the cell wraps anyway, so that the column stays on the sheet. |
| `mvp-col-max-xs` | Stops a column at an `8rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-sm` | Stops a column at a `12rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-md` | Stops a column at a `16rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-lg` | Stops a column at a `24rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-xl` | Stops a column at a `32rem` maximum width once its text is allowed to wrap. |

Grow and shrink are opposites. Naming both on one column is a contradiction
the stylesheet does not settle for you, so choose one.

A table lays out with `table-layout: auto`, which settles each column's width
across every cell in it, heading included. A heading longer than anything in
the body wins, and `mvp-col-shrink` or `mvp-col-max-md` on the `td` alone then
looks like it did nothing. Where a column's heading is the long part, name the
class on both:

```python
sku = tables.Column(
    attrs={"td": {"class": "mvp-col-shrink"}, "th": {"class": "mvp-col-shrink"}}
)
```

The wrap classes are the exception. Headings wrap whatever the project default
says, so a column is never widened by its own title. Name `mvp-col-nowrap` on
the `th` yourself if a heading must stay on one line.
