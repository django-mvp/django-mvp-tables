# FS-003 planning notes

Notes for research and planning, one per paragraph. The build answers each by name.

**The prototype.** This feature is the whole of "The features" in `PROTOTYPE.md` on the
`prototype-table-columns` branch
([#30](https://github.com/django-mvp/django-mvp-tables/issues/30)). Its screens (`/samples/`,
`/samples/<pk>/`, `/columns/`, and the samples table filtered by a keyword and by a person) and
the decisions recorded under "Sam's decisions" are agreed.

**Shared piece 1: one badge helper.** One helper gives one badge's classes and markup. Both badge
columns use it, and it is available to the template pack.

**Shared piece 2: one helper for a setting given as a constant, a mapping or a callable.** Every
column argument that varies by value or by item uses it.

**Shared piece 3: one helper that reads the stored value behind a cell.** django-tables2 swaps a
choice value for its label before `render`, so the columns read the stored value again through it.

**Drawn in Python.** Badges and icons are drawn in Python, not by Cotton per cell, and keep the
prototype's daisyUI classes and measured look.

**The look is ported, not redrawn.** The block headed "PROTOTYPE: the icon and badge columns" in
`mvp_tables/static/mvp_tables/tables.css`, `mvp_tables/static/mvp_tables/columns.js` (loaded from
both table templates' head portals) and the badge markup in `mvp_tables/columns.py` land at the
same paths on `main`. The plan names each.

**The demo.** `demo/specimens/` (the samples catalogue, the column options page and the seed
command) is ported to `main`'s demo as this feature's demo pages, and the success criteria are
measured there.

**Prototype shortcuts the build does not carry.** The popover id uses `record.pk`, and needs an
id that does not depend on a model. The stored-value helper swallows every error. The column
options page reads declarations with `inspect.getsource` at request time.
