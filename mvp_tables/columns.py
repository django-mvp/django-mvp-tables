"""Columns that draw a value as an icon or as badges, on top of django-tables2.

Each is a django-tables2 column: it takes every argument ``Column`` takes
(``verbose_name``, ``accessor``, ``attrs``, ``linkify``, ``orderable`` ...) and
adds a few of its own. What a cell says is always in text as well as in colour
or an icon (WCAG 1.4.1, 1.1.1).
"""

import secrets

from django.db import models
from django.utils.html import format_html, format_html_join
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext_lazy
from django_tables2 import columns
from django_tables2.columns.base import LinkTransform
from django_tables2.utils import call_with_appropriate
from easy_icons.utils import icon as render_icon

from mvp_tables.badges import Badge
from mvp_tables.templatetags.mvp_tables import ALIGNMENT_CLASSES

#: The classes that set how a cell wraps. A cell takes one of them.
WRAP_CLASSES = ("mvp-col-wrap", "mvp-col-nowrap")


class CellValues:
    """The helpers every column of this package shares, as static methods."""

    @staticmethod
    def setting(spec, stored, **context):
        """Resolve a per-value setting: a constant, a mapping or a callable.

        A mapping is read by the stored value, then by its string. A callable
        takes any of ``value``, ``record`` and ``table``, the first being the
        stored value. ``None`` is no setting.

        Args:
            spec: A constant, a mapping, a callable or ``None``.
            stored: The value stored behind the cell.
            **context: What a callable may also take, such as ``record`` and ``table``.

        Returns:
            The setting for this value.
        """
        if spec is None:
            return None
        if callable(spec):
            return call_with_appropriate(spec, {"value": stored, **context})
        if isinstance(spec, dict):
            if stored in spec:
                return spec[stored]
            return spec.get(str(stored))
        return spec

    @staticmethod
    def stored(bound_column, record, shown):
        """Return the value stored behind a cell, before a choice becomes its label.

        A ``ValueError`` from the accessor is its signal that the row has no such
        value, and gives ``shown``, the value as the cell displays it. Any other
        error reaches the developer. A property that raises ``ValueError``
        itself is read as a missing value too.

        Args:
            bound_column: The column the cell belongs to.
            record: The row.
            shown: The value as the cell displays it.

        Returns:
            The stored value, or ``shown`` when the row has none.
        """
        try:
            return bound_column.accessor.resolve(record)
        except ValueError:
            return shown

    @staticmethod
    def value_class(bound_column, stored):
        """Return a class naming the column and the stored value, for a project's CSS.

        ``mvp-status-in-review`` for the value ``"in_review"`` of a column named
        ``status``. Prefixed so it never meets a daisyUI or Tailwind class, and
        carrying the column's name so ``"open"`` in two columns stays two
        classes. Empty for an empty value.

        Args:
            bound_column: The column the cell belongs to.
            stored: The value stored behind the cell.

        Returns:
            The class, or an empty string.
        """
        if stored is None or stored == "":
            return ""
        column = slugify(bound_column.name).replace("_", "-")
        value = slugify(str(stored)).replace("_", "-")
        return f"mvp-{column}-{value}" if value else ""

    @staticmethod
    def merge_attrs(defaults, attrs):
        """Add a column's classes to the developer's ``attrs``, theirs after.

        ``defaults`` maps a cell part (``td``, ``th``) to the column's classes.
        Every class and every other attribute of the developer's is kept. When
        the developer's class names an alignment or a wrap class, the column's
        own class of that kind is dropped from that cell, so two never meet. A
        callable class is wrapped in one that puts the column's classes in front
        of its result.

        Args:
            defaults: The column's classes, by cell part.
            attrs: The ``attrs`` the developer gave the column, or ``None``.

        Returns:
            The merged ``attrs``, a new dict.
        """
        attrs = attrs or {}
        merged = {part: dict(values) for part, values in attrs.items()}
        for part, classes in defaults.items():
            values = dict(attrs.get(part, attrs.get("cell", {})))
            theirs = values.get("class")
            if callable(theirs):
                values["class"] = CellValues.callable_class(classes, theirs)
            else:
                values["class"] = CellValues.join_classes(classes, theirs)
            merged[part] = values
        return merged

    @staticmethod
    def callable_class(classes, theirs):
        """Wrap a callable class so the column's classes lead its result.

        Args:
            classes: The column's classes.
            theirs: The developer's callable.

        Returns:
            A callable taking the same keyword arguments, returning the class string.
        """

        def joined(**kwargs):
            return CellValues.join_classes(
                classes, call_with_appropriate(theirs, kwargs)
            )

        return joined

    @staticmethod
    def join_classes(classes, theirs):
        """Join the column's classes and the developer's, theirs replacing a kind.

        Args:
            classes: The column's classes, separated by spaces.
            theirs: The developer's classes, or ``None``.

        Returns:
            The classes of the cell, separated by spaces.
        """
        theirs = (theirs or "").split()
        own = classes.split()
        for kind in (ALIGNMENT_CLASSES, WRAP_CLASSES):
            if any(name in theirs for name in kind):
                own = [name for name in own if name not in kind]
        return " ".join([*own, *theirs])


