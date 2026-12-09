# Prototype: one table component, laid out by a layout code

Branch `prototype-table-component`, served on the demo port 8067. Sam approved it on 2026-12-09
for the hand-over. The branch is never merged: the work is rebuilt on `main` from this record, and
its templates, styles and guide pages are ported from here, not redrawn.

`main` has moved to django-mvp 0.47.0 since the branch was cut, and this branch is on 0.46.0.
Nothing in 0.47 touches what the table uses: 0.47 adds only the `app.header.below` block.

## The features

### 1. The table component (a new way for a developer to place a table)

A developer can put a django-tables2 table anywhere on any page with
`<c-mvp-tables.table :table="…">` and declare the parts it should have inside it. The parts are a
title bar, a toolbar, a filter panel and a pager. Before this, a table could only be drawn by the
table view's own page.

The component is a django-mvp-layout `<c-layout view="hHh lpR fFf" container>`. Each part is a
sub-component carrying a layout class that places it on the grid, the way a django-mvp card has a
header because a `c-card.header` is in it. A part that isn't declared isn't there, and the order
written changes only the Tab order. The component draws no surface: a card, a dialog or the page
around it gives it one.

Each part works declared bare (`<c-mvp-tables.table.toolbar />`) and fills itself from the page's
context. Cotton passes the page's context to a component, and a `c-vars` name with no default falls
back to it. Attributes and slots only customise. A part with nothing to show isn't drawn.

