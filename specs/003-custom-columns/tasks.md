# Tasks: Custom table columns

**Input**: `specs/003-custom-columns/` (spec.md, plan.md, research.md, decisions.md)

**Tests**: written first for every behaviour a contract decides. No test of wording, icon names,
colours, widths or layout (`docs/contributing/standards/testing.md`).

**Format**: `- [ ] T### [US#] description with the file it changes`

## Phase 1: Foundational (the badge, the shared helpers, the look)

**Purpose**: what every column draws with, and the demo models the column tests run on.

- [ ] T001 Declare django-easy-icons as a direct dependency in `pyproject.toml` (bounded like the other requirements) and refresh `uv.lock`; `deptry` passes; CHANGELOG `### Changed` line under `[Unreleased]` (FR-051)
- [ ] T002 Test `Badge` in `tests/test_badges.py` (`TestBadge`): a link when `href` is set and a span when not; the text, the link address and the extra class are escaped; an icon is drawn before the text and hidden from assistive technology; a `color` replaces the variant class and is set as the badge's colour; `class_list` gives size, style and variant and no style class for `solid` (FR-006, FR-009, FR-040)
- [ ] T003 Add `Badge` to `mvp_tables/badges.py` (plan.md, "Design"), the prototype's classes and markup unchanged
- [ ] T004 Test the `badge_classes` tag in `tests/test_templatetags/test_mvp_tables.py` (`TestBadgeClasses`): a template using it prints the same class list `Badge.class_list` gives (FR-040)
- [ ] T005 Add the `badge_classes` simple tag to `mvp_tables/templatetags/mvp_tables.py`; README: its row in the template tags section
- [ ] T006 Test `CellValues` in `tests/test_columns.py` (`TestCellValues`): `setting` for a constant, a mapping hit and miss (by value, then by its string), a callable taking `value`, `record` and `table` in any combination, and none; `stored` returns the field's stored value for a choice field, falls back to the displayed value for a row with no such value (a dict without the key), and lets any other error through; `value_class` slugifies column and value with hyphens and is empty for an empty value; `merge_attrs` puts the column's classes first in `td` and `th`, keeps every class and every other attribute of the developer's (FR-002, FR-003, FR-007, D6, D14)
- [ ] T007 Add `CellValues` to `mvp_tables/columns.py`
- [ ] T008 Add the `Keyword`, `Person` and `Sample` models, the migration and the three factories: port `demo/specimens/models.py` to `demo/samples/models.py` with the app (`apps.py`, `__init__.py`), every field with `verbose_name` and `help_text`, one `0001_initial.py`, `demo.samples` in `demo/settings.py`; factories in `tests/factories.py`; `makemigrations --check` clean (plan.md, "Source code")
- [ ] T009 Port the stylesheet block "PROTOTYPE: the icon and badge columns" into `mvp_tables/static/mvp_tables/tables.css`, heading word dropped, and `columns.js` into `mvp_tables/static/mvp_tables/columns.js`, cleaned to the repository's lint
- [ ] T010 Test that the table page and the table component both send `columns.js` to the head portal, in `tests/test_templates/test_table_page.py` and `tests/test_templates/test_table_component.py` (FR-008)
- [ ] T011 Load `columns.js` from `bootstrap5-mvp.html` and `cotton/mvp_tables/table/index.html`, beside the stylesheet

---

## Phase 2: User Story 1 — A developer shows an icon in a column (P1)

**Goal**: `IconColumn` with every option, in a table on a page and in a component.

### Group 1: IconColumn

- [ ] T012 [US1] Test `IconColumn` in `tests/test_columns.py` (`TestIconColumn`): scenarios 1 to 13 and FR-010 to FR-016: a fixed icon draws on every row and is not sortable; an `icons` mapping draws the mapped icon and nothing for a value it lacks; the mapping is read by the stored value of a choice field; a boolean maps only what is given; the accessible name and tooltip come from `label` (string, mapping, callable), else the displayed value, else the heading for a fixed icon, and the icon is hidden from assistive technology; `variant` (constant, mapping, callable) and none; `size`; the value class for an icon chosen by value and none for a fixed one; `linkify` makes the icon the link, and an empty callable result with `empty_values` leaves the cell empty; the column's classes added to the developer's `attrs`, theirs winning; the export is the label, else the displayed value, never markup; an unknown icon name behaves as django-easy-icons is configured (FR-005, FR-012)
- [ ] T013 [US1] Add `IconColumn` to `mvp_tables/columns.py`, the prototype's markup and classes, `render` and `value` on `CellValues`
- [ ] T014 [US1] README: rewrite *Scope & philosophy* (D11); a "Columns" section with `IconColumn` (arguments, value class, export text, an example), the note about a table drawn without the template pack; CHANGELOG `### Added` entry for `IconColumn`; CONTEXT.md terms (Column, Value class)

