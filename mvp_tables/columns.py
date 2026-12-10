"""Columns that draw a value as an icon or as badges, on top of django-tables2.

Each is a django-tables2 column: it takes every argument ``Column`` takes
(``verbose_name``, ``accessor``, ``attrs``, ``linkify``, ``orderable`` ...) and
adds a few of its own. What a cell says is always in text as well as in colour
or an icon (WCAG 1.4.1, 1.1.1).

PROTOTYPE: written to be looked at, not merged. See PROTOTYPE.md.
"""

from django.utils.html import format_html, format_html_join
from django.utils.text import slugify
from django_tables2 import columns
from django_tables2.columns.base import LinkTransform
from django_tables2.utils import call_with_appropriate
from easy_icons.utils import icon as render_icon

#: daisyUI's badge colours.
VARIANTS = (
    "neutral",
    "primary",
    "secondary",
    "accent",
    "info",
    "success",
    "warning",
    "error",
)
STYLES = ("soft", "outline", "dash", "solid", "ghost")
SIZES = ("xs", "sm", "md", "lg")


def _merge_attrs(defaults, attrs):
    """Add the column's default classes to ``attrs`` without dropping the caller's."""
    merged = {part: dict(values) for part, values in (attrs or {}).items()}
    for part, classes in defaults.items():
        values = merged.setdefault(part, {})
        values["class"] = f"{classes} {values.get('class', '')}".strip()
    return merged


def _pick(spec, raw, kwargs):
    """Resolve a per-value setting: a constant, a mapping of values, or a callable."""
    if spec is None:
        return None
    if callable(spec):
        return call_with_appropriate(spec, {"value": raw, **kwargs})
    if isinstance(spec, dict):
        if raw in spec:
            return spec[raw]
        return spec.get(str(raw))
    return spec


def _raw(bound_column, record, value):
    """The stored value behind a cell, before django-tables2 swaps in a choice's label."""
    try:
        return bound_column.accessor.resolve(record, quiet=True)
    except Exception:  # noqa: BLE001 - a prototype: fall back to what the cell shows
        return value


def value_class(bound_column, raw):
    """A class naming the column and the stored value, for a project's own CSS.

    ``mvp-status-in-review`` for the value ``"in_review"`` of a column named
    ``status``. Prefixed so it can never meet a daisyUI or Tailwind class, and
    carrying the column's name so ``"open"`` in two columns stays two classes.
    """
    if raw is None or raw == "":
        return ""
    column = slugify(bound_column.name).replace("_", "-")
    value = slugify(str(raw)).replace("_", "-")
    return f"mvp-{column}-{value}" if value else ""


def badge_classes(variant=None, style="soft", size="sm"):
    """The class list for one daisyUI badge, the same one ``<c-badge>`` draws."""
    classes = ["badge", f"badge-{size}" if size else ""]
    if style and style != "solid":
        classes.append(f"badge-{style}")
    if variant:
        classes.append(f"badge-{variant}")
    return " ".join(c for c in classes if c)


def _badge(text, *, variant=None, style="soft", size="sm", color=None, href=None, icon=None, extra=""):
    """One badge: a link when it has an address, a span when it does not."""
    css = f"{badge_classes(None if color else variant, style, size)} {extra}".strip()
    style_attr = f"--badge-color: {color}" if color else ""
    inner = (
        format_html("{}<span>{}</span>", render_icon(icon, **{"aria-hidden": "true"}), text)
        if icon
        else format_html("<span>{}</span>", text)
    )
    if href:
        return format_html(
            '<a class="{} mvp-badge-link" href="{}" style="{}">{}</a>',
            css,
            href,
            style_attr,
            inner,
        )
    return format_html('<span class="{}" style="{}">{}</span>', css, style_attr, inner)


