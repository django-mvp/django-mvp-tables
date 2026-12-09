# FS-002 research

## Assumptions checked

Checked on 2026-12-09 by rendering the prototype's five component templates, copied unchanged from
the `prototype-table-component` branch, against `main`'s locked dependencies (django-mvp 0.47.0,
django-mvp-layout 0.4.1, django-cotton 2.9.0) with `tests.settings`, and by reading the installed
sources.

| Assumption | Result |
|---|---|
| The component renders a django-tables2 table with nothing declared inside it, and draws no part | Holds |
| A `c-vars` name with no default falls back to the page's context (bare pager reads `page_obj`) | Holds |
| A pager with no `page_obj` draws nothing | Holds |
| The pager's `param` names the page parameter (`new-page=2` in the links) | Holds |
| `height` reaches the layout | Holds |
| Two components on one page get distinct ids | Holds |
| A bare toolbar or filter panel with nothing to show draws nothing | Holds |
| The title bar draws a given title and count, and a bare one reads both from the page | Holds when the page has django-mvp's `page` context |
| The title bar renders on a page with no `page` context | **Fails**: `VariableDoesNotExist` for `page`, even with `title` given. FR-007 and D6 |
| Declared parts precede the rows in the page's source | Holds, which is why D3 and FR-023 exist |
| django-mvp's pager draws nothing for a single page | Holds (`num_pages > 1` in `cotton/mvp/page/list/footer.html`). The prototype's wrapping row is still drawn. D7 |
| The drawer closes with Escape and returns focus to its opener | Holds in django-mvp-layout's script (Escape handler, `opener.focus`) |
| The panel's Clear keeps the search and toolbar filters | Holds: django-mvp's `clear_panel_url` removes the panel's filter parameters only |
| A table view on `main` publishes `list_region_id`, `toolbar_fields`, `panel_fields`, `panel_applied_count`, `clear_panel_url`, `refinements` and `table_sort` | Holds. `table_filters_as` is not published on `main` (the prototype adds it to the view, which is #19's). The filter panel falls back to a drawer |
| `main`'s table page wraps its toolbar, table and pager in the `list_region_id` region | Holds (`table_view.html`) |
| django-mvp's `{% show_code %}` renders the demo's section with a live table and its source, without django-mvp-sphinx | Holds: the tag is in `mvp/templatetags/mvp.py` in django-mvp 0.47.0. The prototype's `cotton/demo/section.html` rendered on `main`'s dependencies |
| `main`'s demo data has what `/table/multiple/` reads (`is_featured`, the Kitchen and Garden categories) | Holds (`demo/models.py`, `seed_demo`) |
