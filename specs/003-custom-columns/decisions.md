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

## D2 — Icons and badges are drawn in Python

**Open:** the package draws most markup through components; the columns could too.
**Chosen:** each cell's icon and badges are built in Python with Django's escaping helpers, using
the same theme classes the badge component draws.
**Why:** a component render per cell is slow on a long table, which is where these columns are
used. The prototype draws them this way and its look is the agreed one.

## D3 — A single badge is centred, a row of badges starts at the edge

**Open:** the issue asked for centred choice badges; it said nothing about related-item badges.
**Chosen:** `ChoiceBadgeColumn` centres its badge by default (`align` changes it); `BadgesColumn`
aligns its badges to the start.
**Why:** the maintainer's decision on the prototype issue: a single badge reads like an icon, a
row of badges reads like text.

## D4 — The value class is `mvp-<column>-<value>`

**Open:** the maintainer asked for a class carrying the value; its shape was not given.
**Chosen:** `mvp-` then the column name then the stored value, each slugified with hyphens. A
fixed icon carries none, since its value is only the row's key.
**Why:** the prefix keeps it clear of the theme's own classes (daisyUI has a `status-*` family),
and the column name keeps the same value in two columns apart. Taken from the prototype.

## D5 — A boolean icon column maps only what it is given

**Open:** what an `IconColumn` over a boolean draws for `False`.
**Chosen:** nothing, unless the developer maps `False` too.
**Why:** a row without the flag reads cleaner empty than with a cross, and the developer who
wants a cross maps it. Taken from the prototype.

## D6 — A failure to read the stored value is not hidden

**Open:** the prototype's lookup of the stored value swallows every error and shows the label.
**Chosen:** only a row with no such value falls back to the displayed value. Any other error
reaches the developer.
**Why:** a swallowed error would draw a wrong colour or no icon with no sign why. The prototype
listed this as a shortcut the build must not carry.

## D7 — The popover lists every item

**Open:** whether the `+N` popover lists only the hidden items or all of them.
**Chosen:** every item.
**Why:** the list then reads whole in one place. Taken from the prototype.

## D8 — The popover's id does not depend on a model

**Open:** the prototype builds the id from the row's primary key, which a table over plain
dictionaries does not have.
**Chosen:** the id is unique on the page and built from something every row has.
**Why:** listed in the prototype as a shortcut the build must not carry; the plan chooses how.

## D9 — The demo pages are ported, and the column options page shows fixed declarations

**Open:** the prototype's column options page reads each table's source at request time.
**Chosen:** the samples catalogue is ported to the demo as this feature's demo pages, and each
example's declaration is held as text the page shows, not read from source when a page is asked
for.
**Why:** reading source at request time was listed as a shortcut, and the success criteria are
measured on these pages.

## D10 — django-easy-icons becomes a direct dependency

**Open:** the package imports django-easy-icons for the first time; today it is installed only
through django-mvp.
**Chosen:** declared as a direct runtime dependency.
**Why:** Constitution Article VII: nothing relied on transitively, and `deptry` would fail
otherwise.

## D11 — The README's scope line changes

**Open:** *Scope & philosophy* says columns are the table's, written with django-tables2.
**Chosen:** it says the package offers columns of its own alongside django-tables2's, and that a
table is still written with django-tables2 as usual.
**Why:** the issue and the maintainer's decision on the prototype issue.

## D12 — No goal is cited

**Open:** the issue's footer names no goal, and `GOALS.md` has none written.
**Chosen:** the specification cites none, as FS-002 does.
**Why:** there is nothing in `GOALS.md` to cite.