class IconColumn(columns.Column):
    """A column that shows an icon instead of its value.

    The icon is named through django-easy-icons, so any name the project's
    icon packs register works. The value is kept as the icon's accessible name
    and its tooltip, so the column still says what it holds.

    Arguments:
        icon: the icon's name, the same for every row. Or a callable taking any
            of ``value``, ``record``, ``table`` and returning a name.
        icons: a mapping of stored value to icon name, for a choice or a
            boolean field. A value missing from it draws nothing.
        variant: the icon's colour: a daisyUI colour name, a mapping of stored
            value to one, or a callable. Leave empty for the text colour.
        label: what the icon means, for a screen reader and the tooltip. A
            string, a mapping, or a callable. Defaults to the cell's own value
            (a choice's label), or the column heading for a fixed icon.
        size: ``"sm"``, ``"md"`` (default) or ``"lg"``.
        linkify: as on any django-tables2 column. The icon becomes the link.

    The column is centred and as narrow as its icon. Both are classes in its
    ``attrs`` and can be overridden there.
    """

    def __init__(self, icon=None, icons=None, variant=None, label=None, size="md", **kwargs):
        kwargs["attrs"] = _merge_attrs(
            {"td": "text-center mvp-col-shrink", "th": "text-center mvp-col-shrink"},
            kwargs.get("attrs"),
        )
        kwargs.setdefault("default", "")
        if icon is not None and "accessor" not in kwargs and "empty_values" not in kwargs:
            # A fixed icon with no field behind it draws on every row: it reads
            # the row's key, which every row has, and sorts by nothing.
            kwargs["accessor"] = "pk"
            kwargs["empty_values"] = ()
            kwargs.setdefault("orderable", False)
        super().__init__(**kwargs)
        self.icon = icon
        self.icons = icons
        self.variant = variant
        self.label = label
        self.size = size

    def render(self, value, record, bound_column, table):
        """Draw the icon with its meaning attached."""
        raw = _raw(bound_column, record, value)
        ctx = {"record": record, "table": table}
        name = _pick(self.icon, raw, ctx) if self.icon is not None else _pick(self.icons, raw, ctx)
        if not name:
            return ""
        label = _pick(self.label, raw, ctx)
        if label is None:
            label = value if value not in (None, "", True, False) else bound_column.header
        variant = _pick(self.variant, raw, ctx)
        css = f"mvp-icon-cell mvp-icon-cell-{self.size}"
        if self.icon is None:
            css = f"{css} {value_class(bound_column, raw)}".strip()
        if variant:
            css += f" text-{variant}"
        return format_html(
            '<span class="{}" role="img" aria-label="{}" title="{}">{}</span>',
            css,
            label,
            label,
            render_icon(name, **{"aria-hidden": "true"}),
        )

    def value(self, value, record, bound_column, table):
        """The text an export writes: what the icon means, never its markup."""
        raw = _raw(bound_column, record, value)
        label = _pick(self.label, raw, {"record": record, "table": table})
        return label if label is not None else value


class ChoiceBadgeColumn(columns.Column):
    """A column that shows a choice field's label as a badge, centred.

    Arguments:
        variants: a mapping of stored value to a daisyUI colour (``"success"``,
            ``"warning"`` ...), or a callable. A value missing from it is neutral.
        icons: an optional mapping of stored value to an icon name, drawn
            before the label inside the badge.
        style: ``"soft"`` (default), ``"outline"``, ``"dash"``, ``"solid"`` or ``"ghost"``.
        size: ``"xs"``, ``"sm"`` (default), ``"md"`` or ``"lg"``.
        align: ``"center"`` (default), ``"start"`` or ``"end"``.

    Sorting is by the stored value, as for any field column.
    """

    def __init__(
        self,
        variants=None,
        icons=None,
        style="soft",
        size="sm",
        align="center",
        **kwargs,
    ):
        kwargs["attrs"] = _merge_attrs(
            {"td": f"text-{align} mvp-col-shrink", "th": f"text-{align}"},
            kwargs.get("attrs"),
        )
        super().__init__(**kwargs)
        self.variants = variants
        self.icons = icons
        self.style = style
        self.size = size

    def render(self, value, record, bound_column, table):
        """Draw the label as a badge in the value's colour."""
        raw = _raw(bound_column, record, value)
        ctx = {"record": record, "table": table}
        return _badge(
            value,
            variant=_pick(self.variants, raw, ctx) or "neutral",
            style=self.style,
            size=self.size,
            icon=_pick(self.icons, raw, ctx),
            extra=value_class(bound_column, raw),
        )

    def value(self, value):
        """The text an export writes: the choice's label."""
        return value


