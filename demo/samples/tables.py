"""The samples table, and one small table per column option for the options page."""

import django_tables2 as tables
from django.urls import reverse

from demo.samples.models import Sample
from mvp_tables.columns import BadgesColumn, ChoiceBadgeColumn, IconColumn

KIND_ICONS = {
    "rock": "sample.rock",
    "water": "sample.water",
    "soil": "sample.soil",
    "core": "sample.core",
    "gas": "sample.gas",
    "thin_section": "sample.thin-section",
}
STATUS_VARIANTS = {
    "draft": "neutral",
    "in_review": "info",
    "published": "success",
    "retracted": "error",
}
STATUS_ICONS = {
    "draft": "edit",
    "in_review": "clock",
    "published": "check",
    "retracted": "x",
}
ACCESS_ICONS = {"open": "unlock", "embargoed": "clock", "restricted": "lock"}
ACCESS_VARIANTS = {"open": "success", "embargoed": "warning", "restricted": "error"}


def samples_with_keyword(record):
    """Return the samples table address filtered to one keyword."""
    return f"{reverse('samples')}?keywords={record.pk}"


def samples_by_person(record):
    """Return the samples table address filtered to one person."""
    return f"{reverse('samples')}?contributors={record.pk}"


class SampleTable(tables.Table):
    """The samples page: every new column in a real table."""

    open = IconColumn(
        icon="view", label="Open sample", linkify=True, verbose_name="", orderable=False
    )
    code = tables.Column(linkify=True)
    kind = IconColumn(icons=KIND_ICONS, verbose_name="Type")
    name = tables.Column(attrs={"td": {"class": "mvp-col-grow"}})
    status = ChoiceBadgeColumn(variants=STATUS_VARIANTS)
    access = IconColumn(icons=ACCESS_ICONS, variant=ACCESS_VARIANTS)
    keywords = BadgesColumn(
        color=lambda keyword: keyword.color or None,
        linkify_item=samples_with_keyword,
    )
    contributors = BadgesColumn(
        icon="person",
        variant="neutral",
        style="ghost",
        limit=2,
        linkify_item=samples_by_person,
    )
    has_image = IconColumn(icons={True: "image"}, label={True: "Has an image"})
    dataset_url = IconColumn(
        icon="external-link",
        label="Open the dataset",
        linkify=lambda record: record.dataset_url or None,
        orderable=False,
        empty_values=(None, ""),
    )
    collected = tables.Column()

    class Meta:
        model = Sample
        template_name = "django_tables2/bootstrap5-mvp.html"
        attrs = {"class": "table table-pin-rows table-pin-cols"}
        row_headers = ("open", "code")
        order_by = ("-collected",)
        fields = (
            "open",
            "code",
            "kind",
            "name",
            "status",
            "access",
            "keywords",
            "contributors",
            "has_image",
            "dataset_url",
            "collected",
        )
        empty_text = "No samples match. Clear a filter to see more."


# One table per option, each with only the columns it shows.


class GalleryBase(tables.Table):
    """The code column every example starts from."""

    code = tables.Column(orderable=False)

    class Meta:
        model = Sample
        template_name = "django_tables2/bootstrap5-mvp.html"
        attrs = {"class": "table"}
        orderable = False
        row_headers = ("code",)
        fields = ("code",)


class IconFixedLinked(GalleryBase):
    """A fixed icon on every row, linked to the row or to any address."""

    open = IconColumn(icon="view", label="Open sample", linkify=True, verbose_name="")
    same_kind = IconColumn(
        icon="filter",
        label=lambda record: f"Every {record.get_kind_display().lower()} sample",
        linkify=lambda record: f"{reverse('samples')}?kind={record.kind}",
        verbose_name="",
    )
    dataset_url = IconColumn(
        icon="external-link",
        label="Open the dataset",
        linkify=lambda record: record.dataset_url or None,
        empty_values=(None, ""),
        verbose_name="Dataset",
    )

    class Meta(GalleryBase.Meta):
        fields = ("open", "same_kind", "code", "dataset_url")
        sequence = ("code", "dataset_url", "open", "same_kind")


class IconFromChoices(GalleryBase):
    """An icon for each stored value, in two sizes."""

    name = tables.Column()
    kind = IconColumn(icons=KIND_ICONS, verbose_name="Type")
    kind_large = IconColumn(
        icons=KIND_ICONS,
        accessor="kind",
        size="lg",
        variant="primary",
        verbose_name="Type, large",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "name", "kind", "kind_large")


class IconColoured(GalleryBase):
    """Icons coloured per value, and for yes or no."""

    access = IconColumn(icons=ACCESS_ICONS, variant=ACCESS_VARIANTS)
    has_image = IconColumn(icons={True: "image"}, label={True: "Has an image"})
    published = IconColumn(
        accessor="status",
        icons={"published": "check"},
        variant="success",
        label={"published": "Published"},
        verbose_name="Published",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "access", "has_image", "published")