| Part | Sub-component | Fills itself from | Customise with |
|---|---|---|---|
| title bar | `c-mvp-tables.table.title-bar` | page title, `result_count`, the create action | `title`, `icon`, `result_count` (a number or its text); slots: default (after the title), `badges`, `actions` |
| toolbar | `c-mvp-tables.table.toolbar` | `filter`, `toolbar_fields`, `refinements`, `panel_applied_count`; the Filters button | `filter="false"` (no filters, Filters button or panel), `search="false"`, `class`; slot `actions` (added before Filters, never replacing it) |
| filter panel | `c-mvp-tables.table.filter-panel`, added by the toolbar when there is a filterset | `panel_fields`, `table_filters_as`, `clear_panel_url` | `as`, `breakpoint`, `title`; slots: default (fields), `footer` |
| pager | `c-mvp-tables.table.pager` | `page_obj` | `page_obj`, `param` (a prefixed table's page parameter, such as `new-page`); default slot |

The wrapper takes `table` (the page's by default), `height`, `label`, `id` and `class`.

Stories:

- Place a table on its own, with only its heading row, rows and footer row.
- Put it in a `<c-card>` or an empty `<c-modal content_class="p-0">`, which becomes its surface.
- Give it a title bar with a title, a count, badges and buttons.
- Give it a toolbar with search and filters. Each can be turned off, and buttons can be added.
- Give it a filter panel, as a drawer or beside the rows.
- Give it a pager, including for a table built with a prefix.
- Give it a fixed height, so the rows scroll with the heading and footer rows held in place.

Screens: `/table/multiple/` (every example, each with its Cotton source) and the guide's Table
layout pages. Depends on django-mvp's `<c-title>` (0.46) and django-mvp-layout 0.4. Build it first:
feature 2 and the guide are built on it.

### 2. The table page rebuilt on the component (changes to the existing table view)

The table view's page draws one table component. This is a change to an existing way, not a new
one:

- **The title moves into the card.** `table_view.html` empties `page.title`, and the card's title
  bar reads "Products" with the row count in a badge beside it.
- **`table_fit` decides the height.** It is a new view attribute:
  - `"screen"` (the default) makes the page a fill page with a margin. The card takes exactly the
    height under the app header, so the page never scrolls and only the rows do. The app footer is
    left out.
  - `"content"` lets the card grow with its rows, so the page scrolls and the table doesn't.
- **`table_view_fill.html`** puts the same table straight on the page, edge to edge, with no card.
- **Blocks:** each part has a block (`page.title_bar`, `page.toolbar`, `page.pager`), and emptying
  one removes the part. `page.table_container` holds the card, and `page.table` holds the
  component.
- **`table_filters_as`** stays: `"drawer"` (the default) or `"beside"`.

Screens: `/table/`, with the Configure dialog's choices.

### Resolve work (no new way)

- **Dependencies:** django-mvp-sphinx `>=0.12.2,<0.13` as a development dependency, plus MyST for
  the guide. `main` already has django-mvp 0.47.
- **The guide:** the demo serves its documentation through django-mvp-sphinx as its main app at the
  site root. Its sidebar is Overview, then Table layout with a page per part (Title bar, Toolbar,
  Filter panel, Pager), then Table view. The demo pages hang under a Demos group. The source is
  `demo/docs/`, and `manage.py build_docs` builds it.
- **The demo pages:**
  - `/table/` is one table view with a Configure dialog. The dialog sits on the right, is not
    modal, and is laid out in sections (Page, Parts, Data), with segmented buttons and switches.
    Each change re-renders the page's `<main>` through htmx and the dialog stays open. The choices
    are kept in the session. Reset restores the defaults.
  - `/table/multiple/` is a plain `MVPTemplateView` handing six prefixed tables to its template.
    Each example is a `<c-demo.section>` wrapping `{% show_code %}`, which shows it live with Cotton
    and HTML tabs.
  - All the old demo pages under `/django-tables2/` are removed.

## The shared pieces

| Pattern | Where | Becomes |
|---|---|---|
| A part that fills itself from the page's context through `c-vars` names with no default | every file in `cotton/mvp_tables/table/` | the rule every part follows, built with feature 1 |
| The Filters toggle (`<c-layout.toggle side="right">`) | `table/toolbar.html`, and `table/title_bar.html` for when there is no toolbar | one toggle, built with feature 1 |
| An htmx region swap (`hx-boost`, `hx-target="#{{ list_region_id }}"`, `hx-select`, `hx-swap="outerHTML"`) | `table/toolbar.html` (form, refinements), `table/filter_panel.html` (Clear), `table/pager.html` | a variable or an include for the four attributes, built with feature 1 |
| A demo example: heading, sentence, live preview and source | `demo/templates/cotton/demo/section.html` | already django-mvp's own demo pattern (`c-components.section` plus `{% show_code %}`). Kept as the demo's own copy, since django-mvp doesn't ship its section |

## Duplication to remove

- The title bar and the toolbar each draw a Filters toggle. CSS shows one of the two. One toggle
  whose position follows the parts would be simpler.
- `demo/views.py`: `TableDemoView` and `MultipleTablesView` each build a product table. The
  `short_table` helper could serve both.

## The look

Port each file, cleaned to the repo's standards:

| File | Feature | Lands in `main` at |
|---|---|---|
| `mvp_tables/templates/cotton/mvp_tables/table/index.html` | 1 | same path |
| `mvp_tables/templates/cotton/mvp_tables/table/title_bar.html` | 1 | same path |
| `mvp_tables/templates/cotton/mvp_tables/table/toolbar.html` | 1 | same path, replacing `cotton/mvp_tables/toolbar.html` |
| `mvp_tables/templates/cotton/mvp_tables/table/filter_panel.html` | 1 | same path |
| `mvp_tables/templates/cotton/mvp_tables/table/pager.html` | 1 | same path |
| `mvp_tables/static/mvp_tables/tables.css`, from "The table layout" to "The filter panel" | 1 | same file |
| `mvp_tables/static/mvp_tables/tables.css`, "The table page" and "The fill page" | 2 | same file |
| `mvp_tables/templates/table_view.html`, `table_view_fill.html` | 2 | same paths |
| `mvp_tables/views.py` (`table_fit`, publishing `table_filters_as` and `table_fit`) | 2 | same file |
| `demo/docs/**`, `demo/mounted.py`, `demo/menus.py`, `demo/settings.py` | resolve | same paths |
| `demo/templates/demo/table_demo.html`, `demo/templates/demo/multiple.html`, `demo/templates/cotton/demo/section.html`, `demo/views.py`, `demo/urls.py` | resolve | same paths |

Screens to compare, at 1440×900 and 390×800, with `seed_demo` data (60 products):

- `/table/` with the defaults, then with each of these: `?surface=page`, `?fit=content`,
  `?filters=beside`, `?title_bar=off&toolbar=off` (the card's top corners stay round), `?totals=off`,
  `?rows=none`. Open the Configure dialog once. Open the Filters drawer once.
- `/table/multiple/`, the whole page. Open "Show featured products" once.
- The guide: `/`, `/layout/`, `/layout/title-bar/`, `/layout/toolbar/`, `/layout/filter-panel/`,
  `/layout/pager/`, `/view/`.

## The data model

No models change. The demo's `Product` and `Category` are used as they are.

## Sam's decisions and design rules

- The component draws no surface. A card, a dialog or the page gives it one, and only a
  `--mvp-table-surface` variable changes. It reads its colours from the theme's surfaces, so it
  holds across themes.
- The component follows django-mvp's card and dialog: it is a wrapper you declare parts in.
  Declare a part and you get it, leave it out and it's gone.
- Every part works as a bare self-closing tag. Attributes and slots only customise. Buttons a
  developer adds sit next to the defaults and never replace them.
- The filter panel is its own component, but the toolbar adds it whenever there is a filterset.
  `filter="false"` and `search="false"` on the toolbar turn those off. There is no slot to swap the
  panel.
- The filters default to a drawer. Beside the rows is opt-in.
- The table's title lives in the card's title bar, with the count as a badge. The page title
  section is not drawn above it.
- The standard table page fits the screen, with one scrollbar, on the rows. Growing with the rows
  is the other choice.
- The demo is one single-table page with a live Configure dialog, plus one page of tables placed
  with components. The documentation runs as the demo's main app, the way the other django-mvp
  packages do it.
- The pager's look stays django-mvp's.

## Faked or skipped

| What | Who does it properly |
|---|---|
| No tests. The suite has 51 failures and 2 errors: the existing tests check the old page and toolbar markup | features 1 and 2, each for its own markup |
| The guide is the demo's `demo/docs/`, and the package's `docs/` isn't updated. No changelog entry | resolve (guide), and features 1 and 2 (changelog) |
| Filters in a table placed with the component, such as in a card or a dialog, aren't wired. Only the table page's form and region swap exist | feature 1: decide whether a placed table's toolbar gets its own form |
| The Tab order puts the declared parts before the body, so the pager comes before the rows | feature 1 |
| The Configure dialog's styles are inline in `table_demo.html` | resolve |
| The table page's `.mvp-table-page-screen` padding is hand-set at 1rem, and 1.5rem from md | feature 2: check against django-mvp's page spacing |

## What it replaces

- `cotton/mvp_tables/toolbar.html`, the `<c-mvp-tables.toolbar>` tag. Removing it is a public API
  break for a project that used the tag.
- `table_view.html`'s old blocks (`page.content-wrapper` and the list page's toolbar bands). A
  project that overrode them breaks. Both call for a minor version bump and a changelog entry
  naming the new blocks.
- The demo's overview page, `table_custom_toolbar.html`, the `title_layout` query mixin and every
  `/django-tables2/` URL. These are demo-only, so nothing outside the repo depends on them.
