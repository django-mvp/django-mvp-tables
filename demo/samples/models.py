"""Samples, their keywords and the people who collected them."""

from django.db import models
from django.urls import reverse

from mvp_tables.badges import Badge


class Keyword(models.Model):
    """A subject a sample is tagged with."""

    name = models.CharField("name", max_length=60, help_text="The keyword as shown.")
    slug = models.SlugField("slug", unique=True, help_text="Unique, for the filter.")
    color = models.CharField(
        "colour",
        max_length=9,
        blank=True,
        help_text="A hex colour, as a tag service stores one.",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        """Return the name."""
        return self.name

    @property
    def badge(self):
        """Return the keyword as a badge that filters the samples to it.

        Returns:
            The badge's markup, coloured by ``color`` when that is a hex colour.
        """
        href = f"{reverse('samples')}?keywords={self.pk}"
        return Badge(text=self.name, color=self.color, href=href).render()


class Person(models.Model):
    """A person who collected samples."""

    name = models.CharField("name", max_length=100, help_text="The person's name.")
    orcid = models.CharField(
        "ORCID",
        max_length=19,
        blank=True,
        help_text="The person's ORCID iD, when they have one.",
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "people"

    def __str__(self):
        """Return the name."""
        return self.name


class Sample(models.Model):
    """A research sample: a code, a type, a state and the items tied to it."""

    KIND_CHOICES = [
        ("rock", "Rock"),
        ("water", "Water"),
        ("soil", "Soil"),
        ("core", "Drill core"),
        ("gas", "Gas"),
        ("thin_section", "Thin section"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("in_review", "In review"),
        ("published", "Published"),
        ("retracted", "Retracted"),
    ]
    ACCESS_CHOICES = [
        ("open", "Open access"),
        ("embargoed", "Embargoed"),
        ("restricted", "Restricted"),
    ]

    code = models.CharField(
        "code", max_length=20, unique=True, help_text="The sample's unique code."
    )
    name = models.CharField("name", max_length=120, help_text="What the sample is.")
    kind = models.CharField(
        "type",
        max_length=20,
        choices=KIND_CHOICES,
        help_text="The kind of material.",
    )
    status = models.CharField(
        "status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
        help_text="Where the sample is in review.",
    )
    access = models.CharField(
        "access",
        max_length=20,
        choices=ACCESS_CHOICES,
        default="open",
        help_text="Who may read the sample's data.",
    )
    has_image = models.BooleanField(
        "image", default=False, help_text="Whether the sample has a photograph."
    )
    dataset_url = models.URLField(
        "dataset", blank=True, help_text="Where the sample's dataset is published."
    )
    collected = models.DateField(
        "collected", null=True, blank=True, help_text="The day it was collected."
    )
    depth = models.DecimalField(
        "depth (m)",
        max_digits=7,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="The depth it was taken from, in metres.",
    )
    keywords = models.ManyToManyField(
        Keyword,
        blank=True,
        related_name="samples",
        verbose_name="keywords",
        help_text="The subjects the sample is tagged with.",
    )
    contributors = models.ManyToManyField(
        Person,
        blank=True,
        related_name="samples",
        verbose_name="collected by",
        help_text="The people who collected the sample.",
    )

    class Meta:
        ordering = ["code"]

    def __str__(self):
        """Return the code."""
        return self.code

    def get_absolute_url(self):
        """Return the address of the sample's page."""
        return reverse("sample-detail", kwargs={"pk": self.pk})