class ChoiceDefault(GalleryBase):
    """A badge per choice, coloured per value or neutral."""

    status = ChoiceBadgeColumn(variants=STATUS_VARIANTS)
    kind = ChoiceBadgeColumn(verbose_name="Type, no colours given")

    class Meta(GalleryBase.Meta):
        fields = ("code", "status", "kind")


class ChoiceStyles(GalleryBase):
    """The four badge styles, with an icon per value inside the badge."""

    soft = ChoiceBadgeColumn(
        accessor="status",
        variants=STATUS_VARIANTS,
        icons=STATUS_ICONS,
        verbose_name="Soft, with icons",
    )
    outline = ChoiceBadgeColumn(
        accessor="status",
        variants=STATUS_VARIANTS,
        style="outline",
        verbose_name="Outline",
    )
    solid = ChoiceBadgeColumn(
        accessor="status", variants=STATUS_VARIANTS, style="solid", verbose_name="Solid"
    )
    dash = ChoiceBadgeColumn(
        accessor="status", variants=STATUS_VARIANTS, style="dash", verbose_name="Dash"
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "soft", "outline", "solid", "dash")


class ChoiceAligned(GalleryBase):
    """A badge column centred, and one lined up with the text."""

    name = tables.Column()
    centred = ChoiceBadgeColumn(
        accessor="access", variants=ACCESS_VARIANTS, verbose_name="Centred (default)"
    )
    start = ChoiceBadgeColumn(
        accessor="access", variants=ACCESS_VARIANTS, align="start", verbose_name="Start"
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "name", "centred", "start")


class BadgesLimited(GalleryBase):
    """Related items as badges, folded into +N past a limit."""

    keywords = BadgesColumn(
        linkify_item=samples_with_keyword, verbose_name="Keywords, first 3 then +N"
    )
    all_keywords = BadgesColumn(
        accessor="keywords", limit=None, verbose_name="Every keyword, one line"
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "keywords", "all_keywords")


class BadgesColoured(GalleryBase):
    """Badges in each item's own colour, or in one colour for all."""

    keywords = BadgesColumn(
        color=lambda keyword: keyword.color or None,
        limit=None,
        wrap=True,
        linkify_item=samples_with_keyword,
        attrs={"td": {"class": "mvp-col-max-md"}},
        verbose_name="The keyword's own colour, wrapped",
    )
    primary = BadgesColumn(
        accessor="keywords",
        variant="primary",
        style="outline",
        limit=2,
        verbose_name="One colour, outline",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "keywords", "primary")


class BadgesPeople(GalleryBase):
    """Badges with an icon, in the ghost style, each linking to a filter."""

    contributors = BadgesColumn(
        icon="person",
        variant="neutral",
        style="ghost",
        limit=2,
        linkify_item=samples_by_person,
    )
    contributors_solid = BadgesColumn(
        accessor="contributors",
        variant="secondary",
        limit=1,
        verbose_name="One then +N",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "contributors", "contributors_solid")


GALLERY = [
    (
        "Icon columns",
        [
            (
                "A fixed icon, linked",
                (
                    "The same icon on every row. linkify makes the icon the link, to "
                    "the row's own page or to any address a function returns. A row "
                    "with no address shows nothing."
                ),
                IconFixedLinked,
            ),
            (
                "An icon for each choice",
                (
                    "A mapping from each stored value to an icon. The choice's label "
                    "becomes the icon's tooltip and what a screen reader says."
                ),
                IconFromChoices,
            ),
            (
                "Coloured, and for yes or no",
                (
                    "variant colours the icon, as one colour or one per value. A "
                    "boolean maps only True, so a row without the flag stays empty."
                ),
                IconColoured,
            ),
        ],
    ),
    (
        "Choice badge columns",
        [
            (
                "A badge per choice, centred",
                (
                    "The choice's label in a badge, coloured per value. A value with no"
                    " colour given is neutral."
                ),
                ChoiceDefault,
            ),
            (
                "Styles",
                (
                    "soft (default), outline, solid and dash, with an optional icon per"
                    " value inside the badge."
                ),
                ChoiceStyles,
            ),
            (
                "Alignment",
                (
                    'Centred by default. align="start" lines the badges up with '
                    "the text columns instead."
                ),
                ChoiceAligned,
            ),
        ],
    ),
    (
        "Related items as badges",
        [
            (
                "A limit, then +N",
                (
                    "Three badges, then a +N button that opens every item. limit=None "
                    "draws them all on one line. Each badge can link, here to the table"
                    " filtered by that keyword."
                ),
                BadgesLimited,
            ),
            (
                "Colours",
                (
                    "color reads a colour the related model stores, such as a tag's hex"
                    " colour. variant gives every badge one colour. wrap=True lets the "
                    "row grow instead of folding into +N."
                ),
                BadgesColoured,
            ),
            (
                "People",
                (
                    "An icon in every badge, the ghost style for a quieter list, each "
                    "name linked to the samples that person collected."
                ),
                BadgesPeople,
            ),
        ],
    ),
]


