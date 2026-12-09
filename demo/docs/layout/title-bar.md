# Title bar

`<c-mvp-tables.table.title-bar>` is the bar at the top of a table: its title, the number of rows as a badge, and its buttons.

```html
<c-mvp-tables.table.title-bar />
```

Declared like this it fills itself from the page:

| It shows | From the page's |
|---|---|
| The title | `page` title, the view's `page_title` |
| The row count, as a badge | `result_count` |
| Add | the view's create action: `directory`, `create_form`, `create_modal_title` |

When the table has a filter panel but no toolbar, the title bar shows the Filters button instead.

## Attributes

| Attribute | What it does |
|---|---|
| `title` | The title, in place of the page's. |
| `icon` | An icon before the title, by name. |
| `class` | Extra classes on the bar. |

## Slots

| Slot | What it holds |
|---|---|
| default | Markup inside the heading, after the icon and the title. |
| `badges` | More badges, after the row count. |
| `actions` | More buttons, before Add. |

## Examples

A title of its own, with an icon:

```html
<c-mvp-tables.table.title-bar title="Low stock" icon="table" />
```

A badge and a button:

```html
<c-mvp-tables.table.title-bar title="Newest products">
  <c-slot name="badges"><span class="badge badge-sm">New</span></c-slot>
  <c-slot name="actions">
    <c-button size="sm" text="View all" href="/products/" />
  </c-slot>
</c-mvp-tables.table.title-bar>
```
