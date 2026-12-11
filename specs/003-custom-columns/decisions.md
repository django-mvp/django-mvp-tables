# FS-003 decisions

Each entry is a point the issue and the prototype left open, the reading chosen, and why it holds.
They were settled while the specification was written, with no questions put to the maintainer,
and can be overturned at review.

## D1 — One feature, one story per column

**Open:** whether the three columns are one feature or three, and whether what a site user does
with them (opening the list of related items, reading an icon's tooltip) is a story of its own.
**Chosen:** one feature, "a developer uses the package's custom table columns in their project",
with one story per column. Each column's options and what a site user does with what it draws are
scenarios under that column's story. A later column is a new story in this specification.
**Why:** the maintainer ruled the shape on 2026-12-10: one specification, one column per story, so
the same specification grows as columns are added. A site user does nothing with these columns
that they set out to do on its own: the popover and the tooltip are how a column draws its value.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D2 — Icons and badges are drawn in Python

**Open:** the package draws most markup through components; the columns could too.
**Chosen:** each cell's icon and badges are built in Python with Django's escaping helpers, using
the same theme classes the badge component draws.
**Why:** a component render per cell is slow on a long table, which is where these columns are
used. The prototype draws them this way and its look is the agreed one.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D3 — A single badge is centred, a row of badges starts at the edge

**Open:** the issue asked for centred choice badges; it said nothing about related-item badges.
**Chosen:** `ChoiceBadgeColumn` centres its badge by default (`align` changes it); `BadgesColumn`
aligns its badges to the start.
**Why:** the maintainer's decision on the prototype issue: a single badge reads like an icon, a
row of badges reads like text.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D4 — The value class is `mvp-<column>-<value>`

**Open:** the maintainer asked for a class carrying the value; its shape was not given.
**Chosen:** `mvp-` then the column name then the stored value, each slugified with hyphens. A
fixed icon carries none, since its value is only the row's key.
**Why:** the prefix keeps it clear of the theme's own classes (daisyUI has a `status-*` family),
and the column name keeps the same value in two columns apart. Taken from the prototype.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D5 — A boolean icon column maps only what it is given

**Open:** what an `IconColumn` over a boolean draws for `False`.
**Chosen:** nothing, unless the developer maps `False` too.
**Why:** a row without the flag reads cleaner empty than with a cross, and the developer who
wants a cross maps it. Taken from the prototype.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D6 — A failure to read the stored value is not hidden

**Open:** a lookup of the stored value that swallows every error shows the label.
**Chosen:** only a row with no such value falls back to the displayed value. Any other error
reaches the developer.
**Why:** a swallowed error would draw a wrong colour or no icon with no sign why. Only the accessor's
`ValueError` is caught.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D7 — The popover lists every item

**Open:** whether the `+N` popover lists only the hidden items or all of them.
**Chosen:** every item.
**Why:** the list then reads whole in one place. Taken from the prototype.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D8 — The popover's id does not depend on a model

**Open:** the prototype builds the id from the row's primary key, which a table over plain
dictionaries does not have.
**Chosen:** the id is unique on the page and built from something every row has.
**Why:** the id does not use `record.pk`, so a table over plain dictionaries gets one too.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D9 — The demo pages are ported, and the column options page shows fixed declarations

**Open:** the prototype's column options page reads each table's source at request time.
**Chosen:** the samples catalogue is ported to the demo as this feature's demo pages, and each
example's declaration is held as text the page shows, not read from source when a page is asked
for.
**Why:** reading source at request time was listed as a shortcut, and the success criteria are
measured on these pages.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D10 — django-easy-icons becomes a direct dependency

**Open:** the package imports django-easy-icons for the first time; today it is installed only
through django-mvp.
**Chosen:** declared as a direct runtime dependency.
**Why:** Constitution Article VII: nothing relied on transitively, and `deptry` would fail
otherwise.
**ADR:** none — recorded in `pyproject.toml` and the changelog; nothing downstream inherits a choice.

## D11 — The README's scope line changes

**Open:** *Scope & philosophy* says columns are the table's, written with django-tables2.
**Chosen:** it says the package offers columns of its own alongside django-tables2's, and that a
table is still written with django-tables2 as usual.
**Why:** the issue and the maintainer's decision on the prototype issue.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D12 — No goal is cited

**Open:** the issue's footer names no goal, and `GOALS.md` has none written.
**Chosen:** the specification cites none, as FS-002 does.
**Why:** there is nothing in `GOALS.md` to cite.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D13 — The popover's id is built from the table, the column and the row's position

**Open:** D8 left the choice to the plan.
**Chosen:** `mvp-more-<table token>-<column name>-<row counter>`. The row counter is
django-tables2's own count of rows drawn, which every row of every table has. The token is
a random value set once per table instance, so two tables on one page with a column of the same
name never share an id, and an id stays unique when a partial page swap replaces a region.
**Why:** it needs no model and no primary key, and a random token does not repeat the way a
memory address can once a partial page swap has freed the table that held it.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D14 — The stored value falls back to the displayed value only for a missing value

**Open:** which failure counts as "the row has no such value" (D6).
**Chosen:** the `ValueError` django-tables2's accessor raises when a lookup finds nothing. Every
other exception reaches the developer.
**Why:** it is the one signal the accessor gives for a missing value, and it keeps a table over
plain dictionaries working.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D15 — Article XII and the package's own columns

**Open:** Article XII says columns belong to the host project and the package adds no JavaScript
table behaviour. The approved specification gives the package columns of its own and a small
script for their popover.
**Chosen:** the package follows the specification. The script only places a popover, which is not
table behaviour such as sorting or paging, and the columns are subclasses of django-tables2's own
API, declared the way its documentation declares columns. The article's wording about columns is
the maintainer's to amend in its own pull request.
**Why:** the specification passed its gate with the README scope change stated, and the
constitution is amended deliberately, never in the middle of the work it affects.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D16 — A badge's own colour must be a hex colour

**Open:** the `color` option writes item data into an inline `style`
attribute, where escaping does not stop a `;` adding declarations.
**Chosen:** the badge emits `--badge-color` only for a hex colour (`#` and 3, 4, 6 or 8 hex digits).
Anything else is dropped and `variant` applies, the same as when `color` returns nothing.
**Why:** a tag's colour is stored data a user may have typed. Specification scenario 8 already
says a colour that is not returned falls back to `variant`.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D17 — The column's classes yield to a developer's alignment and wrap class

**Open:** adding classes beside a developer's own would leave two alignments on one cell.
**Chosen:** a developer's alignment, wrap or no-wrap class replaces the column's class of that
kind on that cell; every other class of theirs is kept. A callable class gets the column's classes
in front of its result.
**Why:** FR-007 says the developer's alignment wins and none of theirs is dropped.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D18 — The popover title names a model row, not any other row

**Open:** `str(record)` of a dictionary row would list its other values on the page.
**Chosen:** the title names the row by `str(record)` for a model instance and carries the column
heading alone otherwise.
**Why:** a row that is not a model has no name of its own to give.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D19 — A fixed icon with an empty heading needs a label

**Open:** a fixed icon with `verbose_name=""` and no `label` has an empty accessible name. The
specification's own example gives a `label`.
**Chosen:** no change to the specification. The README says a fixed icon with an empty heading
needs a `label`.
**Why:** FR-012 already names `label` first, and the one example the specification shows gives it.
**ADR:** none — local to this feature, nothing downstream inherits it.

## D20 — The badge class test was tightened after review

**Open:** the test of the `badge_classes` tag built its expected value with the code it tests.
**Chosen:** it compares against a literal class string. The tamper check flags this because the test was added earlier on this branch.
**Why:** a test that derives its expectation from the code under test cannot fail.
**ADR:** none — local to this feature, nothing downstream inherits it.
