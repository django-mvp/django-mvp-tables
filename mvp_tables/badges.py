"""The badge the badge columns draw with, and the class list a template can ask for."""

import re
from dataclasses import dataclass

from django.utils.html import format_html
from easy_icons.utils import icon as render_icon

#: A colour a badge may carry of its own: ``#`` and 3, 4, 6 or 8 hex digits.
HEX_COLOR = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")


@dataclass(frozen=True)
class Badge:
    """One badge: a link when it has an address and a span when it does not.

    ``color`` is the badge's own colour, for an item that stores one. It replaces
    ``variant`` only when it is a hex colour. Any other value is dropped, because
    escaping does not stop a value carrying ``;`` from adding declarations to the
    ``style`` attribute it is written into.

    Args:
        text: What the badge says. Escaped when drawn.
        variant: A daisyUI colour name such as ``"success"``, or ``None``.
        style: ``"soft"``, ``"outline"``, ``"dash"``, ``"solid"`` or ``"ghost"``.
        size: ``"xs"``, ``"sm"``, ``"md"`` or ``"lg"``.
        color: The badge's own hex colour, which replaces ``variant``.
        href: The address the badge links to. Without one it is a span.
        icon: The name of an icon drawn before the text.
        css_class: Extra classes on the badge.
    """

    text: object
    variant: str | None = None
    style: str | None = "soft"
    size: str | None = "sm"
    color: str | None = None
    href: str | None = None
    icon: str | None = None
    css_class: str = ""

    @classmethod
    def class_list(cls, variant=None, style="soft", size="sm"):
        """Return the classes of one badge, as a string.

        Size, then style, then variant. The ``solid`` style has no class of its own.

        Args:
            variant: A daisyUI colour name, or ``None`` for no colour class.
            style: The badge style.
            size: The badge size.

        Returns:
            The classes, separated by spaces.
        """
        classes = ["badge"]
        if size:
            classes.append(f"badge-{size}")
        if style and style != "solid":
            classes.append(f"badge-{style}")
        if variant:
            classes.append(f"badge-{variant}")
        return " ".join(classes)

    def render(self):
        """Return the badge as safe markup: a link when ``href`` is set, else a span.

        Returns:
            The badge's HTML, escaped.
        """
        color = self.color if self.color and HEX_COLOR.fullmatch(self.color) else None
        classes = self.class_list(
            None if color else self.variant, self.style, self.size
        )
        if self.href:
            classes = f"{classes} mvp-badge-link"
        if self.css_class:
            classes = f"{classes} {self.css_class}"
        style = format_html(' style="--badge-color: {}"', color) if color else ""
        inner = format_html("<span>{}</span>", self.text)
        if self.icon:
            inner = format_html(
                "{}{}", render_icon(self.icon, **{"aria-hidden": "true"}), inner
            )
        if self.href:
            return format_html(
                '<a class="{}" href="{}"{}>{}</a>', classes, self.href, style, inner
            )
        return format_html('<span class="{}"{}>{}</span>', classes, style, inner)
