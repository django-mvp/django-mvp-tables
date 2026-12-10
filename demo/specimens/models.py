"""PROTOTYPE: samples, their keywords and the people who collected them."""

from django.db import models
from django.urls import reverse


class Keyword(models.Model):
    name = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)
    color = models.CharField(max_length=9, blank=True, help_text="A hex colour, as a tag service stores one.")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Person(models.Model):
    name = models.CharField(max_length=100)
    orcid = models.CharField(max_length=19, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "people"

    def __str__(self):
        return self.name


class Sample(models.Model):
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

    code = models.CharField("code", max_length=20, unique=True)
    name = models.CharField("name", max_length=120)
    kind = models.CharField("type", max_length=20, choices=KIND_CHOICES)
    status = models.CharField("status", max_length=20, choices=STATUS_CHOICES, default="draft")
    access = models.CharField("access", max_length=20, choices=ACCESS_CHOICES, default="open")
    has_image = models.BooleanField("image", default=False)
    dataset_url = models.URLField("dataset", blank=True)
    collected = models.DateField("collected", null=True, blank=True)
    depth = models.DecimalField("depth (m)", max_digits=7, decimal_places=1, null=True, blank=True)
    keywords = models.ManyToManyField(Keyword, blank=True, related_name="samples", verbose_name="keywords")
    contributors = models.ManyToManyField(Person, blank=True, related_name="samples", verbose_name="collected by")

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return self.code

    def get_absolute_url(self):
        return reverse("sample-detail", kwargs={"pk": self.pk})
