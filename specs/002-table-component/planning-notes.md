# FS-002 planning notes

Notes for whoever plans and builds this feature. Each is answered by name in the research.

**The prototype.** This feature comes from the approved prototype on the `prototype-table-component`
branch. Its record is `PROTOTYPE.md` at the branch root, and this feature is its section
"### 1. The table component". The section "Sam's decisions and design rules" is agreed and holds
for the build. The screens are `/table/multiple/` (every example) and the guide's Table layout
pages (`/layout/`, `/layout/title-bar/`, `/layout/toolbar/`, `/layout/filter-panel/`,
`/layout/pager/`), served from that branch.

**The look is ported, not redrawn.** These files are copied from the prototype branch and cleaned to
the repo's standards, at the same paths:

- `mvp_tables/templates/cotton/mvp_tables/table/index.html`
- `mvp_tables/templates/cotton/mvp_tables/table/title_bar.html`
- `mvp_tables/templates/cotton/mvp_tables/table/toolbar.html`
- `mvp_tables/templates/cotton/mvp_tables/table/filter_panel.html`
- `mvp_tables/templates/cotton/mvp_tables/table/pager.html`
- `mvp_tables/static/mvp_tables/tables.css`, the sections from "The table layout" to "The filter
  panel", and the header row background variable (`--mvp-table-head-bg`) the region's rules read.
- `demo/templates/demo/multiple.html` (every example, the "Show featured products" dialog included)
- `demo/templates/cotton/demo/section.html`
- the `/table/multiple/` parts of `demo/views.py` (`MultipleTablesView`, a plain `MVPTemplateView`
  handing six prefixed tables to its template, with the `short_table` helper the prototype's
  "Duplication to remove" names, and `SHORT_COLUMNS`), `demo/urls.py` (the `table-multiple` route)
  and `demo/menus.py` (an entry beside the existing demo pages)

"The table page" and "The fill page" sections of the same stylesheet are not this feature's.

**Shared piece 1: A part that fills itself from the page's context through `c-vars` names with no
default — the rule every part follows.** Every file in `cotton/mvp_tables/table/` does this. Write
the rule down once (the component documentation and a comment convention), and make every part
follow it the same way, including what happens when the page has no value (D6).

**Shared piece 2: The Filters toggle (`<c-layout.toggle side="right">`), drawn by both the toolbar and
the title bar in the prototype — becomes one toggle whose position follows the parts.** The
prototype draws two and hides one with CSS. FR-017 wants exactly one in the markup.

**Shared piece 3: An htmx region swap (`hx-boost`, `hx-target="#{{ list_region_id }}"`, `hx-select`,
`hx-swap="outerHTML"`) repeated in toolbar, filter panel (Clear) and pager — becomes a variable or an
include for the four attributes.** Note `main`'s table page pager also sends
`hx-select-oob="#{{ filter_panel_id }}"`, which the prototype dropped. Decide whether the shared
piece carries it.

#19 reuses all three shared pieces when it rebuilds the table page.

**Tab order (D3).** In the prototype the parts are rendered before the body, so the pager comes
before the rows. Options to weigh: named slots for the parts that sit after the body, the
layout's own footer handling in django-mvp-layout, or rendering the body before the slot and
placing the header parts by the grid. The order the parts are written in must not matter.

**Class names shared with the old toolbar (D5).** `mvp-table-toolbar`, `mvp-table-toolbar-end` and
`mvp-table-pager` are used by both `main`'s table page and the prototype's parts. Unscoped prototype
rules such as `.mvp-table-toolbar-end` would reach the old toolbar.

**The title bar on a page with no `page` context (D6).** `title|default:page.title_args.title`
raises `VariableDoesNotExist` when `page` is absent, because a missing filter argument is an error
in Django templates.

**Dependencies.** `<c-title>` needs django-mvp 0.46 or later, and `main` locks 0.47.0. The layout
needs django-mvp-layout 0.4, and `main` locks 0.4.1 through django-mvp.