class IconColumn(columns.Column):
    """A column that shows an icon instead of its value.

    The icon is named through django-easy-icons, so any name the project's icon
    packs register works. The cell's value stays as the icon's accessible name
    and its tooltip, so the column still says what it holds. A fixed icon whose
    heading is empty needs a ``label``, or its accessible name is empty.

    The column is centred and as narrow as its icon. Both are classes in its
    ``attrs``, and a developer's alignment class replaces the column's own.

    Args:
        icon: The icon's name, the same on every row, or a callable taking any of
            ``value``, ``record`` and ``table`` and returning a name.
        icons: A mapping of stored value to icon name, for a choice or a boolean
            field. A value missing from it draws nothing.
        variant: The icon's colour: a daisyUI colour name, a mapping of stored
            value to one, or a callable. Without one the icon takes the text
            colour.
        label: What the icon means, for a screen reader and the tooltip: a string,
            a mapping of stored value, or a callable. Defaults to the cell's
            displayed value, or the column heading for a fixed icon.
        size: ``"sm"``, ``"md"`` or ``"lg"``.
        **kwargs: Anything ``django_tables2.Column`` takes, such as ``linkify``.
    """

    def __init__(
        self, icon=None, icons=None, variant=None, label=None, size="md", **kwargs
    ):
        kwargs["attrs"] = CellValues.merge_attrs(
            {"td": "text-center mvp-col-shrink", "th": "text-center mvp-col-shrink"},
            kwargs.get("attrs"),
        )
        kwargs.setdefault("default", "")
        if (
            icon is not None
            and "accessor" not in kwargs
            and "empty_values" not in kwargs
        ):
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
        """Draw the icon with its meaning attached.

        Args:
            value: The value as the cell displays it.
            record: The row.
            bound_column: The column the cell belongs to.
            table: The table.

        Returns:
            The cell's markup, or an empty string when the value has no icon.
        """
        stored = CellValues.stored(bound_column, record, value)
        context = {"record": record, "table": table}
        spec = self.icons if self.icon is None else self.icon
        name = CellValues.setting(spec, stored, **context)
        if not name:
            return ""
        label = CellValues.setting(self.label, stored, **context)
        if label is None and self.icon is not None:
            label = bound_column.header
        elif label is None:
            shown = value not in (None, "", True, False)
            label = value if shown else bound_column.header
        variant = CellValues.setting(self.variant, stored, **context)
        classes = f"mvp-icon-cell mvp-icon-cell-{self.size}"
        if self.icon is None:
            classes = f"{classes} {CellValues.value_class(bound_column, stored)}"
        if variant:
            classes = f"{classes} text-{variant}"
        return format_html(
            '<span class="{}" role="img" aria-label="{}" title="{}">{}</span>',
            classes.strip(),
            label,
            label,
            render_icon(name, **{"aria-hidden": "true"}),
        )

    def value(self, value, record, bound_column, table):
        """Return the text an export writes: what the icon means, never its markup.

        Args:
            value: The value as the cell displays it.
            record: The row.
            bound_column: The column the cell belongs to.
            table: The table.

        Returns:
            The label when one is given, the column heading for a fixed icon,
            otherwise the displayed value.
        """
        stored = CellValues.stored(bound_column, record, value)
        label = CellValues.setting(self.label, stored, record=record, table=table)
        if label is None and self.icon is not None:
            return bound_column.header
        return label if label is not None else value


