# Columns and badges

The columns are in `mvp_tables.columns`. Each subclasses a django-tables2 column and takes every
argument that column takes, and the arguments below as well.

| Class | Subclass of | Arguments | Guide |
| --- | --- | --- | --- |
| `IconColumn` | `Column` | `icon=None`, `icons=None`, `variant=None`, `label=None`, `size="md"` | [Showing an icon](../developer/showing-an-icon.md) |
| `ChoiceBadgeColumn` | `Column` | `variants=None`, `icons=None`, `style="soft"`, `size="sm"`, `align="center"` | [Showing a choice as a badge](../developer/showing-a-choice-as-a-badge.md) |
| `BadgesColumn` | `ManyToManyColumn` | `limit=3`, `wrap=False`, `variant=None`, `color=None`, `icon=None`, `style="soft"`, `size="sm"` | [Showing related items as badges](../developer/showing-related-items-as-badges.md) |

`CellValues` holds the helpers the columns share, as static methods: resolving a setting that is
a constant, a mapping or a callable, and merging a developer's `attrs` with a column's own. A
column of your own can use it. See
[Drawing a badge or a cell of your own](../developer/drawing-a-badge-or-a-cell-of-your-own.md).

## `mvp_tables.badges.Badge`

One badge, drawn as a link when it has an `href` and as a span when it does not.

| Field | Default | What it is |
| --- | --- | --- |
| `text` | required | What the badge says. Escaped when drawn. |
| `variant` | `None` | A daisyUI colour name such as `"success"`. |
| `style` | `"soft"` | `soft`, `outline`, `dash`, `solid` or `ghost`. |
| `size` | `"sm"` | `xs`, `sm`, `md` or `lg`. |
| `color` | `None` | The badge's own hex colour, which replaces `variant`. Any other value is dropped. |
| `href` | `None` | The address the badge links to. |
| `icon` | `None` | The name of an icon drawn before the text. |
| `css_class` | `""` | Extra classes on the badge. |

`Badge.class_list(variant, style, size)` returns the class list as a string.

## Column classes

The classes that set how a column wraps and aligns are named `mvp-col-…`. They are listed in
[Width and wrapping](../developer/width-and-wrapping.md) and
[Inferred alignment](../developer/inferred-alignment.md).
