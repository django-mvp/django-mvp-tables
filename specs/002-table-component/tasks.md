# Tasks: Table component

**Input**: `specs/002-table-component/` (spec.md, plan.md, research.md, decisions.md)

**Tests**: written first for every behaviour a contract decides. No test of wording, widths or
layout choices (`docs/contributing/standards/testing.md`).

**Format**: `- [ ] T### [US#] description with the file it changes`

## Phase 1: Foundational (the two template tags)

**Purpose**: the arrangement and the region-swap attributes every part uses.

- [ ] T001 Test `table_parts` in `tests/test_templatetags/test_mvp_tables.py`: head parts come before tail parts whatever order they were written in; a stray element stays in head; one Filters toggle survives (the toolbar's, else the title bar's) when a filter panel is present; none survives when there is no filter panel; a toolbar written before the title bar still comes after it; a pager written before the panel still comes after it; a declared panel replaces the toolbar's own; a panel's own form is dropped when the toolbar drew one; unsafe text in the input is escaped; the result is safe markup
- [ ] T002 Add the `table_parts` filter to `mvp_tables/templatetags/mvp_tables.py` (the marker contract in plan.md)
- [ ] T003 Test `region_swap` in `tests/test_templatetags/test_mvp_tables.py`: prints the four attributes for a region id, nothing for an empty or missing id, and escapes the id
- [ ] T004 Add the `region_swap` simple tag to `mvp_tables/templatetags/mvp_tables.py`

---

## Phase 2: User Story 1 — A developer places a table on a page and chooses its parts (P1)

**Goal**: `<c-mvp-tables.table>` and its four parts work as bare tags on any page.

### Group 1: the component

- [ ] T005 [US1] Test the wrapper in `tests/test_templates/test_table_component.py` (`TestTableComponent`): FR-001 and scenario 1 (rows drawn, no part drawn with nothing declared), FR-004 (`height` reaches the layout), FR-005 and scenario 14 (own id, generated and unique, `label` names the region, `class` added)
- [ ] T006 [US1] Port `cotton/mvp_tables/table/index.html` from the prototype and arrange the slot with `table_parts`
- [ ] T007 [US1] Port the stylesheet sections "The table layout" to "The filter panel" into `mvp_tables/static/mvp_tables/tables.css`, scoped per plan.md (D5), the title bar's toggle-hiding rule dropped; the existing table page tests pass with no edit (FR-025, SC-005)
- [ ] T008 [US1] README: "The table component" section for the wrapper (card, dialog and page placements, `--mvp-table-surface`, "Reading the page", one table per page filters, parts outside the component unsupported) and the `c-mvp-tables.table` row of the Components table; CHANGELOG `### Added` entry under `[Unreleased]`; CONTEXT.md terms (Table component, Part, Title bar)

### Group 2: the title bar, the toolbar and the filter panel

