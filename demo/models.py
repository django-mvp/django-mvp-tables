"""The demo project's models: a user, and a catalogue of products to put in a table."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from mvp.models import PreferencesMixin


class User(PreferencesMixin, AbstractUser):
    """The demo's user. django-mvp stores each person's display preferences on it."""


class Category(models.Model):
    """A group of products, offered as a filter on the table page."""

    name = models.CharField("name", max_length=100, help_text="Shown in the filter.")
    slug = models.SlugField("slug", unique=True, help_text="Unique, for the address.")

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        """Show the category name."""
        return self.name


class Product(models.Model):
    """A product: text, numbers, choices, flags and dates, one column of each kind."""

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    name = models.CharField("name", max_length=200, help_text="The product's name.")
    slug = models.SlugField(
        "slug", unique=True, null=True, blank=True, help_text="Unique, for the address."
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name="products",
        null=True,
        blank=True,
        verbose_name="category",
        help_text="The group the product is filed under.",
    )
    description = models.TextField(
        "description", null=True, blank=True, help_text="The full description."
    )
    short_description = models.CharField(
        "short description",
        max_length=300,
        null=True,
        blank=True,
        help_text="One or two sentences for a list.",
    )
    price = models.DecimalField(
        "price",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="In euros.",
    )
    stock = models.IntegerField(
        "stock", default=0, null=True, blank=True, help_text="Units in the warehouse."
    )
    rating = models.DecimalField(
        "rating",
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Out of five.",
    )
    status = models.CharField(
        "status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
        null=True,
        blank=True,
        help_text="Customers see a published product only.",
    )
    priority = models.CharField(
        "priority",
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="medium",
        null=True,
        blank=True,
        help_text="How soon it is restocked.",
    )
    is_featured = models.BooleanField(
        "featured", default=False, null=True, blank=True, help_text="Shown first."
    )
    is_available = models.BooleanField(
        "available", default=True, null=True, blank=True, help_text="Can be ordered."
    )
    release_date = models.DateField(
        "release date", null=True, blank=True, help_text="The day it went on sale."
    )
    created_at = models.DateTimeField(
        "created", auto_now_add=True, help_text="Set once."
    )
    updated_at = models.DateTimeField(
        "updated", auto_now=True, help_text="Set on save."
    )
    tags = models.CharField(
        "tags", max_length=200, null=True, blank=True, help_text="Comma-separated tags."
    )
    sku = models.CharField(
        "SKU",
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        help_text="Stock code.",
    )
    barcode = models.CharField(
        "barcode", max_length=100, null=True, blank=True, help_text="EAN-13."
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        """Show the product name."""
        return self.name

    def get_absolute_url(self):
        """Link to the product's edit page."""
        return reverse("product-update", kwargs={"pk": self.pk})
