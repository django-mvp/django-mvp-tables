# Implementation Plan: Table component

**Branch**: `002-table-component` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-table-component/spec.md`

## Summary

Add `<c-mvp-tables.table>` and its four parts (`title-bar`, `toolbar`, `filter-panel`, `pager`) as
Cotton components under `mvp_tables/templates/cotton/mvp_tables/table/`, the stylesheet sections
that lay them out, a demo page `/table/multiple/` that places six tables with them, tests, README
documentation and a changelog entry. The look is the approved prototype's: its five templates, its
stylesheet sections and its demo page are copied from the `prototype-table-component` branch and
cleaned. What the prototype lacked is built here: Tab order independent of the written order, one
Filters toggle, one definition of the region-swap attributes, a title bar that renders without
django-mvp's page context, and a pager that draws nothing for one page.

The table view's page, `<c-mvp-tables.toolbar>` and `<c-mvp-tables.django-table>` do not change
(FR-025).

## Technical Context

**Language/Version**: Python 3.12+, Django 5.2, 6.0 and 6.1, django-cotton 2.9.0

**Primary Dependencies**: django-mvp 0.47.0, django-mvp-layout 0.4.1 (through django-mvp), django-tables2, django-filter, crispy-forms. No new dependency.

**Storage**: N/A

**Testing**: pytest with pytest-django, the `render` fixture for components (`tests/conftest.py`), Playwright's chromium through the `chromium` fixture for what only a browser can decide (scrolling, focus order, drawer focus return). Standards: `docs/contributing/standards/testing.md`.

**Target Platform**: server-rendered pages in a django-mvp project

**Project Type**: Django template pack (Cotton components, one stylesheet, two template tags) with a demo project

**Constraints**: no leading-underscore names; line length 88; no compatibility aliases; Cotton components, never `{% include %}` partials; no test of wording or layout preferences.

## Constitution Check

- Article I (testing): every behaviour in the spec that a contract decides gets a test; look and layout get none (the look is compared with the prototype instead).
- Article II and III (simplicity, no wrapper layers): the only new code beyond ported templates is two template tags (one filter that arranges the parts, one simple tag for the htmx attributes). Each has a present second use: the table page's rebuild (issue 19) calls both, and the three parts that swap a region call the second.
- Quality bar: coverage floors (project 90%, patch 85%), README and CHANGELOG in this pull request, lint, type-check, deptry, build.

## Project Structure

### Documentation (this feature)

```text
specs/002-table-component/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
└── decisions.md
```

### Source Code (repository root)

```text
mvp_tables/
├── templates/cotton/mvp_tables/table/
│   ├── index.html          # <c-mvp-tables.table>
│   ├── title_bar.html      # <c-mvp-tables.table.title-bar>
│   ├── toolbar.html        # <c-mvp-tables.table.toolbar>
│   ├── filter_panel.html   # <c-mvp-tables.table.filter-panel>
│   └── pager.html          # <c-mvp-tables.table.pager>
├── templatetags/mvp_tables.py   # + table_parts filter, region_swap tag
└── static/mvp_tables/tables.css # + "The table layout" to "The filter panel"
demo/
├── templates/demo/multiple.html
├── templates/cotton/demo/section.html
├── views.py (MultipleTablesView, short_table, SHORT_COLUMNS)
├── urls.py (table-multiple)
└── menus.py (entry)
tests/
├── test_templates/test_table_component.py        # the wrapper and its parts, rendered
├── test_templates/test_table_component_e2e.py    # scrolling, focus order, drawer, paging in a browser
├── test_templatetags/test_mvp_tables.py          # the two new tags
└── test_demo.py                                  # the /table/multiple/ page
README.md, CHANGELOG.md, CONTEXT.md
```

## Design

### The component (`table/index.html`)

Ported from the prototype: a `<c-layout view="hHh lpR fFf" container>` inside a `.mvp-table` root, the
scrolling region `<c-mvp-tables.django-table>` in `<c-layout.page>`. Two changes:

1. **Arrangement.** The slot, a string already rendered, goes through the `table_parts` filter, which
   returns the parts that belong before the rows and the parts that belong after them. The component draws head, the page area, then tail. The
   written order of the parts never reaches the document order (FR-002, FR-023).
2. **One Filters toggle.** The filter keeps exactly one toggle: the toolbar's if the toolbar drew
   one, else the title bar's, and none when no filter panel was drawn (FR-017).

### The marker contract

Each part wraps what it draws in its own pair of HTML comments, `<!--mvp-table:title-bar-->`,
`<!--mvp-table:toolbar-->`, `<!--mvp-table:filter-panel-->` and `<!--mvp-table:pager-->`, closed by
`<!--/mvp-table-->`. A part writes its marker only when it draws something. The toolbar closes its
own marker before it draws the filter panel it adds, which it marks `filter-panel-auto`. The toggle
inside a part is wrapped in `toggle-title-bar` or `toggle-toolbar`.

`table_parts` splits the rendered slot on the markers and returns, in a fixed order, the markup
before the rows (stray markup in the order written, then title bar, then toolbar) and after the
rows (filter panel, then pager), whatever order the parts were written in (FR-002, FR-023). Rules:

- A declared filter panel replaces the one the toolbar adds: the `filter-panel-auto` part is dropped
  when a `filter-panel` part exists, so no field id repeats (scenario 14).
- One Filters toggle survives: the toolbar's, else the title bar's, and none when neither a
  `filter-panel` nor a `filter-panel-auto` part exists (FR-017). The title bar's toggle carries the
  same applied-count badge as the toolbar's.
- A filter panel declared with no toolbar form draws its own `<form id="filterForm">` (carrying
  the sort input and the region-swap attributes) so its Apply submits. When the toolbar drew a
  form, the filter drops the panel's form.
- The filter conditionally escapes its input before splitting and returns safe markup.

### Parts fill themselves from the page (shared piece 1)

Every part declares the page values it reads as `c-vars` names with no default and tests them
before use. Where a value may be missing on a page, a missing name is falsy and the part draws
nothing or less, never raises. The title bar reads its heading with
`{% firstof title page.title_args.title %}` so a page with no `page` context renders an empty
heading (FR-007, D6). The rule is written once in the README ("Reading the page").

### Region swap (shared piece 3)

`{% region_swap list_region_id %}` (simple tag) prints `hx-boost="true" hx-target="#id"
hx-select="#id" hx-swap="outerHTML"` and nothing for an empty id. Used on the toolbar's form, a
wrapper round the filters applied, the pager's own row when it draws django-mvp's pager, and a
wrapper round Clear. `hx-select-oob` is not carried (research).

### Context isolation

With Cotton's context isolation on, a part reads nothing from the page and draws nothing for a
value that is not passed on its tag. The README says so and shows the values to pass, as it does for
the table area's empty state. The toolbar's own filter panel is then not drawn.

### A page that filters

A test template under `tests/templates/tests/` extends `table_view.html`, empties the page's
toolbar and side blocks and places `<c-mvp-tables.table>` with a bare title bar, toolbar and pager
inside the list region. The existing test table view serves it. It shows scenarios 4 and 6 with
real context. The README names the two blocks to empty and says the component sits inside the list
region on a list or table view page, and that a filter panel needs a title bar or a toolbar. The
create action's ids make one title bar per page the supported number.

### Pager (D7)

Drawn only when `page_obj` has more than one page, or the default slot has content. The outer row
is never drawn for a single page. Pager links keep every other query parameter (django-mvp's pager
does so for `param`).

### Stylesheet (D5)

The prototype's sections "The table layout" to "The filter panel" are copied into
`mvp_tables/static/mvp_tables/tables.css` after the existing sections and before print. Selectors
that would also match `main`'s table page or the old toolbar (`.mvp-table-toolbar`,
`.mvp-table-toolbar-end`, `.mvp-table-pager`, `.mvp-table-actions`, `.mvp-table-filter-form`,
`.mvp-table-region` when a rule changes it) are scoped under `.mvp-table >` or `.mvp-table`.
`--mvp-table-surface` is the host's one variable (FR-003). The header row background
variable (`--mvp-table-head-bg`) is set under `.mvp-table` and read by the region's rules. The prototype's rule that hides the
title bar's toggle when a toolbar exists is dropped (one toggle is drawn).

### Demo page

`/table/multiple/`, ported from the prototype: `demo/templates/demo/multiple.html`,
`demo/templates/cotton/demo/section.html`, `MultipleTablesView` with `short_table` and
`SHORT_COLUMNS`, the `table-multiple` route and a menu entry beside the existing demo pages.

## Docs

Per the repository's quality bar (`CONSTITUTION.md`, "Quality bar"): every public API change updates
the README and the CHANGELOG in the same pull request. This is a new public API, so:

- **README** (the two template tags are internal helpers of the parts, not documented as public API): a section "The table component" under "## Components": one example for each part
  (component, title bar, toolbar, filter panel, pager) with its attributes and slots, the card,
  dialog and page placements, "Reading the page" (the rule parts follow), the one-stylesheet-variable
  surface, one table per page filters (D2), and a note that a part outside the component is
  unsupported. The Components table gains the five rows.
- **CHANGELOG**: under `## [Unreleased]` a `### Added` entry naming the component, its four parts,
  `--mvp-table-surface`, and the `mvp_tables` tags No version
  heading. The release does not move it.
- **CONTEXT.md**: the terms Table component, Part, Title bar, Toolbar and Filter panel (django-mvp's
  meaning for the last two), so issues and tests use one vocabulary.
- Documentation tasks are in the story that introduces the name: README and CHANGELOG with the
  component (US-1, group 1) and each part's section with its part (groups 2 and 3).

## Complexity Tracking

| Addition | Why needed | Simpler option rejected because |
|---|---|---|
| `table_parts` filter | Tab order independent of written order (FR-002, FR-023) and one Filters toggle (FR-017) cannot be had from CSS or a Cotton slot | Reordering in CSS does not change Tab order; named slots break bare, order-free parts |
| `region_swap` tag | The four attributes are written in four places in the prototype | Repeating them four times is how the table page drifted from the prototype's pager |