- [ ] T009 [US1] Test the title bar in `tests/test_templates/test_table_component.py` (`TestTitleBar`): scenarios 3 and 4 (given title and count; bare reads the page's; no count draws none; create action drawn; `actions` before it, `badges` after the count, default slot after the title; a developer's buttons never replace the create action), FR-007 and scenario 16 (a page with no `page` context renders, with an empty heading when no title)
- [ ] T010 [US1] Port `table/title_bar.html`: the toggle carries the applied-count badge; the heading reads without a filter argument (D6); the Filters toggle is wrapped in its marker; the part is wrapped in its marker
- [ ] T011 [US1] Test the toolbar and filter panel in `tests/test_templates/test_table_component.py` (`TestToolbar`, `TestFilterPanel`): scenarios 5 to 10 (search, toolbar filters, filters applied, Filters toggle with the applied count, the panel added without being declared; `search="false"`; `filter="false"` removes filters, toggle and panel; `actions` before the toggle; nothing to show draws no toolbar; drawer or beside and breakpoint; a panel declared alone puts the one toggle in the title bar, with the applied-count badge, and submits through its own form; a declared panel next to a toolbar with filters draws one panel; slots replace fields and footer; no fields draws no panel), FR-013 (the form keeps the column sort), FR-014 (Clear only when a panel filter is applied and removes the panel's filters only), FR-022 (region attributes present with `list_region_id`, absent without), FR-017 (exactly one Filters toggle in every arrangement), the page with no filterset
- [ ] T012 [US1] Port `table/toolbar.html` and `table/filter_panel.html` (the panel draws its own form when no toolbar form exists): the markers, `region_swap` in place of the repeated attributes, a wrapper round the filters applied and round Clear, nothing in the toolbar's `actions` slot inside a boosted element
- [ ] T013 [US1] README: sections for the title bar, the toolbar and the filter panel with an example each and their attributes and slots, context isolation, the two blocks to empty on a list page, a filter panel needs a title bar or a toolbar, the create action is drawn by one title bar per page; the three rows of the Components table; CHANGELOG entry updated; CONTEXT.md terms (Toolbar and Filter panel, django-mvp's meaning)

### Group 3: the pager

- [ ] T014 [US1] Test the pager in `tests/test_templates/test_table_component.py` (`TestPager`): scenario 11 (drawn under the rows for more than one page; nothing at all, no empty row, for one page, none, or unpaged rows), scenario 12 and FR-020 (the links carry `new-page` and keep every other query parameter), FR-021 (default slot replaces django-mvp's pager), FR-022 (region attributes with `list_region_id`, ordinary links without)
- [ ] T015 [US1] Port `table/pager.html`: draws no row for a single page (D7), the marker, `region_swap`
- [ ] T015a [US1] Test in `TestTableComponent` that parts declared in any order draw in the same document order (FR-002, scenario 15)
- [ ] T016 [US1] README: the pager section with an example and its row of the Components table; CHANGELOG entry updated

---

## Phase 3: User Story 2 — A user works with a table placed on a page (P2)

**Goal**: the behaviours that must hold wherever the table is placed, on the demo's `/table/multiple/` page.

### Group 4: the demo page and the behaviours in a browser

- [ ] T017 [US2] Test the page in `tests/test_demo.py` (`TestMultipleTablesPage`): it renders for the three fleet accounts, is reachable from the menu, shows six tables, and no `id` attribute repeats anywhere in the response (SC-004)
- [ ] T017a [US2] Add `tests/templates/tests/table_component_page.html` extending `table_view.html` (toolbar and side blocks emptied, the component with a bare title bar, toolbar and pager in the content block) and a test in `TestPlacedOnAFilteringPage` that renders it through the test table view: SC-002 with real context
- [ ] T018 [US2] Port `demo/templates/demo/multiple.html`, `demo/templates/cotton/demo/section.html`, `MultipleTablesView` with `short_table` and `SHORT_COLUMNS` in `demo/views.py`, the `table-multiple` route in `demo/urls.py` and the menu entry in `demo/menus.py`
- [ ] T019 [US2] Test in a browser in `tests/test_templates/test_table_component_e2e.py` (`TestPlacedTables`): US-2 scenario 1 (rows scroll, window does not, heading and footer rows stay), 2 (a wide table scrolls inside its region at 390 px and the page gains no sideways scroll), 3 (paging one of two tables leaves the other), 7 (drawer closes with its close button and Escape, focus returns to the Filters toggle), 8 (Tab reaches title bar, toolbar, region and rows, then pager, for parts written in a different order), 4 and 6 (on that page, searching filters the rows and replaces only the region, and applying panel filters filters them and shows the count), 9 (the dialog's table fills it and its title bar's buttons are keyboard reachable)

---

## Dependencies and order

Phase 1, then groups 1, 2, 3, 4 in order. Each group leaves the tree green and its documentation
written. Task order inside a group is test first, then the code that makes it pass.
