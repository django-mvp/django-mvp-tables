# Table layout

`<c-mvp-tables.table>` is the table layout: the wrapper you give a django-tables2 table to. You declare the parts you want inside it, the same way a django-mvp card has a header because you put a `<c-card.header>` in it. A part you don't declare isn't there.

## The parts of a table

From top to bottom:

| Part | What it shows | Comes from |
|---|---|---|
| Title bar | the title, the row count, Add | [`c-mvp-tables.table.title-bar`](title-bar.md) |
| Toolbar | the search, the toolbar filters, the filters applied, Filters | [`c-mvp-tables.table.toolbar`](toolbar.md) |
| Header row | the column headings. Click one to sort. Stays in view. | the table's columns |
| Body | the rows. The only part that scrolls. | the table's data |
| Footer row | totals. Stays in view. | the columns' footers |
| Pager | "Showing 1–25 of 60" and the pages | [`c-mvp-tables.table.pager`](pager.md) |

The **filter panel** sits on the right, opened by the toolbar's Filters button. It is a drawer over the table, or a column beside the body on a wide table. The toolbar adds it for you. See [](filter-panel.md).

A **table** is the django-tables2 `Table` class you write, with its columns and data. A **table page** is a page whose content is one table layout, and the **table view** serves it: see [](../view.md).

## Building a table

Give the wrapper the table, then declare the parts you want:

```html
<c-mvp-tables.table>
  <c-mvp-tables.table.title-bar />
  <c-mvp-tables.table.toolbar />
  <c-mvp-tables.table.pager />
</c-mvp-tables.table>
```

Each part works with nothing set. It fills itself from the page's context, the way a table view's page provides the title, the row count, the filterset and the page of rows. A part with nothing to show isn't drawn. Each part goes to its own place on the layout's grid, so the order you write them in only sets the order the Tab key follows.

`<c-mvp-tables.table />` on its own is just the header row, the body and the footer row.

Customise a part only when it needs to differ. Attributes change what it shows, and slots add to it. Each part's page lists them.

### Attributes

| Attribute | What it does |
|---|---|
| `table` | The django-tables2 `Table` to draw. Defaults to the page's `table`. |
| `height` | A fixed height, such as `24rem`. The body scrolls inside it. Unset, the layout is as tall as its rows, or as tall as its card or dialog lets it be. |
| `label` | The accessible name of the scrolling body. Give each table on a page its own. |
| `id` | The layout's id. Generated when not given. |
| `class` | Extra classes on the root. |

The default slot holds the parts.

## Where it sits decides how it looks

The table layout draws its parts and the lines between them, and nothing round them: no background, border, corner radius or shadow. It takes its look from what you put it in.

| To get | Put it |
|---|---|
| A card | inside `<c-card>`, with nothing else in the card |
| A dialog | inside an empty `<c-modal content_class="p-0">` |
| A table on the page | straight on the page |
| A table filling the page | on the table view's fill template: see [](../view.md) |

The header row, the footer row and a pinned column need a solid background so the rows slide under them. They take it from `--mvp-table-surface`: the page's colour on a page, and base-100 in a card or a dialog. On any other surface, set that variable on the element you put the table in.

```html
<c-modal id="featured_dialog" size="xl" content_class="p-0">
  <c-mvp-tables.table :table="featured" label="Featured products">
    <c-mvp-tables.table.title-bar title="Featured products">
      <c-slot name="actions">
        <c-button size="sm" ghost text="Close" type="button" onclick="featured_dialog.close()" />
      </c-slot>
    </c-mvp-tables.table.title-bar>
  </c-mvp-tables.table>
</c-modal>
```

A card, a dialog and a table straight on the page are all on the **Multiple tables** demo page, each with its source.

```{toctree}
:hidden:

title-bar
toolbar
filter-panel
pager
```
