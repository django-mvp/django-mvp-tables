# FS-003: Custom table columns

**Feature branch**: `003-custom-columns`
**Created**: 2026-12-10
**Status**: Draft
**Issue**: [#31](https://github.com/django-mvp/django-mvp-tables/issues/31)
**Goals**: none to cite yet. `GOALS.md` has no goals written, so this feature names none.
**Input**: "A developer uses the package's own django-tables2 columns in their project. Each is a
column subclass that takes every argument `Column` takes, drawn in django-mvp's markup. This is
one feature that grows: every column the package adds later is a new story under the same
specification." The agreed design is the prototype on the `prototype-table-columns` branch
([#30](https://github.com/django-mvp/django-mvp-tables/issues/30)).

## Summary

Today a table written for this package uses django-tables2's own columns, and anything richer
than text (an icon for a type, a status as a badge, a row's tags) is a `TemplateColumn` the
developer writes and styles themselves. This feature gives the developer the package's own
columns, importable from `mvp_tables.columns`, which draw those values in django-mvp's markup and
theme with no template of their own:

- **`IconColumn`**: an icon on every row, fixed or chosen by the row's value, through
  django-easy-icons.
- **`ChoiceBadgeColumn`**: a choice field's label as a badge, coloured by the stored value.
- **`BadgesColumn`**: a row's related items as a row of badges, the first few then a control that
  opens the whole list.

Each is a django-tables2 column subclass. It takes every argument its django-tables2 parent takes
(`verbose_name`, `accessor`, `attrs`, `linkify`, `orderable`, `empty_values` and the rest) and
works in any table drawn with the package's template pack, on a table page or in a table
component. Each gives an export plain text rather than markup. What a cell means is never carried
by colour alone: a badge always shows its label as text, and an icon has an accessible name and a
tooltip.

This is one feature that grows. Each column the package adds later is a new story in this
specification, with its options as scenarios under it.

The README's *Scope & philosophy* says columns are the table's own, written with django-tables2.
That changes to say the package offers columns of its own alongside django-tables2's, and
django-easy-icons, which the icon columns draw with, becomes a direct dependency.

## User scenarios and testing

Each story is one column. A column's options are scenarios under its story.

### US-1: A developer shows an icon in a column (Priority: P1)

The developer declares an `IconColumn` on a table. The icon is either the same on every row, such
as an "open" icon linked to the row's page, or chosen by the row's stored value, such as one icon
per sample type. They can colour it, give it its meaning for a screen reader and its tooltip, set
its size, and link it.

```python
from mvp_tables.columns import IconColumn


class SampleTable(tables.Table):
    open = IconColumn(icon="view", label="Open sample", linkify=True, verbose_name="")
    kind = IconColumn(icons={"rock": "sample.rock", "water": "sample.water"})
    access = IconColumn(
        icons={"open": "unlock", "restricted": "lock"},
        variant={"open": "success", "restricted": "error"},
    )
    has_image = IconColumn(icons={True: "image"}, label={True: "Has an image"})
```

**Why this priority**: an icon per row is the most common thing a developer writes a
`TemplateColumn` for today, and the other two columns share its value lookup.

**Independent test**: declare the four columns above on a table over a model, render it with the
template pack, and check each cell's icon, accessible name, tooltip, colour class, value class
and link.

**Acceptance scenarios**:

1. **Given** an `IconColumn` with a fixed `icon` and no field behind it, **When** the table
   renders, **Then** every row's cell draws that icon, and the column is not sortable.
2. **Given** an `IconColumn` with an `icons` mapping of stored values to icon names, **When** a
   row's stored value is in the mapping, **Then** the cell draws the mapped icon; **When** it is
   not, **Then** the cell draws nothing.
3. **Given** a choice field behind the column, **When** the table renders, **Then** the mapping is
   looked up by the stored value, not by the label django-tables2 shows for it.
4. **Given** a boolean field and `icons={True: …}`, **When** a row's value is `False`, **Then**
   the cell is empty.
5. **Given** an icon cell, **When** it renders, **Then** it has an accessible name and a tooltip:
   the column's `label` when given, otherwise the cell's displayed value (a choice's label), and
   for a fixed icon the column's heading. The icon itself is hidden from assistive technology.
6. **Given** `label` given as a string, a mapping of stored values, or a callable taking any of
   `value`, `record` and `table`, **When** the cell renders, **Then** the accessible name is the
   string, the mapped entry, or the callable's result for that row.
7. **Given** `variant` given as a theme colour name, a mapping of stored values, or a callable,
   **When** the cell renders, **Then** the icon carries that colour's text class for the row;
   **When** no `variant` is given, **Then** it carries none and takes the text colour.
8. **Given** `size` of `sm`, `md` or `lg`, **When** the cell renders, **Then** the icon is drawn
   at that size; `md` is the default.
9. **Given** an icon chosen by value, **When** the cell renders, **Then** it carries the class
   `mvp-<column>-<value>`, column name and stored value each slugified with hyphens, so a project
   can style any one value with its own CSS. A fixed icon carries no value class.
10. **Given** `linkify` as on any django-tables2 column, **When** the row has an address, **Then**
    the icon is the link; **When** a callable `linkify` returns no address for a row and the
    column's `empty_values` treat that row as empty, **Then** that row's cell is empty.
11. **Given** an `IconColumn`, **When** the table renders, **Then** its cells and heading carry the
    centred and shrink column-behaviour classes; **When** the developer names an alignment or
    width class in the column's own `attrs`, **Then** theirs wins and none of theirs is dropped.
12. **Given** a table with an `IconColumn` exported through django-tables2's export, **When** the
    export is written, **Then** the column's value is its text: the label when one is given,
    otherwise the displayed value, and never markup.
13. **Given** an icon name django-easy-icons cannot find, **When** the cell renders, **Then** it
    behaves as django-easy-icons is configured to: an empty icon when it fails silently, an error
    when it does not.

---

### US-2: A developer shows a choice field as badges (Priority: P1)

The developer declares a `ChoiceBadgeColumn` over a choice field. Each row shows the choice's
label in a badge, coloured by its stored value, so a status reads at a glance and still reads as
text.

```python
from mvp_tables.columns import ChoiceBadgeColumn


class SampleTable(tables.Table):
    status = ChoiceBadgeColumn(
        variants={"draft": "neutral", "in_review": "info", "published": "success"},
        icons={"published": "check"},
    )
```

**Why this priority**: a status or a type as a coloured label is the second most common reason a
developer writes a template column, and it is the badge the third column builds on.

**Independent test**: declare the column over a choice field, render the table, and check each
cell's label, colour, style, size, icon, value class, alignment and export text.

**Acceptance scenarios**:

1. **Given** a `ChoiceBadgeColumn` over a choice field, **When** the table renders, **Then** each
   cell is one badge whose text is the choice's label.
2. **Given** `variants`, a mapping of stored values to theme colour names, or a callable, **When**
   a row's value is in it, **Then** the badge takes that colour; **When** it is not, **Then** the
   badge takes the neutral colour.
3. **Given** `icons`, a mapping of stored values to icon names, **When** a row's value is in it,
   **Then** the badge draws that icon before its label, hidden from assistive technology.
4. **Given** `style` of `soft`, `outline`, `dash`, `solid` or `ghost`, and `size` of `xs`, `sm`,
   `md` or `lg`, **When** the cell renders, **Then** the badge is drawn in that style and size;
   `soft` and `sm` are the defaults.
5. **Given** the column, **When** the table renders, **Then** its badges are centred in the
   column; **When** `align` is `start` or `end`, **Then** they are aligned to that edge instead,
   and an alignment class in the column's own `attrs` still wins.
6. **Given** a cell, **When** it renders, **Then** the badge carries the class
   `mvp-<column>-<value>`, so a project can style any one value with its own CSS.
7. **Given** the column is sortable, **When** a user sorts by its heading, **Then** rows are
   ordered by the stored value, as for any field column.
8. **Given** a row whose value is empty, **When** the table renders, **Then** the cell shows the
   column's default, not an empty badge.
9. **Given** a table with the column exported, **When** the export is written, **Then** the
   column's value is the choice's label.

---

### US-3: A developer shows a row's related items as badges (Priority: P1)

The developer declares a `BadgesColumn` over a many-to-many field or a reverse relation, such as a
sample's keywords or the people who collected it. The row shows the first few items as badges and
a control that opens every item, so the row stays one line tall. Each badge can link, to the
item's page or to the table filtered by it, and can take a colour the item stores.

```python
from mvp_tables.columns import BadgesColumn


class SampleTable(tables.Table):
    keywords = BadgesColumn(
        color=lambda keyword: keyword.color or None,
        linkify_item=lambda record: f"{reverse('samples')}?keywords={record.pk}",
    )
    contributors = BadgesColumn(
        icon="person", variant="neutral", style="ghost", limit=2
    )
```

**Why this priority**: tags and people are the third pattern the prototype set out to cover, and
the only one where a cell holds a list.

**Independent test**: declare the columns over a model with a many-to-many field, render the
table with more items than the limit on some rows, and check the badges shown, the control and
the list it opens, the links, the colours and the export text.

**Acceptance scenarios**:

1. **Given** a `BadgesColumn` over a many-to-many field or a reverse relation, **When** the table
   renders, **Then** each related item is a badge whose text is the item as `transform` gives it,
   in the order `filter` gives them, and the column takes every argument django-tables2's
   `ManyToManyColumn` takes.
2. **Given** a row with more items than `limit` (three by default), **When** the table renders,
   **Then** the first `limit` items are badges and a button follows them that states how many
   more there are, with an accessible name naming them.
3. **Given** that button, **When** a user activates it, **Then** a popover opens under it, inside
   the screen, listing every item of the row as badges, with a title naming the row and the
   column; **When** the user scrolls, presses Escape or clicks outside it, **Then** it closes.
4. **Given** two popovers' worth of rows on one page, or a table over data that is not a queryset,
   **When** the table renders, **Then** every popover has an id unique on the page that does not
   depend on the row being a model instance.
5. **Given** `limit=None`, **When** the table renders, **Then** every item is a badge and there is
   no button.
6. **Given** `wrap=True`, **When** the items do not fit the column, **Then** the badges wrap onto
   more lines; by default they stay on one line.
7. **Given** `linkify_item` as on `ManyToManyColumn`, **When** an item has an address, **Then**
   its badge is the link, in the row and in the popover.
8. **Given** `variant`, a theme colour name or a callable taking the item, **When** the badges
   render, **Then** each takes that colour; **Given** `color`, a callable taking the item and
   returning a CSS colour, **When** it returns one, **Then** the badge is tinted with that colour
   in its style and it wins over `variant`; **When** it returns nothing, **Then** `variant`
   applies.
9. **Given** `icon`, an icon name or a callable taking the item, **When** the badges render,
   **Then** each draws that icon before its text, hidden from assistive technology.
10. **Given** `style` and `size`, **When** the badges render, **Then** they are drawn as for
    `ChoiceBadgeColumn`, with the same defaults.
11. **Given** the column, **When** the table renders, **Then** its badges are aligned to the start
    of the column, as text is.
12. **Given** a row with no related items, **When** the table renders, **Then** the cell shows
    the column's default.
13. **Given** a table with the column exported, **When** the export is written, **Then** the
    column's value is every item, comma-separated, and never markup.

### Edge cases

Behaviour of the code on `main` that these columns rely on, checked against it:

- **The template pack infers alignment** from the field behind a column and lets an alignment
  class in the column's own `attrs` win on every cell of it (`column_alignment_class` in
  `mvp_tables/templatetags/mvp_tables.py`). The columns state their alignment as such a class, so
  the inference never overrides them, and a developer's own class still wins over the column's.
- **The template pack fills in the project's wrap default** only when a column names neither
  `mvp-col-wrap` nor `mvp-col-nowrap` (`table_cell_attrs`). `BadgesColumn` names one, so its
  one-line or wrapped layout holds whatever `MVP_CONFIG["table"]["wrap"]` says.
- **The package's rules are built into the project's stylesheet**, through the
  `tailwind_css` its app configuration names, and neither template links a stylesheet. The
  table template and the table component each send the columns' script to the page's head portal
  (`bootstrap5-mvp.html` and `cotton/mvp_tables/table/index.html`), so a column works on a table
  page and in a table component.
- **django-tables2 swaps a choice field's value for its label** before a column draws it
  (`BoundRow` calls `get_<field>_display`). The columns key every mapping on the stored value,
  read again from the row.
- **A column used in a table drawn without the package's template pack** still draws its icon or
  badges, but without the script those templates send. The README says so.

## Requirements

### Functional requirements

**Shared by every column**

- **FR-001**: The package MUST offer `IconColumn`, `ChoiceBadgeColumn` and `BadgesColumn` from
  `mvp_tables.columns`, each a django-tables2 column subclass that accepts every argument its
  django-tables2 parent accepts.
- **FR-002**: Every argument a column takes per value or per item MUST accept a constant, a
  mapping keyed by stored value, or a callable, as each story states.
- **FR-003**: A column that maps stored values MUST key on the stored value, not the label
  django-tables2 displays for a choice. A failure to read the stored value MUST NOT be hidden:
  only the case where the row has no such value falls back to the displayed value.
- **FR-004**: Every column MUST give django-tables2's export plain text, never markup.
- **FR-005**: Every icon a column draws MUST be drawn through django-easy-icons and hidden from
  assistive technology, with its meaning given as text beside it or as an accessible name.
- **FR-006**: Every badge a column draws MUST show its label as text, so colour is never the only
  signal.
- **FR-007**: The columns' default classes MUST be added to a developer's `attrs`, never replace
  them, and a developer's alignment class MUST win.
- **FR-008**: The columns' stylesheet rules MUST be part of the project's built stylesheet, with
  nothing for the developer to link, and their script MUST be sent to the page by the package's
  table template and by the table component.
- **FR-009**: Values interpolated into a cell MUST be escaped (Constitution Article V).

**IconColumn (US-1)**

- **FR-010**: `IconColumn` MUST draw an icon named by `icon` on every row, or by `icons` from the
  row's stored value, and nothing when the mapping has no entry.
- **FR-011**: An `IconColumn` with `icon` and no `accessor` or `empty_values` of its own MUST draw
  on every row and MUST NOT be sortable unless the developer says otherwise.
- **FR-012**: `IconColumn` MUST give each icon an accessible name and tooltip from `label`, else
  the cell's displayed value, else the column heading.
- **FR-013**: `IconColumn` MUST accept `variant` for the icon's colour and `size` of `sm`, `md`
  (default) or `lg`.
- **FR-014**: An icon chosen by value MUST carry the class `mvp-<column>-<value>`; a fixed icon
  MUST carry none.
- **FR-015**: With `linkify`, the icon MUST be the link.
- **FR-016**: `IconColumn` MUST be centred and as narrow as its icon by default.

**ChoiceBadgeColumn (US-2)**

- **FR-020**: `ChoiceBadgeColumn` MUST draw the choice's label as one badge per cell.
- **FR-021**: It MUST accept `variants` (unmapped values neutral), `icons`, `style` (`soft`
  default, `outline`, `dash`, `solid`, `ghost`), `size` (`xs`, `sm` default, `md`, `lg`) and
  `align` (`center` default, `start`, `end`).
- **FR-022**: Each badge MUST carry the class `mvp-<column>-<value>`.
- **FR-023**: Sorting MUST be by the stored value, and an empty value MUST show the column's
  default rather than an empty badge.

**BadgesColumn (US-3)**

- **FR-030**: `BadgesColumn` MUST accept every `ManyToManyColumn` argument (`transform`, `filter`,
  `linkify_item`) and draw each item as a badge.
- **FR-031**: It MUST draw the first `limit` items (default 3, `None` for all) and, when more
  remain, a button stating how many, whose accessible name names them, opening a popover of every
  item with a title naming the row and the column.
- **FR-032**: The popover MUST open under its button, stay on screen, close on scroll, Escape and
  a click outside, and have an id unique on the page that does not depend on a model.
- **FR-033**: It MUST accept `wrap` (default off), `variant`, `color` (a CSS colour from the item,
  winning over `variant` when given), `icon`, `style` and `size`.
- **FR-034**: With `linkify_item`, each badge MUST be the link, in the row and in the popover.
- **FR-035**: Its badges MUST be aligned to the start of the column.

**The shared badge**

- **FR-040**: The package MUST draw every badge, in either badge column, from one place, and the
  template pack MUST be able to use it.

**Documentation, dependency and demo**

- **FR-050**: The README MUST document each column, its arguments, its value class and its export
  text, and its *Scope & philosophy* MUST say that the package offers columns of its own alongside
  django-tables2's, while a table is still written with django-tables2.
- **FR-051**: django-easy-icons MUST be a direct dependency of the package.
- **FR-052**: The demo MUST carry a samples table page using all three columns, a sample's page
  the open icon leads to, and a page showing each column option beside its declaration, with a
  seed command for their data. Declarations shown on that page MUST NOT be read from source at
  request time.
- **FR-053**: The CHANGELOG MUST record the three columns.

### Key entities

- **Stored value**: the value a field holds for a row, before django-tables2 replaces a choice
  with its label. Every mapping a column takes is keyed on it.
- **Value class**: `mvp-<column>-<value>`, the class a choice badge or a value icon carries for a
  project's own CSS.
- **Badge**: one item drawn in the theme's badge markup, with its label as text, a colour, a
  style and a size, and optionally an icon and a link.

## Success criteria

- **SC-001**: A developer declares each of the three columns in a table with one line and no
  template of their own, and the table renders on a table page and in a table component.
- **SC-002**: The demo's samples table page and its column options page, seeded with the demo's
  seed command, match the prototype's `/samples/` and `/columns/` at 1440×900 and 390×800, with
  one `+N` popover opened on each.
- **SC-003**: Every icon cell on the demo's samples page has an accessible name, every badge shows
  its label as text, and no two elements on either page share an id.
- **SC-004**: Exporting the demo's samples table writes text for every column, with no markup in
  any cell.
- **SC-005**: A project restyles one choice value with one CSS rule on its value class, shown on
  the demo's column options page.

## Clarifications

### 2026-12-10

- Q: How many stories, and is a site user's work with the popover a story of its own? → A: One
  story per column, three now, as the maintainer ruled. What a site user does with a column
  (opening the popover, reading a tooltip) is a scenario under the column that draws it.
  (`decisions.md` D1.)
- Q: Does `BadgesColumn` centre its badges like `ChoiceBadgeColumn`? → A: No. A single badge is
  centred, a row of badges is aligned to the start, as text is. (US-2 scenario 5, US-3 scenario
  11, `decisions.md` D3.)
- Q: What does a boolean `IconColumn` draw for `False`? → A: Nothing, unless the mapping names
  `False`. (US-1 scenario 4, `decisions.md` D5.)
- Q: What happens when the stored value cannot be read? → A: Only a missing value falls back to
  the displayed one. Any other error surfaces. (FR-003, `decisions.md` D6.)
- Q: Does the popover list only the hidden items? → A: Every item, so the list reads whole.
  (US-3 scenario 3, `decisions.md` D7.)

## Boundary

In this feature:

- `IconColumn`, `ChoiceBadgeColumn` and `BadgesColumn`, the shared badge, the stylesheet rules and
  the script they need, their tests, their README section, the README scope change and the
  CHANGELOG entry.
- django-easy-icons as a direct dependency.
- The demo's samples catalogue: the samples table page, a sample's page, the column options page,
  and the keyword and person filters the badges link to, with their seed command.

Not in this feature:

- Any column beyond these three. Each later column is a new story in this specification.
- A popover placed by CSS anchor positioning in place of the script.
- A column options page in the package's own documentation site. The demo's page is the only one.

## Assumptions

- The columns are drawn in Python, not by rendering a component per cell, because a component
  render per cell is too slow on a long table (`decisions.md` D2).
- django-easy-icons decides what an unknown icon name does; the columns add no rule of their own.
- The demo's icon font comes from a CDN, as it does on `main` today.
