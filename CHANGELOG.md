# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!--
  Everything not yet released goes under [Unreleased], grouped by change type:
  Added, Changed, Deprecated, Removed, Fixed, Security. Prepare Release promotes
  that section to a version heading and dates it.

  Do NOT write a version heading by hand. Tag Release fires on any push to main
  that touches pyproject.toml, and the only thing stopping it cutting a release
  from that push is the absence of a `## [X.Y.Z]` section matching the version
  in pyproject.toml. Writing one here defeats that guard, and the repository
  ends up with a tag and a GitHub Release for a version nobody prepared.

  Write for someone deciding whether to upgrade. Say what changed for them and
  what they have to do about it, not which files moved.
-->

## [Unreleased]

<!-- scriv-insert-here -->

## [v0.4.1] - 2026-12-28

### Changed

- The lock file, used for development and CI, moves to django-mvp to 0.52.1, django-easy-icons to 0.7.0, django-mvp-sphinx to 0.13.6, daisy-cotton to 0.4.0 and sphinx-daisyui to 0.6.0

- CI no longer runs on draft pull requests, and a change that only touches documentation skips the test suite. The required checks keep their names and report as passed. A failing test run on `main` opens a "Tests failing on main" issue, and changes are recorded as files in `changelog.d/`.

- django-mvp-sphinx 0.14 is allowed for the demo documentation.

## [v0.4.0] - 2026-12-14

### Added

- `MVP_CONFIG["table"]["layout"]` sets the layout of every table page in a
  project, `"fill"` or `"card"`, and `table_layout` on a view overrides it for
  that page. A reusable app's table pages now take the host project's layout
  without naming a template. An unknown value raises `ImproperlyConfigured`.

### Changed

- django-easy-icons 0.7 and django-mvp 0.52 are allowed.
- **Breaking:** a table page now draws its table straight on the page
  (`table_view_fill.html`) by default, instead of in a card. Set
  `MVP_CONFIG["table"]["layout"] = "card"` to restore the card on every page,
  or `table_layout = "card"` on a view for one page. A view that sets its own
  `template_name` is unaffected.

## [v0.3.1] - 2026-12-11

### Changed

- **Breaking:** the table rules are built into your project's stylesheet and
  the table template and the table component no longer link `tables.css`. Run
  `python manage.py mvp_tailwind build` with a project entry stylesheet that
  imports `./_apps.css`, and load the file it builds; a page that loads only
  django-mvp's prebuilt stylesheet has no table rules. The README says how.
- django-mvp 0.50.0 or later is required, for the `mvp_tailwind` build and the
  `tailwind_css` an app names.
- The demo builds its own stylesheet with `python manage.py mvp_tailwind build`
  (`npm install` first), and loads that one file.

## [v0.3.0] - 2026-12-11

### Added

- `IconColumn` draws an icon in place of a cell's value: the same icon on every
  row, or one chosen by the stored value, with a colour, a size, an accessible
  name and tooltip from `label`, and a link when the column has `linkify`. An
  icon chosen by value carries the class `mvp-<column>-<value>`.
- `ChoiceBadgeColumn` draws a choice field's label as a badge, coloured by the
  stored value through `variants`, with an optional icon, a style, a size and an
  alignment. Each badge carries the class `mvp-<column>-<value>`, and the export
  is the label.
- `BadgesColumn` draws a row's related items as badges: the first `limit` of
  them, and a button that opens a popover listing every item. Each badge can link
  through `linkify_item`, take a `variant` or a hex `color` the item stores, an
  icon, a style and a size. The export is every item, comma-separated.
- `Badge` draws one badge as safe markup, a link when it has an address, with
  `Badge.class_list` for the classes alone. Its `color` replaces `variant` only
  when it is a hex colour, and any other value is dropped. `CellValues` holds what
  the badge and icon columns share, for a column you write yourself. The
  `{% badge_classes %}` template tag gives a template the same classes as
  `Badge.class_list`.

### Changed

- django-easy-icons is now a direct requirement of the package, so a project that
  installs it gets the icon library the columns draw with and does not rely on
  django-mvp bringing it in.
- The fill page (`table_view_fill.html`) now has the same `base-100` background as
  a card, and the table's header row and pinned cells take that colour too, so
  the table looks as it does in a card, edge to edge. To keep the table on the
  page's own background, set the background of `.mvp-table-page-fill` and
  `--mvp-table-surface` on `.mvp-table-page-fill .mvp-table` back to the page's
  colour.

## [v0.2.0] - 2026-12-10

This is a minor release, and a breaking one for a project that placed the old
toolbar or overrode the table page's blocks. See Removed.

### Added

