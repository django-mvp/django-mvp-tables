# The title bar

`c-mvp-tables.table.title-bar` draws the table's title, its row count and the
view's Add action. Bare, it reads the title, the count and the Add action from
the page. Given a `title` or a `result_count`, those win.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.title-bar title="Products" result_count="42">
    <c-slot name="badges"><span class="badge">Draft</span></c-slot>
    <c-slot name="actions"><c-button size="sm" text="Export" /></c-slot>
  </c-mvp-tables.table.title-bar>
</c-mvp-tables.table>
```

| Attribute or slot | Use |
| --- | --- |
| `title` | The heading. The page's title when not given, and empty on a page with none |
| `icon` | The icon name drawn before the title |
| `result_count` | The row count drawn beside the title. Nothing is drawn when there is none |
| `directory`, `create_form`, `create_modal_title` | What the Add action needs. Read from the page when not given |
| `class` | Extra classes on the bar |
| default slot | Markup after the title |
| `badges` slot | More badges, after the row count |
| `actions` slot | More buttons, before Add. They never replace it |

The Add action keeps the ids django-mvp gives its create dialog, so a page
supports one title bar.
