# Prototype: icon and badge columns

A prototype branch. It is never merged: it is the reference the real build is
specified and planned from. Its look (the column markup, `tables.css` rules and
`columns.js`) is carried into `main`, not redrawn.

## The idea

> I want to provide a bunch of custom table columns for Django Tables 2 that all look a bit nicer
> than the standard columns. Icon columns: an easy way to show an icon in a column, integrated
> with django-easy-icons, and link it if possible. A column for choices that shows them as badges,
> centred. A column for showing multiple related items as badges, for tags and the like.

## What it's based on

- **Colour is never the only signal** (WCAG 2.2, 1.4.1 Use of colour). Every badge carries its
  label as text, and every icon has an accessible name and a tooltip.
- **An icon with no text needs a text alternative** (WCAG 2.2, 1.1.1 Non-text content). An icon
  cell is `role="img"` with an `aria-label`, and the icon element inside it is `aria-hidden`.
- **A tag shows a status, and its colour stays the same for the same value everywhere** (GOV.UK
  Design System, Tag component). Colours are given per stored value, never per row.
- **Keep the set of statuses small, and use a strong colour only where it means something**
  (GOV.UK Tag). Unmapped values are neutral, and the soft style is the default.
- **Related items in a dense list show the first few, then "+N"** (GitHub labels, Linear, Airtable
  multi-select). The row stays one line tall, and the rest are one press away.
- **Alignment.** Text in a table reads best aligned to its start (Matt Ström-Awn, *Design better
  data tables*). A single badge is a fixed token, closer to an icon than to text, so choice badges
  are centred like icons. `align="start"` is there for a table that wants them lined up with text.

## What was built

### The columns (`mvp_tables/columns.py`)

Each is a django-tables2 column subclass and takes every `Column` argument.

| Column | What it draws | Its own arguments |
|---|---|---|
| `IconColumn` | An icon named through django-easy-icons, centred and as narrow as the icon. `linkify` makes the icon the link. | `icon` (fixed name or callable), `icons` (value → name), `variant` (colour: constant, mapping or callable), `label` (accessible name and tooltip), `size` |
| `ChoiceBadgeColumn` | A choice field's label in a daisyUI badge, centred | `variants` (value → colour), `icons` (value → icon in the badge), `style` (soft, outline, dash, solid, ghost), `size`, `align` |
| `BadgesColumn` | Related items (M2M or reverse relation) as a row of badges, the first `limit` then a `+N` button opening every item in a popover | `limit`, `wrap`, `variant`, `color` (a CSS colour the item stores, such as a tag's hex), `icon`, `style`, `size`, plus `ManyToManyColumn`'s `transform`, `filter`, `linkify_item` |

Every badge of a `ChoiceBadgeColumn`, and every icon of an `IconColumn` that follows its value,
carries a class naming the column and the stored value: `mvp-status-in-review`,
`mvp-kind-thin-section`, `mvp-has-image-true` (`value_class()`). A project styles any one value
with its own CSS. A fixed icon carries none, since its value is only the row's key.

The stored value, not the label, is what the mappings key on: django-tables2 swaps a choice field's
value for its label before `render`, so the columns resolve the accessor again to get the value.
Each column's `value()` gives an export plain text: the label, or the comma-joined items.

### The look

- `mvp_tables/static/mvp_tables/tables.css`, the block headed "PROTOTYPE: the icon and badge
  columns": icon cell sizes, the icon link's hit area and hover, badges kept on one line, the
  badge row (`.mvp-badges`, `.mvp-badges-wrap`), a linked badge's hover, the `+N` button, the
  popover.
- `mvp_tables/static/mvp_tables/columns.js`: places the `+N` popover under its button, keeps it on
  screen, and closes it on scroll. Loaded from both table templates' head portals.
- The badge markup is `badge badge-{size} badge-{style} badge-{variant}`, the classes `<c-badge>`
  draws, written in Python because a Cotton render per cell would be slow on a long table.

### The demo (`demo/specimens/`)

A catalogue of research samples: type, status, access, keywords with their own colours, people who
collected them, an image flag, a dataset DOI. Seed with
`uv run python manage.py seed_table_columns_prototype` (84 samples, 18 keywords, 10 people;
replaces what is there).

| Screen | Address | Shows |
|---|---|---|
| Samples table | `/samples/` | All three columns in a full table page with filters, pinned first columns |
| A sample | `/samples/<pk>/` | Where the eye icon leads |
| Every column option | `/columns/` | Nine small tables, one per option group, each with its declaration |
| Filtered by a keyword | `/samples/?keywords=<pk>` | Where a keyword badge leads |
| Filtered by a person | `/samples/?contributors=<pk>` | Where a person badge leads |

Look at each at 390 px and 1440 px wide.

## The features (for the hand-over)

One new way for a developer: **use the package's custom table columns in their project**. It is
one feature that grows: every column the package adds later becomes a new story under the same
specification, never a feature of its own. Stories under it now:

1. A developer shows an icon per row, fixed or chosen by value, coloured, and linked.
2. A developer shows a choice field as coloured badges.
3. A developer shows a row's related items as badges, limited with a `+N` popover, optionally
   linked and coloured by the item.

The README's *Scope & philosophy* says columns are the table's own, written with django-tables2
as usual. The package now ships columns, so the feature's pull request rewrites that line to say
so. django-easy-icons becomes a direct dependency.

## Shared pieces

- `badge_classes()` and `_badge()` in `columns.py`: one badge's classes and markup, used by both
  badge columns. In the build they become one helper the template pack can share.
- `_pick()`: a setting given as a constant, a mapping or a callable. Every argument of every column
  takes this shape.
- `_raw()`: the stored value behind a cell.

## Sam's decisions

- 2026-12-10: choice badges stay centred. A single badge reads like an icon, not like text, so the
  advice against centring text columns does not apply to it.
- 2026-12-10: a choice badge or value icon carries its value as a class, so each value can be
  styled with custom CSS.
- 2026-12-10: a column of several badges (keywords, people) stays aligned to the start, like text.
  Only a single badge is centred.
- 2026-12-10: the feature is "a developer uses the package's custom table columns in their
  project", so the same specification is extended as more columns are added. The package ships
  columns, and the README's scope says so.

## Decided on my own

- The value class is `mvp-<column>-<value>`, both slugified with hyphens. The prefix keeps it clear
  of daisyUI's own classes (daisyUI has a `status-*` family), and the column name keeps the same
  value in two columns apart.

- Icons, badges and the popover are drawn in Python, not by rendering Cotton per cell.
- A fixed icon with no field behind it reads the row's key and is not sortable.
- A boolean icon column maps only `True`, so a row without the flag stays empty rather than
  showing a cross.
- Related badges default to three, then `+N`, one line tall. `wrap=True` is the other option.
- The `+N` popover lists every item, not only the hidden ones, so the list reads whole.
- Badges keep daisyUI's own colours. A model's stored hex colour goes in through `--badge-color`,
  so the soft style tints it the same way.
- The demo's domain is research samples, which suits icons by type and tags by keyword.

## Faked or skipped

- No tests, no docs page, no changelog.
- `_raw()` swallows every error and falls back to the shown value.
- The popover's id uses `record.pk`, so a table over plain dicts would clash. The build needs an id
  that doesn't depend on a model.
- `columns.js` places the popover by hand. CSS anchor positioning would replace it where the
  browsers support it.
- Gallery declarations are read with `inspect.getsource` at request time.
- The icon font comes from a CDN in the demo, as on `main`.

## What it replaces

Nothing. The demo's product table and pages are untouched.