class ChoiceBadgeColumn(columns.Column):
    """A column that shows a choice field's label as a badge.

    The badge's colour comes from the stored value, never from the label, and the
    label stays as its text, so the cell reads without the colour. A row whose
    value is empty shows the column's ``default`` and no badge. Sorting is by the
    stored value, as for any field column.

    The column is centred. Both the cell and the heading carry the alignment class
    in their ``attrs``, and a developer's alignment class replaces it.

    Args:
        variants: A mapping of stored value to a daisyUI colour name, or a callable
            taking any of ``value``, ``record`` and ``table``. A value it does not
            hold is neutral.
        icons: A mapping of stored value to an icon name, or a callable. The icon
            is drawn before the label and hidden from assistive technology.
        style: ``"soft"``, ``"outline"``, ``"dash"``, ``"solid"`` or ``"ghost"``.
        size: ``"xs"``, ``"sm"``, ``"md"`` or ``"lg"``.
        align: ``"center"``, ``"start"`` or ``"end"``.
        **kwargs: Anything ``django_tables2.Column`` takes, such as ``linkify``.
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
        kwargs["attrs"] = CellValues.merge_attrs(
            {"td": f"text-{align} mvp-col-shrink", "th": f"text-{align}"},
            kwargs.get("attrs"),
        )
        super().__init__(**kwargs)
        self.variants = variants
        self.icons = icons
        self.style = style
        self.size = size

    def render(self, value, record, bound_column, table):
        """Draw the label as a badge in the stored value's colour.

        Args:
            value: The value as the cell displays it: the choice's label.
            record: The row.
            bound_column: The column the cell belongs to.
            table: The table.

        Returns:
            The badge's markup.
        """
        stored = CellValues.stored(bound_column, record, value)
        context = {"record": record, "table": table}
        return Badge(
            text=value,
            variant=CellValues.setting(self.variants, stored, **context) or "neutral",
            style=self.style,
            size=self.size,
            icon=CellValues.setting(self.icons, stored, **context),
            css_class=CellValues.value_class(bound_column, stored),
        ).render()

    def value(self, value):
        """Return the text an export writes: the choice's label.

        Args:
            value: The value as the cell displays it.

        Returns:
            The label.
        """
        return value


class BadgesColumn(columns.ManyToManyColumn):
    """A column that shows a row's related items as a row of badges.

    For tags, keywords, people or groups: anything in a ``ManyToManyField`` or a
    reverse relation. It takes every argument ``ManyToManyColumn`` takes
    (``transform``, ``filter``, ``linkify_item``) and the ones below. Django-tables2
    asks each row for the relation, so ``prefetch_related`` it on the queryset.

    The first ``limit`` items are badges. When more remain, a button states how
    many and opens a popover listing every item, under a title naming the row
    (for a model instance) and the column. The badges are aligned to the start
    of the column by the template pack, as text is.

    Args:
        limit: How many badges to draw before the rest fold into a button that
            opens the full list. ``None`` draws them all.
        wrap: Let the badges wrap onto more lines, rather than keep the row one
            line tall.
        variant: A daisyUI colour name for every badge, or a callable taking the
            item and returning one.
        color: A callable taking the item and returning a hex colour, for an item
            that stores its own. It wins over ``variant`` when it returns one.
        icon: An icon name drawn in every badge, or a callable taking the item.
        style: ``"soft"``, ``"outline"``, ``"dash"``, ``"solid"`` or ``"ghost"``.
        size: ``"xs"``, ``"sm"``, ``"md"`` or ``"lg"``.
        **kwargs: Anything ``ManyToManyColumn`` takes, such as ``linkify_item``.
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
        kwargs["attrs"] = CellValues.merge_attrs(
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

    @staticmethod
    def item_setting(spec, item):
        """Resolve a setting that is a constant or a callable taking the item.

        Args:
            spec: A constant, a callable or ``None``.
            item: The related item.

        Returns:
            The setting for this item.
        """
        return spec(item) if callable(spec) else spec

    @staticmethod
    def popover_id(table, bound_column, bound_row):
        """Return an id for a row's popover that is unique on the page.

        Built from a token set once on the table, the column's name and the
        row's position, so it needs no primary key and two tables with a column
        of the same name never share one.

        Args:
            table: The table.
            bound_column: The column the cell belongs to.
            bound_row: The row, which carries its position.

        Returns:
            The id.
        """
        if not hasattr(table, "mvp_popover_token"):
            table.mvp_popover_token = secrets.token_hex(4)
        name = slugify(bound_column.name)
        return f"mvp-more-{table.mvp_popover_token}-{name}-{bound_row.row_counter}"

    def item_badge(self, item):
        """Draw one item as a badge, a link when ``linkify_item`` is given.

        Args:
            item: The related item.

        Returns:
            The badge's markup.
        """
        href = None
        if isinstance(getattr(self, "linkify_item", None), LinkTransform):
            href = self.linkify_item.compose_url(record=item)
        return Badge(
            text=self.transform(item),
            variant=self.item_setting(self.variant, item),
            color=self.item_setting(self.color, item),
            icon=self.item_setting(self.icon, item),
            style=self.style,
            size=self.size,
            href=href,
        ).render()

    def popover_title(self, record, bound_column):
        """Return the popover's title: the row, when it is a model, and the column.

        Args:
            record: The row.
            bound_column: The column the cell belongs to.

        Returns:
            The title text.
        """
        if isinstance(record, models.Model):
            return format_html(
                _("{row} · {column}"), row=record, column=bound_column.header
            )
        return format_html("{}", bound_column.header)

    def render(self, value, record, bound_column, bound_row, table):
        """Draw up to ``limit`` badges and a button opening the full list.

        Args:
            value: The related items, as django-tables2 reads them from the row.
            record: The row.
            bound_column: The column the cell belongs to.
            bound_row: The row, which carries its position.
            table: The table.

        Returns:
            The cell's markup, or the column's default when there are no items.
        """
        items = list(self.filter(value))
        if not items:
            return self.default
        limit = len(items) if self.limit is None else self.limit
        badges = format_html_join(
            "", "{}", ((self.item_badge(item),) for item in items[:limit])
        )
        rest = items[limit:]
        more = ""
        if rest:
            popover_id = self.popover_id(table, bound_column, bound_row)
            names = ", ".join(str(self.transform(item)) for item in rest)
            more = format_html(
                '<button type="button" class="{} mvp-badges-more" '
                'popovertarget="{}" aria-label="{}" title="{}">+{}</button>'
                '<div popover id="{}" class="mvp-badges-popover">'
                '<p class="mvp-badges-popover-title">{}</p>'
                '<div class="mvp-badges mvp-badges-wrap">{}</div></div>',
                Badge.class_list(None, "ghost", self.size),
                popover_id,
                ngettext_lazy(
                    "{count} more: {names}", "{count} more: {names}", len(rest)
                ).format(count=len(rest), names=names),
                names,
                len(rest),
                popover_id,
                self.popover_title(record, bound_column),
                format_html_join(
                    "", "{}", ((self.item_badge(item),) for item in items)
                ),
            )
        wrap = " mvp-badges-wrap" if self.wrap else ""
        return format_html('<div class="mvp-badges{}">{}{}</div>', wrap, badges, more)

    def value(self, value):
        """Return the text an export writes: every item, comma-separated.

        Args:
            value: The related items.

        Returns:
            The items' text, never markup.
        """
        return ", ".join(str(self.transform(item)) for item in self.filter(value))
