# Implementation Plan: Custom table columns

**Branch**: `003-custom-columns` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/003-custom-columns/spec.md`

## Summary

Add `IconColumn`, `ChoiceBadgeColumn` and `BadgesColumn` in `mvp_tables/columns.py`, one `Badge`
class in `mvp_tables/badges.py` that both badge columns draw with, a `badge_classes` template tag
for the template pack, the stylesheet block and the script the columns need, and the demo's
samples catalogue (a samples table, a sample's page, a page showing every column option, and the
keyword and person filters the badges link to). The look is the approved prototype's: its
stylesheet block, its script, its badge markup and its demo app are copied from the
`prototype-table-columns` branch and cleaned to this repository's standards. What the prototype
lacked is built here: tests, a popover id that needs no model, a stored-value lookup that
surfaces errors, fixed declarations on the options page, the README, the CHANGELOG and
django-easy-icons as a direct dependency.

## Technical Context

**Language/Version**: Python 3.12+ (`requires-python` is `>=3.12,<4.0`), Django 5.2, 6.0 and 6.1

**Primary Dependencies**: django-tables2 3.0.1, django-mvp, django-cotton, django-easy-icons 0.6.0
(becomes direct: `dependencies` in `pyproject.toml`, version bounded as the other requirements
are), django-filter and the demo's TomSelect widget (demo only).

**Storage**: the demo's database gains three models (`Keyword`, `Person`, `Sample`) and one
migration. The package itself has no models.

**Testing**: pytest with pytest-django, `tests/factories.py` for the three demo models, the
`render` fixture, and `chromium` only for the popover's behaviour in a browser.

**Project Type**: Django template pack (Python columns, one stylesheet, one script) with a demo.

**Constraints**: no leading-underscore names; line length 88; no compatibility aliases; Cotton
components, never `{% include %}` partials; no test of wording, widths or
layout preferences. The classes a column documents (variant, style, size, align and value
classes) are consumer-facing markup and are tested.

## Constitution Check

- Article I (testing): every behaviour in the specification that a contract decides gets a test,
  written first. The look and layout get none and are compared with the prototype instead.
- Article II and III: one new class for the badge, one for the cell helpers, three columns. Each
  helper has a present second use (the three columns, two of them drawing badges).
- Article V: every value goes into a cell through `format_html`, which escapes it.
- Article VI: the README section and the CHANGELOG entry ship in the story that adds the name.
- Article VII: django-easy-icons is declared directly, which `deptry` needs.
- Article VIII: the strings the columns write are `gettext_lazy`: the `+N more` accessible
  name and the popover title separator. The demo's own wording is the demo's.
- Article X: related functions are static or class methods of `CellValues` and `Badge`, not
  module-level functions.
- Article XII: see D15. The specification gives the package columns of its own, so the plan
  follows the specification and leaves the article's wording to the maintainer.
- Quality bar: coverage floors (project 90%, patch 85%), README and CHANGELOG in this pull
  request, lint, type-check, deptry, build.

## Project Structure

### Documentation (this feature)

```text
specs/003-custom-columns/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
├── decisions.md
└── planning-notes.md
```

### Source code, and where each ported file lands

```text
mvp_tables/
├── badges.py                    # Badge: classes and markup (the prototype's badge markup)
├── columns.py                   # CellValues, IconColumn, ChoiceBadgeColumn, BadgesColumn
├── templatetags/mvp_tables.py   # + badge_classes simple tag
├── static/mvp_tables/
│   ├── tables.css               # + the icon and badge columns block (heading word dropped)
│   └── columns.js               # ported as is, cleaned
└── templates/
    ├── django_tables2/bootstrap5-mvp.html          # + script in the head portal
    └── cotton/mvp_tables/table/index.html          # + script in the head portal