- `c-mvp-tables.table` places a table on any page, in a card or in a dialog. It
  draws the rows in a region that scrolls on its own and arranges the parts
  declared inside it round them, whatever order they were written in.
- `c-mvp-tables.table.title-bar`, `c-mvp-tables.table.toolbar`,
  `c-mvp-tables.table.filter-panel` and `c-mvp-tables.table.pager` are parts of
  the table component. They fill themselves from the page's title, filterset,
  create action and page of rows, and render on a page with no django-mvp
  context. The pager draws nothing when the rows fit on one page.
- `--mvp-table-surface` sets the ground the table's pinned cells sit on.
- `table_fit` on a table view chooses how the page meets the screen's height:
  `"screen"` (the default) fits the card under the app header so only the rows
  scroll, and `"content"` lets the card grow with its rows.
- `table_view_fill.html` draws the same table straight on the page with no card,
  filling the height under the app header. Choose it with `template_name`.
- The blocks `page.title_bar`, `page.toolbar`, `page.pager`, `page.table` and
  `page.table_container` on `table_view.html`. Emptying a part's block leaves
  the part out.
- `page_class` and `page_width` on a table view: the page's class
  (`mvp-table-page`) and its width (`"full"`).
- `table_filters_as` on a table view (`"drawer"`, the default, or `"beside"`) is
  published to the page, and the filter panel follows it.

### Changed

- The table page draws one table component in a card. Its title is now the start
  of the card's title bar with the row count in a badge, and the page draws no
  title section above it. `page.title` is empty.
- The page's app footer is left out only when `table_fit` is `"screen"`.
- The table view's filter fields now have ids that start `id_filter_` instead of
  `id_`, so a field no longer shares an id with the same field of the create
  form on the same page. A stylesheet or script that selects a filter field by
  its id has to use the new one.

### Removed

- `<c-mvp-tables.toolbar>`, the band above a full-page table. Declare
  `<c-mvp-tables.table.toolbar />` inside a `<c-mvp-tables.table>` instead.
- These blocks of `table_view.html`, which draw nothing on a table page while
  `table_fit` is `"screen"`, and on the page with no card:
  `page.content-wrapper`, `page.header`, `page.eyebrow`, `page.heading`,
  `page.lead`, `page.info`, `page.summary`, `page.controls`, `page.actions`,
  `page.panel`, `page.filters`, `page.refinements`, `page.side` and
  `page.footer`. A project that overrode one overrides `page.title_bar`,
  `page.toolbar`, `page.pager`, `page.table` or `page.table_container`, or
  passes slots and attributes to the part. Buttons added beside the Add button
  go in the title bar's `actions` slot, and buttons added before the Filters
  button go in the toolbar's `actions` slot.
- The toolbar that opened and closed, and the choice it kept in the browser.
- The `mvp-table-toolbar-*` and `mvp-table-layout` classes that styled it.

## [v0.1.4] - 2026-12-09

### Changed

- Requires django-mvp 0.47.0 or later within 0.47.

## [v0.1.3] - 2026-12-06

### Changed

- Requires django-mvp 0.46.0 or later within 0.46.

## [v0.1.2] - 2026-12-02

### Changed

- Requires django-mvp 0.45.2 or later within 0.45.

## [v0.1.1] - 2026-12-02

### Changed

- Requires django-mvp 0.43, which no longer ships its own table page.
  `mvp_tables` no longer needs to sit above `mvp` in `INSTALLED_APPS`.

## [v0.1.0] - 2026-12-02

### Added

- The django-tables2 table page from django-mvp 0.42: `MVPTableView`,
  `MVPTableViewMixin`, the `table_view.html` page template, the
  `django_tables2/bootstrap5-mvp.html` template pack, the `mvp-col-*` column
  classes and the `MVP_CONFIG["table"]["wrap"]` setting, under the same
  names. A project switching over changes its import from
  `mvp.integrations.django_tables.views` to `mvp_tables.views` and adds
  `"django_tables2"` and `"mvp_tables"` to `INSTALLED_APPS`, above `"mvp"`.
  The README has the steps.
- The table page's stylesheet arrives with the table. The template pack sends
  it to the page's `<head>`, once per page, so there is nothing to link.
- django-tables2 is a dependency (`>=3.0.0,<4`), so it no longer needs
  installing separately.

### Changed

- Components moved to this package's namespace:
  - `<c-mvp.addons.django-table>` is now `<c-mvp-tables.django-table>`
  - `<c-mvp.page.table.toolbar>` is now `<c-mvp-tables.toolbar>`
- The `table_cell_attrs`, `column_alignment_class` and `row_header_columns`
  template tags load with `{% load mvp_tables %}` instead of `{% load mvp %}`.