---

## Phase 3: User Story 2 — A developer shows a choice field as badges (P1)

**Goal**: `ChoiceBadgeColumn` with every option.

### Group 2: ChoiceBadgeColumn

- [ ] T015 [US2] Test `ChoiceBadgeColumn` in `tests/test_columns.py` (`TestChoiceBadgeColumn`): scenarios 1 to 9 and FR-020 to FR-023: one badge per cell with the choice's label as its text; `variants` (mapping, callable) with unmapped values neutral; `icons` before the label, hidden from assistive technology; `style` and `size`; centred by default and `align` start or end, a developer's alignment class winning; the value class; sorting by the stored value; an empty value shows the column's default and no badge; the export is the label; text is escaped (FR-006, FR-009)
- [ ] T016 [US2] Add `ChoiceBadgeColumn` to `mvp_tables/columns.py`, drawing through `Badge`
- [ ] T017 [US2] README: the `ChoiceBadgeColumn` section (arguments, value class, export text, an example); CHANGELOG `### Added` entry; CONTEXT.md term (Badge)

---

## Phase 4: User Story 3 — A developer shows a row's related items as badges (P1)

**Goal**: `BadgesColumn` with every option, its popover in a browser, and the demo pages that use all three columns.

### Group 3: BadgesColumn

- [ ] T018 [US3] Test `BadgesColumn` in `tests/test_columns.py` (`TestBadgesColumn`): scenarios 1 to 13 and FR-030 to FR-035: a badge per item in the order `filter` gives, text from `transform`; more items than `limit` give `limit` badges and a button stating how many more with an accessible name naming them, and a popover listing every item with a title naming the row and the column; `limit=None` gives every item and no button; `wrap` and the default choose `mvp-col-wrap` or `mvp-col-nowrap`; `linkify_item` makes each badge a link in the row and in the popover; `variant` (constant, callable), `color` winning over `variant` and falling back to it; `icon` (constant, callable); `style` and `size`; badges aligned to the start; no items shows the default; the export is every item comma-separated; popover ids are unique across rows and across two tables on one page, and a table over plain dictionaries renders (FR-032, D13); text and addresses are escaped
- [ ] T019 [US3] Add `BadgesColumn` to `mvp_tables/columns.py`, drawing through `Badge`, the popover id as D13 says
- [ ] T020 [US3] README: the `BadgesColumn` section (arguments, popover, value class none, export text, an example); CHANGELOG `### Added` entry

### Group 4: The popover in a browser

- [ ] T021 [US3] Test in a browser in `tests/test_templates/test_columns_e2e.py` (`TestBadgesPopover`): a table page and a table component each with a `BadgesColumn` row of more than `limit` items: activating the button opens the popover under it listing every item; it stays inside the viewport at 390 px and 1280 px; scrolling, Escape and a click outside each close it (scenario 3, FR-032)
- [ ] T022 [US3] Fix `columns.js` where the browser test fails (placement, staying on screen, closing on scroll)

### Group 5: The samples demo

- [ ] T023 [US3] Test the demo's pages in `tests/test_demo.py` (`TestSamplesPages`): the samples table renders for the three fleet accounts and the seeded table holds a row per sample with no repeated `id` anywhere in the response (SC-003); a keyword and a person in the query string filter the rows; a sample's page renders and the open icon leads to it; the seed command is repeatable and refuses without `DEBUG`; exporting the table writes text with no markup in any cell (SC-004); the samples table and the options page are reachable from the menu
- [ ] T024 [US3] Port the samples catalogue from `demo/specimens/` to `demo/samples/`: `filters.py`, `tables.py`, `views.py`, `urls.py`, `menus.py`, `templates/samples/detail.html`, the `seed_samples` command, the sample type icons in `demo/settings.py` `EASY_ICONS`, the include in `demo/urls.py`; renamed and cleaned (plan.md, "Source code")
- [ ] T025 [US3] Test the column options page in `tests/test_demo.py` (`TestColumnOptionsPage`): it renders every option group's table, each beside its declaration, the declarations are fixed text and the page never reads source at request time, and a project's own CSS rule on a value class is shown (SC-005, FR-052, D9)
- [ ] T026 [US3] Port the column options page: `templates/samples/gallery.html` and `ColumnsGalleryView`, holding each example's declaration as text in `demo/samples/tables.py`

---

## Phase 5: Polish

- [ ] T027 Read the plan's "Documentation" and the Quality bar against the diff: README sections complete and links absolute, CHANGELOG entries for the three columns and the dependency, CONTEXT.md terms; fix what is missing