class BadgesColumn(columns.ManyToManyColumn):
    """A column that shows a row's related items as a row of badges.

    For tags, keywords, people, groups: anything in a ``ManyToManyField`` or a
    reverse relation. Takes every argument ``ManyToManyColumn`` takes
    (``transform``, ``filter``, ``linkify_item``) and these:

    Arguments:
        limit: how many badges to draw before the rest fold into a ``+N``
            badge that opens the full list. ``None`` draws them all. Default 3.
        wrap: let the badges wrap onto more lines rather than keep the row one
            line tall. Default ``False``.
        variant: a daisyUI colour for every badge, or a callable taking the
            item and returning one.
        color: a callable taking the item and returning a CSS colour, for a
            model that stores its own (a tag's hex colour, say). Wins over
            ``variant``.
        icon: an icon name drawn in every badge, or a callable taking the item.
        style, size: as on :class:`ChoiceBadgeColumn`.

    ``linkify_item`` turns each badge into a link, to the item's own page or,
    with a callable, to the table filtered by it.
    """

    def __init__(
        self,
        limit=3,
        wrap=False,
        variant=None,
        color=None,
        icon=None,
        style="soft",
        size="sm",
        **kwargs,
    ):
        kwargs["attrs"] = _merge_attrs(
            {"td": "mvp-col-wrap" if wrap else "mvp-col-nowrap"}, kwargs.get("attrs")
        )
        super().__init__(**kwargs)
        self.limit = limit
        self.wrap = wrap
        self.variant = variant
        self.color = color
        self.icon = icon
        self.style = style
        self.size = size

    def _item_badge(self, item):
        def per_item(spec):
            return spec(item) if callable(spec) else spec

        href = None
        if isinstance(getattr(self, "linkify_item", None), LinkTransform):
            href = self.linkify_item.compose_url(record=item)
        return _badge(
            self.transform(item),
            variant=per_item(self.variant),
            color=per_item(self.color),
            icon=per_item(self.icon),
            style=self.style,
            size=self.size,
            href=href,
        )

    def render(self, value, record, bound_column):
        """Draw up to ``limit`` badges, and a ``+N`` badge opening the rest."""
        items = list(self.filter(value))
        if not items:
            return self.default
        shown = items if self.limit is None else items[: self.limit]
        rest = [] if self.limit is None else items[self.limit :]
        badges = format_html_join("", "{}", ((self._item_badge(i),) for i in shown))
        more = ""
        if rest:
            pop_id = f"mvp-more-{bound_column.name}-{record.pk}"
            names = ", ".join(str(self.transform(i)) for i in rest)
            more = format_html(
                '<button type="button" class="{} mvp-badges-more" popovertarget="{}" '
                'aria-label="{} more: {}" title="{}">+{}</button>'
                '<div popover id="{}" class="mvp-badges-popover">'
                '<p class="mvp-badges-popover-title">{} · {}</p>'
                '<div class="mvp-badges mvp-badges-wrap">{}</div></div>',
                badge_classes(None, "ghost", self.size),
                pop_id,
                len(rest),
                names,
                names,
                len(rest),
                pop_id,
                str(record),
                bound_column.header,
                format_html_join("", "{}", ((self._item_badge(i),) for i in items)),
            )
        wrap = " mvp-badges-wrap" if self.wrap else ""
        return format_html('<div class="mvp-badges{}">{}{}</div>', wrap, badges, more)

    def value(self, value):
        """The text an export writes: every item, comma-separated."""
        return ", ".join(str(self.transform(i)) for i in self.filter(value))


__all__ = ["BadgesColumn", "ChoiceBadgeColumn", "IconColumn", "badge_classes", "value_class"]
