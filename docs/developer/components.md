# Components

| Component | Takes | Draws |
| --- | --- | --- |
| `c-mvp-tables.django-table` | `table`, `class`, `label`, `role` (default `region`) | The scrollable region around a django-tables2 table, with its heading and footer rows pinned. A table with no rows draws django-mvp's empty state in its body, from `empty_state`, `refinements`, `clear_refinements_url`, `directory`, `create_form` and `model_info`, read from the page when not passed |
| `c-mvp-tables.table` | `table`, `height`, `label`, `id`, `class`; the default slot holds the parts | A table and the parts declared inside it. It draws the table's shape and no surface of its own, so a card, a dialog or the page itself gives it one |
| `c-mvp-tables.table.title-bar` | `title`, `icon`, `class`, `result_count`, `directory`, `create_form`, `create_modal_title`; slots `badges`, `actions` and the default slot | The table's title, its row count and django-mvp's Add action. Without a `title` it reads the page's. Declared inside `c-mvp-tables.table` |
| `c-mvp-tables.table.toolbar` | `filter`, `search`, `class`; slot `actions` | The search, the toolbar filters, the filters applied and the Filters toggle, from the page's filterset. It adds the filter panel. With nothing to show it draws nothing |
| `c-mvp-tables.table.filter-panel` | `as`, `breakpoint`, `title`, `class`; slot `footer` and the default slot | The filterset's other fields with Apply and Clear, as a drawer or beside the rows. With no fields it draws nothing |
| `c-mvp-tables.table.pager` | `page_obj`, `param`, `class`; the default slot | The range shown and the way to the other pages, under the rows. With one page, no page or unpaged rows it draws nothing, not even an empty row |

Give `c-mvp-tables.django-table` a distinct `label` on any page with more than
one table.
