# FS-002: Table component

**Feature branch**: `002-table-component`
**Created**: 2026-12-09
**Status**: Draft
**Issue**: [#18](https://github.com/django-mvp/django-mvp-tables/issues/18)
**Goals**: none to cite yet. `GOALS.md` has no goals written, so this feature names none.
**Input**: "A developer should be able to put a django-tables2 table on any page, not only on the
table view's own page, and choose which parts it has: a title bar, a toolbar with search and
filters, a filter panel and a pager. Each part works when declared bare and fills itself from the
page; attributes and slots only customise. A card, a dialog or the page around it gives the table
its surface, so the same table can sit in a card on a dashboard, in a dialog, or edge to edge on a
page."

## Summary

Today a table can only be drawn by the table view's own page, `table_view.html`. This feature adds
a component, `<c-mvp-tables.table>`, that places a table on any page. The developer declares the
parts the table should have inside the tag: a title bar, a toolbar, a filter panel and a pager.
A part that is declared is drawn and a part that is left out is not, the way a django-mvp card has
a header because a card header is declared in it. Each part works as a bare tag and fills itself
from the page's context. Its attributes and slots only customise it.

The component draws no surface of its own. A card, a dialog or the page around it gives it one, so
the same table can sit in a card on a dashboard, in a dialog, or straight on a page.

A user of the site then works with a placed table the way they work with the table page: the
heading row stays in view while the rows scroll, a paged table pages without disturbing any other
table on the page, and on a page that filters, the table's toolbar and filter panel search and
filter its rows.

The table view's own page is not changed by this feature. Rebuilding it on the component is
[#19](https://github.com/django-mvp/django-mvp-tables/issues/19).

## User scenarios and testing

### US-1: A developer places a table on a page and chooses its parts (Priority: P1)

The developer builds a django-tables2 table in any view, hands it to the template, and places it
with `<c-mvp-tables.table :table="…">`. Inside the tag they declare the parts they want:

```django
<c-card>
  <c-mvp-tables.table :table="recent" label="Newest products">
    <c-mvp-tables.table.title-bar title="Newest products" result_count="{{ recent.rows|length }}" />
    <c-mvp-tables.table.pager :page_obj="recent.page" param="new-page" />
  </c-mvp-tables.table>
</c-card>
```

On a table view's page every part can be declared bare, because the view already publishes what
the parts read:

```django
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.title-bar />
  <c-mvp-tables.table.toolbar />
  <c-mvp-tables.table.pager />
</c-mvp-tables.table>
```

| Tag | Fills itself from | Customised with |
|---|---|---|
| `<c-mvp-tables.table>` | the page's `table` | `table`, `height`, `label`, `id`, `class` |
| `<c-mvp-tables.table.title-bar>` | the page's title, `result_count`, the view's create action | `title`, `icon`, `result_count`; slots: default (after the title), `badges`, `actions` |
| `<c-mvp-tables.table.toolbar>` | the page's `filter`, `toolbar_fields`, `refinements`, `panel_applied_count` | `filter="false"`, `search="false"`, `class`; slot `actions` |
| `<c-mvp-tables.table.filter-panel>` | the page's `panel_fields`, `table_filters_as`, `clear_panel_url` | `as`, `breakpoint`, `title`; slots: default (the fields), `footer` |
| `<c-mvp-tables.table.pager>` | the page's `page_obj` | `page_obj`, `param`; default slot |

**Why this priority**: it is the feature. Without it a table can be drawn only by the table view's
own page.

**Independent test**: render a template that places the component with each combination of parts,
with and without the page context a table view publishes, and assert what is drawn.

**Acceptance scenarios**

1. **Given** a table in the template's context, **When** the template places
   `<c-mvp-tables.table :table="t" />` with nothing inside it, **Then** the table's heading row,
   rows and footer row are drawn in a scrolling region, and no title bar, toolbar, filter panel or
   pager is drawn.
2. **Given** the component inside a `<c-card>`, or inside a `<c-modal>` with no padding of its own,
   **When** the page renders, **Then** the component draws no background, border, radius or shadow
   of its own, and the cells that stay in place while the rows scroll take the ground of the card
   or dialog they sit in.
3. **Given** a title bar declared with `title` and `result_count`, **When** the table renders,
   **Then** the title bar shows that title and the count beside it. **Given** a bare title bar on a
   page whose view publishes a title and a result count, **Then** it shows the page's title and
   count. A title bar with no count to show draws none.
4. **Given** a title bar on a page whose view offers a create action, **When** the table renders,
   **Then** the title bar carries that create action. Buttons in its `actions` slot are drawn
   before it, badges in its `badges` slot after the count, and markup in its default slot after the
   title. A developer's own buttons never replace the create action.
5. **Given** a bare toolbar on a page whose view has a filterset with search and toolbar filters,
   **When** the table renders, **Then** the toolbar draws the search, the toolbar filters, the
   filters applied and a Filters toggle, and the filter panel is added to the table without being
   declared.
6. **Given** a toolbar with `search="false"`, **Then** no search is drawn. **Given** a toolbar with
   `filter="false"`, **Then** no filters, no Filters toggle and no filter panel are drawn. **Given**
   buttons in the toolbar's `actions` slot, **Then** they are drawn before the Filters toggle,
   which stays.
7. **Given** a toolbar with no search, no filters and no actions to show, **When** the table
   renders, **Then** no toolbar is drawn, and nothing takes its place.
8. **Given** a filter panel, **When** `as` is `"drawer"` or unset and the view sets no
   `table_filters_as`, **Then** the panel opens as a drawer over the table. **When** `as` is
   `"beside"`, **Then** the panel sits next to the rows once the table is at least as wide as its
   `breakpoint` (default `lg`), and is a drawer below that width.
9. **Given** a filter panel declared on its own, with no toolbar or after a toolbar with
   `filter="false"`, **When** there are panel fields, **Then** the panel is drawn and the title
   bar carries the Filters toggle that opens it. The table draws one Filters toggle, never two.
10. **Given** a filter panel with fields in its default slot, or markup in its `footer` slot,
    **Then** they replace the filterset's fields, or the panel's own Apply and Clear, in turn. A
    filter panel with no fields of either kind is not drawn.
11. **Given** a bare pager on a page whose `page_obj` holds more than one page, **Then** the pager
    is drawn under the rows. **Given** no `page_obj`, or rows that are not paged, **Then** no pager
    is drawn.
12. **Given** a table built with `prefix="new-"` and a pager with `:page_obj="recent.page"` and
    `param="new-page"`, **When** the pager renders, **Then** its links carry the page under
    `new-page` and keep every other query parameter, so the other tables on the page stay where
    they are.
13. **Given** `height="22rem"`, **When** the table has more rows than fit, **Then** the table keeps
    that height, its rows scroll inside it, and the heading row and footer row stay in place. With
    no `height` the table is as tall as its rows, or as tall as the card or dialog holding it
    allows.
14. **Given** two or more components on one page, **When** the page renders, **Then** each has its
    own id, each scrolling region has the accessible name given as its `label`, and no two
    elements on the page share an id.
15. **Given** the parts declared in any order inside the component, **When** the table renders,
    **Then** each part is drawn in the same place: the title bar on top, the toolbar under it, the
    rows, the filter panel beside or over the rows, the pager at the foot.
16. **Given** a page served by a view that is not django-mvp's, with no page context of its own,
    **When** the template places the component with a title bar given its `title`, and a pager
    given its `page_obj`, **Then** the page renders without an error.

---

### US-2: A user works with a table placed on a page (Priority: P2)

A user opens a page holding one or more placed tables: a table in a card on a dashboard, a table
in a dialog, a table straight on a page. They scroll a long table's rows with the headings in view,
sort by a heading, page through a paged table without moving any other table on the page, and on a
page that filters, search and filter the table's rows through its toolbar and filter panel.

**Why this priority**: what a developer places (US-1) is for a user to work with. These are the
behaviours that must hold wherever the table is placed.

**Independent test**: load the demo's `/table/multiple/` page, which places tables in a card, in a
dialog and on the page, at desktop and phone widths, and work through them with the pointer and the keyboard.

**Acceptance scenarios**

1. **Given** a table with a height and more rows than fit, **When** the user scrolls its rows,
   **Then** the window does not scroll, and the heading row and footer row stay in place.
2. **Given** a placed table on a phone, **When** the table is wider than the screen, **Then** it
   scrolls sideways inside its own region and the page gains no sideways scroll.
3. **Given** a page with two paged tables, **When** the user moves to another page of one, **Then**
   the other stays on the page it was on.
4. **Given** a table on a page whose view filters, **When** the user types a search or chooses a
   toolbar filter and submits, **Then** the table's rows are filtered and the filters applied are
   listed. **When** the page provides the region a list page swaps, **Then** only that region is
   replaced and the page is not reloaded. Otherwise the page loads as usual.
5. **Given** a column sort chosen from a heading, **When** the user searches or filters, **Then**
   the sort is kept.
6. **Given** a table with a filter panel, **When** the user opens it with the Filters toggle,
   chooses values and applies them, **Then** the rows are filtered by them and the toggle shows how
   many of the panel's filters are applied. **When** the user clears the panel, **Then** the
   panel's filters are removed and the search and toolbar filters are kept.
7. **Given** a filter panel shown as a drawer, **When** the user closes it with its close button
   or the Escape key, **Then** it closes and focus returns to the Filters toggle.
8. **Given** a table with a title bar, a toolbar and a pager, **When** the user moves through the
   page with the Tab key, **Then** focus reaches the title bar's buttons, then the toolbar, then
   the scrolling region and the rows' links, then the pager, whatever order the parts were written
   in.
9. **Given** a table in a dialog, **When** the dialog opens, **Then** the table fills the dialog,
   its rows scroll inside it, and the title bar's buttons, including a close button the developer
   added, are reachable by keyboard.

---

### Edge cases

Each was checked against the code on `main` or against the prototype rendered on `main`'s
dependencies (`research.md`, "Assumptions checked").

- **A table with no rows.** The component draws the region `<c-mvp-tables.django-table>` already
  draws on `main`, so the empty state is the one that component draws, read from the page when
  the page has one.
- **A page with no `list_region_id`** (any view that is not a list or table view): the pager and
  the toolbar navigate by ordinary page loads. On `main`'s table page the region swap is used.
- **A page with no `page` context** (a view that is not django-mvp's): the prototype's title bar
  raises an error there, even with a `title` given, because it reads the page's title as a
  fallback. FR-007 requires it to render. A title bar with no `title` and no page title draws its
  count and actions with an empty heading.
- **A pager over a single page.** django-mvp's pager draws nothing for one page, and the prototype
  still draws the empty row that holds it. The pager draws nothing at all (US-1 scenario 11).
- **A part declared outside a `<c-mvp-tables.table>`.** Unsupported. The parts are placed by the
  component's layout, and the documentation says so.
- **Several tables that filter on one page.** The toolbar and filter panel filter the page's own
  filterset, so one table per page filters. A second table's toolbar on the same page would drive
  the same filterset. Not supported in this feature (`decisions.md`, D2).
- **`<c-mvp-tables.toolbar>` on `main`'s table page.** It stays, and the table page looks and
  behaves as it does today (`decisions.md`, D4).

## Requirements

### Functional requirements

**The component (US-1)**

- **FR-001**: `<c-mvp-tables.table>` MUST draw a django-tables2 table, taken from its `table`
  attribute or else from the page's `table`, in the scrolling region `<c-mvp-tables.django-table>`
  draws, with the heading and footer rows held in place while the rows scroll.
- **FR-002**: The component MUST draw only the parts declared inside it: a title bar, a toolbar,
  a filter panel and a pager. It MUST place each part in the same position whatever order the
  parts are written in.
- **FR-003**: The component MUST draw no background, border, radius or shadow of its own. Inside
  a card or a dialog, the ground of its cells that stay in place MUST be the card's or dialog's
  surface. A host MUST be able to set that ground for any other surface through one stylesheet
  variable on the component.
- **FR-004**: The component MUST accept `height`: given, the table keeps that height and its rows
  scroll inside it. Unset, it MUST be as tall as its rows, or as tall as its card or dialog allows.
- **FR-005**: The component MUST accept `label` as the accessible name of its scrolling region,
  `id` for its root, generated when not given and unique on the page, and `class` for extra
  classes.
- **FR-006**: Every part MUST work as a bare tag, filling each value it reads from the page's
  context when the attribute is not given. An attribute or slot given on the tag MUST win over the
  page's value. A part with nothing to show MUST draw nothing.
- **FR-007**: Every part MUST render without an error on a page whose view publishes none of the
  values it reads, including a view that is not django-mvp's.

**The title bar (US-1)**

- **FR-008**: The title bar MUST show a title (its `title`, else the page's title) with an
  optional `icon`, and the row count (its `result_count`, else the page's) beside the title when
  there is one.
- **FR-009**: The title bar MUST draw the view's create action where the view offers one, and MUST
  draw buttons from its `actions` slot before it, badges from its `badges` slot after the count,
  and its default slot after the title.

**The toolbar (US-1, US-2)**

- **FR-010**: The toolbar MUST draw the search and the toolbar filters from the page's filterset,
  the filters applied, and a Filters toggle that shows how many of the filter panel's filters are
  applied. It MUST add the filter panel to the table whenever filters are on.
- **FR-011**: `search="false"` MUST remove the search. `filter="false"` MUST remove the toolbar
  filters, the filters applied, the Filters toggle and the filter panel.
- **FR-012**: Buttons in the toolbar's `actions` slot MUST be drawn before the Filters toggle and
  never replace it.
- **FR-013**: Submitting the toolbar MUST keep the column sort the user chose from a heading.

**The filter panel (US-1, US-2)**

- **FR-014**: The filter panel MUST draw the filterset's fields that are not in the toolbar, with
  Apply, and Clear when one of its filters is applied. Clear MUST remove the panel's filters only.
- **FR-015**: The filter panel's `as` MUST accept `"drawer"` (a drawer over the table at every
  width) and `"beside"` (next to the rows from `breakpoint` up, a drawer below it). Unset, it MUST
  follow the page's `table_filters_as`, else be a drawer.
- **FR-016**: The filter panel's default slot MUST replace the filterset's fields, and its `footer`
  slot MUST replace Apply and Clear.
- **FR-017**: A table MUST draw exactly one Filters toggle when it has a filter panel: the
  toolbar's when there is a toolbar with filters on, else the title bar's. A table with no filter
  panel MUST draw none.
- **FR-018**: The drawer MUST close with its close button and with the Escape key, and return
  focus to the Filters toggle that opened it.

**The pager (US-1, US-2)**

- **FR-019**: The pager MUST page the rows of `page_obj` (its own, else the page's) and MUST NOT be
  drawn when there is no `page_obj`. It MUST look and behave as django-mvp's list page pager.
- **FR-020**: The pager's `param` MUST name the query parameter carrying the page number (default
  `page`), and its links MUST keep every other query parameter.
- **FR-021**: The pager's default slot MUST replace django-mvp's pager.

**Navigation (US-2)**

- **FR-022**: On a page that publishes `list_region_id`, the toolbar's form, the filters applied,
  the panel's Clear and the pager MUST replace only that region. On a page that does not, they MUST
  navigate by ordinary page loads.
- **FR-023**: Keyboard focus MUST move through a table in reading order: the title bar, the
  toolbar, the scrolling region and its rows, then the pager, whatever order the parts are written
  in.
- **FR-024**: A wide table MUST scroll sideways inside its own region at every width, without
  giving the page a sideways scroll.

**Compatibility and delivery (US-1)**

- **FR-025**: The table view's page, `<c-mvp-tables.toolbar>` and `<c-mvp-tables.django-table>`
  MUST look and behave as they do on `main` before this feature.
- **FR-026**: The component and its parts MUST be documented in the package's documentation, with
  an example for each part, and the change MUST be recorded in `CHANGELOG.md`.
- **FR-027**: The demo MUST serve a `/table/multiple/` page, reachable from its menu, that places
  tables with the component in every arrangement US-1 describes (on its own, in a card, with a
  title bar's slots filled, paged under a prefix, at a fixed height, side by side, in a dialog),
  each shown live with its source. It shows its source with django-mvp's `{% show_code %}`, which
  `main`'s dependencies already supply.

### Key entities

- **Table component**: the wrapper that places one table and lays out the parts declared in it.
- **Part**: one of the title bar, the toolbar, the filter panel and the pager. A part is declared
  inside the component, fills itself from the page, and is drawn in a fixed place.

## Success criteria

- **SC-001**: A developer places a table in a card, in a dialog or on a page with one tag and no
  view changes beyond handing the table to the template.
- **SC-002**: Every part works as a bare tag on a table view's page, with no attributes.
- **SC-003**: The demo's `/table/multiple/` page, with `seed_demo` data, matches the prototype's
  `/table/multiple/` at 1440×900 and 390×800, every example included, with the "Show featured
  products" dialog opened once.
- **SC-004**: Two placed tables on one page page independently, and no two elements share an id.
- **SC-005**: The table view's page and its tests are unchanged by this feature.

## Clarifications

### Session 2026-12-09

- Q: Does a table placed with the component get its own filter form, separate from the page's? →
  A: No. The toolbar and filter panel filter the page's own filterset, the one a list or table
  view publishes. A table on a page with no filterset has a toolbar only when the developer adds
  actions to it. A table with its own filterset needs view support and is outside this feature.
  (FR-010, edge cases, `decisions.md` D2.)
- Q: Does the order the parts are written in change the Tab order? → A: No. Focus follows reading
  order, title bar to pager, whatever the order written. (FR-002, FR-023, `decisions.md` D3.)
- Q: Does `<c-mvp-tables.toolbar>` go now? → A: No. The table view's page still uses it, and
  removing it is [#19](https://github.com/django-mvp/django-mvp-tables/issues/19). (FR-025,
  `decisions.md` D4.)
- Q: Which Filters toggle does a table with both a title bar and a toolbar show? → A: One, the
  toolbar's, and the title bar's only when there is no toolbar with filters on. (FR-017.)
- Q: What does a part draw on a page with nothing for it? → A: Nothing, and no error. (FR-006,
  FR-007.)

## Boundary

In this feature:

- `<c-mvp-tables.table>` and its four parts, the stylesheet sections that lay them out, their
  tests and their documentation.
- The demo's `/table/multiple/` page: six tables placed with the component, in a card, with a title
  bar, with badges and buttons, paged, at a fixed height, side by side and in a dialog, each shown
  live with its source. It is the screen this feature is compared with the prototype on.

Not in this feature:

- The table view's page rebuilt on the component (`table_view.html`, `table_view_fill.html`, the
  view's `table_fit`, the page's blocks), removing `<c-mvp-tables.toolbar>`, the old demo pages,
  and the demo's guide and its `/table/` page:
  [#19](https://github.com/django-mvp/django-mvp-tables/issues/19).
- A placed table with a filterset of its own, separate from the page's.

## Assumptions

- django-mvp 0.47 supplies `<c-title>`, the card, the dialog, the list page's pager, create action,
  filter fields and filters applied, and django-mvp-layout 0.4 supplies the layout grid, its
  sidebar and its toggle. `main` locks django-mvp 0.47.0 and django-mvp-layout 0.4.1.
- Cotton hands the page's context to a component, and a `c-vars` name with no default falls back
  to it. Checked on `main`'s dependencies (`research.md`).