demo/
├── samples/                     # from demo/specimens/ (its admin.py is dropped): app, models, migration, filters,
│   │                            #   tables, views, urls, menus, seed command
│   └── templates/samples/       # detail.html, gallery.html
├── settings.py                  # + app, + the sample type icons in EASY_ICONS
└── urls.py                      # + include of the samples urls
tests/
├── test_badges.py               # Badge
├── test_columns.py              # CellValues and the three columns
├── test_templatetags/test_mvp_tables.py   # badge_classes
├── test_templates/test_table_page.py      # the script on a table page
├── test_templates/test_table_component.py # the script in a table component
├── test_templates/test_columns_e2e.py     # the popover in a browser
├── test_demo.py                 # the samples, sample and options pages
└── factories.py                 # + Keyword, Person, Sample
README.md, CHANGELOG.md, pyproject.toml, uv.lock
```

The demo app is renamed from `specimens` to `samples` and its seed command to `seed_samples`.
Its stylesheet-free templates, its `tables.py` declarations and its views are ported as they are
and cleaned: no `PROTOTYPE` marker, no leading-underscore name, line length 88, every model
field with `verbose_name` and `help_text`, Cotton instead of includes.

## Design

**`Badge`** (`mvp_tables/badges.py`) is a frozen dataclass: `text`, `variant`, `style`, `size`,
`color`, `href`, `icon`, `css_class`. `Badge.class_list(variant, style, size)` is the class
string (`badge badge-{size} badge-{style} badge-{variant}`, no style class for `solid`), a class
method because the template tag needs it with no instance. `Badge.render()` returns the badge as
a link when `href` is set and a span otherwise, through `format_html`; a `color` sets
`--badge-color` and replaces the variant class, but only when it is a hex colour (`#` then 3, 4, 6
or 8 hex digits). Any other value is dropped and the variant applies, because HTML escaping does
not stop a value carrying `;` from adding CSS declarations to the `style` attribute (D16). The look is the prototype's, unchanged.

**`CellValues`** (`mvp_tables/columns.py`) groups the four helpers every column shares, as static
methods:

- `setting(spec, stored, **context)`: a constant, a mapping keyed by the stored value (then by
  its string) or a callable through `call_with_appropriate`.
- `stored(bound_column, record, shown)`: the stored value; a `ValueError` from the accessor
  (no such value) gives `shown`, anything else propagates (D14).
- `value_class(bound_column, stored)`: `mvp-<column>-<value>`, slugified, empty for an empty
  value.
- `merge_attrs(defaults, attrs)`: the column's classes first, the developer's after, in each
  of `td` and `th`. When the developer's class names an alignment class (`ALIGNMENT_CLASSES`)
  or `mvp-col-wrap` or `mvp-col-nowrap`, the column's own class of that kind is dropped from
  that cell, so two alignments never meet. A callable class is wrapped in a callable that puts
  the column's classes in front of its result (D17).

**`IconColumn`**, **`ChoiceBadgeColumn`** and **`BadgesColumn`** are the prototype's, with
`render` and `value` rebuilt test first on those helpers. `IconColumn` with `icon` and no
`accessor` or `empty_values` reads the row's key, draws on every row and is not sortable.
`BadgesColumn` builds the popover id as D13 says and its label strings with `gettext_lazy`. It
declares no alignment class: the template pack already gives a many-to-many field `text-start`
(FR-035). The popover title names the row by `str(record)` for a model instance and carries the
column heading alone for any other row (D18).

**The script and the stylesheet.** `columns.js` and the stylesheet block are ported byte for
byte except the "PROTOTYPE" word in the block's heading, then run through the repository's
linters. Both table templates send the script from their head portal, beside the stylesheet.

**The template tag.** `{% badge_classes variant style size %}` returns `Badge.class_list(...)`.
The tag gives the template pack the one definition of a badge's classes (FR-040).

## Documentation

The Quality bar of `CONSTITUTION.md` lists a README and CHANGELOG update for every public API
change, and nothing else this change touches (the package builds with `uv build`; the README
renders on the package index, so its links are absolute).

- **README**: each column's section is written in the story that adds it (its arguments, value
  class and export text, an example). The first story also rewrites the *Scope & philosophy*
  line (D11), adds the "Columns" heading and the `badge_classes` row to the template tags, and
  says a table drawn without the package's template pack still draws icons and badges but not
  the stylesheet and script.
- **CHANGELOG**: one `### Added` entry under `[Unreleased]` per column, written in its story,
  plus a `### Changed` line for django-easy-icons as a direct dependency in the foundation.
- **CONTEXT.md**: terms Column, Value class and Badge, in the story that introduces each.
- **README, `BadgesColumn`**: a line telling the developer to `prefetch_related` the relation
  behind it, since django-tables2 asks each row for it.
- **README, `IconColumn`**: a fixed icon whose heading is empty needs a `label`, or its accessible
  name is empty (D19).
- **Docstrings** follow `docs/contributing/standards/code-documentation.md`.

## Risks

- The stored-value lookup in a table over a callable accessor: `ValueError` is the accessor's
  missing-value signal, so a callable that raises it is read as missing. Documented in
  `CellValues.stored`'s docstring.
- django-easy-icons fails silently or loudly by its own setting (spec scenario 13); the columns
  add no rule.