#: The declarations the options page shows, held as text so the page never reads
#: source when it is asked for. A test holds each to its class.
DECLARATIONS = {
    "IconFixedLinked": '''class IconFixedLinked(GalleryBase):
    """A fixed icon on every row, linked to the row or to any address."""

    open = IconColumn(icon="view", label="Open sample", linkify=True, verbose_name="")
    same_kind = IconColumn(
        icon="filter",
        label=lambda record: f"Every {record.get_kind_display().lower()} sample",
        linkify=lambda record: f"{reverse('samples')}?kind={record.kind}",
        verbose_name="",
    )
    dataset_url = IconColumn(
        icon="external-link",
        label="Open the dataset",
        linkify=lambda record: record.dataset_url or None,
        empty_values=(None, ""),
        verbose_name="Dataset",
    )

    class Meta(GalleryBase.Meta):
        fields = ("open", "same_kind", "code", "dataset_url")
        sequence = ("code", "dataset_url", "open", "same_kind")''',
    "IconFromChoices": '''class IconFromChoices(GalleryBase):
    """An icon for each stored value, in two sizes."""

    name = tables.Column()
    kind = IconColumn(icons=KIND_ICONS, verbose_name="Type")
    kind_large = IconColumn(
        icons=KIND_ICONS,
        accessor="kind",
        size="lg",
        variant="primary",
        verbose_name="Type, large",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "name", "kind", "kind_large")''',
    "IconColoured": '''class IconColoured(GalleryBase):
    """Icons coloured per value, and for yes or no."""

    access = IconColumn(icons=ACCESS_ICONS, variant=ACCESS_VARIANTS)
    has_image = IconColumn(icons={True: "image"}, label={True: "Has an image"})
    published = IconColumn(
        accessor="status",
        icons={"published": "check"},
        variant="success",
        label={"published": "Published"},
        verbose_name="Published",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "access", "has_image", "published")''',
    "ChoiceDefault": '''class ChoiceDefault(GalleryBase):
    """A badge per choice, coloured per value or neutral."""

    status = ChoiceBadgeColumn(variants=STATUS_VARIANTS)
    kind = ChoiceBadgeColumn(verbose_name="Type, no colours given")

    class Meta(GalleryBase.Meta):
        fields = ("code", "status", "kind")''',
    "ChoiceStyles": '''class ChoiceStyles(GalleryBase):
    """The four badge styles, with an icon per value inside the badge."""

    soft = ChoiceBadgeColumn(
        accessor="status",
        variants=STATUS_VARIANTS,
        icons=STATUS_ICONS,
        verbose_name="Soft, with icons",
    )
    outline = ChoiceBadgeColumn(
        accessor="status",
        variants=STATUS_VARIANTS,
        style="outline",
        verbose_name="Outline",
    )
    solid = ChoiceBadgeColumn(
        accessor="status", variants=STATUS_VARIANTS, style="solid", verbose_name="Solid"
    )
    dash = ChoiceBadgeColumn(
        accessor="status", variants=STATUS_VARIANTS, style="dash", verbose_name="Dash"
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "soft", "outline", "solid", "dash")''',
    "ChoiceAligned": '''class ChoiceAligned(GalleryBase):
    """A badge column centred, and one lined up with the text."""

    name = tables.Column()
    centred = ChoiceBadgeColumn(
        accessor="access", variants=ACCESS_VARIANTS, verbose_name="Centred (default)"
    )
    start = ChoiceBadgeColumn(
        accessor="access", variants=ACCESS_VARIANTS, align="start", verbose_name="Start"
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "name", "centred", "start")''',
    "BadgesLimited": '''class BadgesLimited(GalleryBase):
    """Related items as badges, folded into +N past a limit."""

    keywords = BadgesColumn(
        linkify_item=samples_with_keyword, verbose_name="Keywords, first 3 then +N"
    )
    all_keywords = BadgesColumn(
        accessor="keywords", limit=None, verbose_name="Every keyword, one line"
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "keywords", "all_keywords")''',
    "BadgesColoured": '''class BadgesColoured(GalleryBase):
    """Badges in each item's own colour, or in one colour for all."""

    keywords = BadgesColumn(
        color=lambda keyword: keyword.color or None,
        limit=None,
        wrap=True,
        linkify_item=samples_with_keyword,
        attrs={"td": {"class": "mvp-col-max-md"}},
        verbose_name="The keyword's own colour, wrapped",
    )
    primary = BadgesColumn(
        accessor="keywords",
        variant="primary",
        style="outline",
        limit=2,
        verbose_name="One colour, outline",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "keywords", "primary")''',
    "BadgesPeople": '''class BadgesPeople(GalleryBase):
    """Badges with an icon, in the ghost style, each linking to a filter."""

    contributors = BadgesColumn(
        icon="person",
        variant="neutral",
        style="ghost",
        limit=2,
        linkify_item=samples_by_person,
    )
    contributors_solid = BadgesColumn(
        accessor="contributors",
        variant="secondary",
        limit=1,
        verbose_name="One then +N",
    )

    class Meta(GalleryBase.Meta):
        fields = ("code", "contributors", "contributors_solid")''',
}

#: A project's own rule on a value class, as the options page shows it.
VALUE_CLASS_RULE = """.mvp-status-retracted {
  text-decoration: line-through;
}"""
