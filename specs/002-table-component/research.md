# FS-002 research

## Assumptions checked

Checked on 2026-12-09 by rendering the prototype's five component templates, copied unchanged from
the `prototype-table-component` branch, against `main`'s locked dependencies (django-mvp 0.47.0,
django-mvp-layout 0.4.1, django-cotton 2.9.0) with `tests.settings`, and by reading the installed
sources.

| Assumption | Result |
|---|---|
| The component renders a django-tables2 table with nothing declared inside it, and draws no part | Holds |
| A `c-vars` name with no default falls back to the page's context (bare pager reads `page_obj`) | Holds with Cotton's context isolation off. With it on, nothing is read from the page |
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

## Planning notes, answered

| Note | Answer |
|---|---|
| The prototype | **Adopted.** Its five component templates, the stylesheet sections "The table layout" to "The filter panel", `/table/multiple/` (template, section component, view, route, menu entry) are ported at the same paths and cleaned to this repository's standards. The look is not redrawn. |
| Shared piece 1: parts fill themselves from the page through `c-vars` names with no default | **Adopted.** Every part declares the page values it reads as bare `c-vars` names, and the README's "Reading the page" section states the rule once. D6 (a page with no `page` context) is met in the title bar by reading the heading with `{% firstof %}` over `title` and a guarded `page.title_args.title`, never a filter argument. |
| Shared piece 2: one Filters toggle whose position follows the parts | **Adopted.** The title bar and the toolbar each wrap their toggle in a marker. The component's part arranger keeps one: the toolbar's, else the title bar's, and none when no filter panel is declared (FR-017). The prototype's CSS rule that hides one of two is dropped. |
| Shared piece 3: one definition of the htmx region-swap attributes | **Adopted.** One template tag, `{% region_swap list_region_id %}`, prints the four attributes (`hx-boost`, `hx-target`, `hx-select`, `hx-swap`). htmx inherits them, so one element carrying them covers the links and forms inside it: the toolbar's form, a wrapper round the filters applied, the pager's own row when it draws django-mvp's pager, and a wrapper round Clear. A developer's own buttons in the toolbar's `actions` slot are never inside one, so their links are not boosted. `hx-select-oob` for the filter panel is **not carried**: on `main` the table page's panel sits outside the swapped region, while here the panel is part of the component, inside the region, so it is swapped with it. |
| Tab order (D3) | **Adopted: the component arranges the rendered parts.** Cotton renders `{{ slot }}` to one string before the component's template runs, so the component cannot reorder parts by itself and CSS cannot change Tab order. Each part wraps its output in a marker comment naming where it belongs (`head`: title bar, toolbar; `tail`: filter panel, pager). A template filter splits the slot string on the markers, and the component draws head, then the page area, then tail. Considered and rejected: named slots for the parts after the body (breaks "parts declared in any order, as bare tags"), and django-mvp-layout's footer handling (it places by the written order, which is the fault). |
| Class names shared with the old toolbar (D5) | **Adopted.** Ported rules whose selector reaches `mvp-table-toolbar`, `mvp-table-toolbar-end` or `mvp-table-pager` are scoped under `.mvp-table >`, and the old toolbar's own class names are left to its own rules. A test renders the table page and the old toolbar and asserts the stylesheet has no unscoped rule for them. |
| The title bar on a page with no `page` context (D6) | **Adopted.** See shared piece 1. |
| Dependencies | **Noted.** `<c-title>` needs django-mvp 0.46 or later and the layout needs django-mvp-layout 0.4: `main` locks 0.47.0 and 0.4.1. |

## The prototype's requirements for this feature

- Each shared piece the hand-over assigns to this feature (above) is built here and reused by the table page's rebuild.
- Faked or skipped in the prototype and owed here: tests, the changelog entry, the README documentation, the Tab order, and the decision on filters in a placed table (D2: the page's filterset).
- Sam's decisions that hold: no surface of its own, `--mvp-table-surface` as the one variable, bare parts that work, a host's buttons never replace a default, the filter panel is its own component that the toolbar adds, the filters default to a drawer, the pager's look is django-mvp's.

## What already exists

| New piece | First place the search stopped |
|---|---|
| Scrolling region, pinned heading and footer rows | This repo: `<c-mvp-tables.django-table>`, reused unchanged |
| Title heading and icon | An installed package: django-mvp `<c-title>` |
| Create action | An installed package: `<c-mvp.page.list.actions.create>` |
| The grid that places the parts, sidebar drawer, Filters toggle, Escape and focus return | An installed package: django-mvp-layout (`c-layout`, `c-layout.sidebar`, `c-layout.toggle`) |
| Search and toolbar filter fields, filters applied | An installed package: `<c-mvp.page.list.filters.field>`, `<c-mvp.page.list.refinements>` |
| Panel fields | An installed package: crispy-forms `as_crispy_field`, already used by django-mvp |
| Pager and its single-page rule | An installed package: `<c-mvp.page.list.footer>` |
| Unique id per table | An installed package: django-mvp-layout's `layout_uid` |
| Live example with source | An installed package: django-mvp `{% show_code %}` |
| Splitting the slot into head and tail parts, keeping one Filters toggle | New code: one template filter, in `mvp_tables/templatetags/mvp_tables.py`. No installed package places Cotton parts out of the order they are written |
| The region-swap attributes | New code: one simple tag in the same module. Nothing installed prints htmx attributes from the page's region id |
| The component, its four parts, the stylesheet sections, the demo page | New code, ported from the prototype |
