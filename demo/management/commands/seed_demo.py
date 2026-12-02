"""Management command that creates the demo project's sign-in accounts and catalogue."""

import random
from datetime import date, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from demo.models import Category, Product

PASSWORD = "password"

#: More than two pages at the table page's 25 rows a page.
PRODUCT_COUNT = 60

CATEGORIES = ["Garden", "Kitchen", "Office", "Outdoors", "Workshop"]

NOUNS = ["Lamp", "Kettle", "Chair", "Shelf", "Planter", "Toolbox", "Desk", "Rug"]
ADJECTIVES = ["Oak", "Copper", "Linen", "Stoneware", "Folding", "Compact", "Walnut"]

ACCOUNTS = [
    ("regular.user@example.com", {"is_staff": False, "is_superuser": False}),
    ("staff.user@example.com", {"is_staff": True, "is_superuser": False}),
    ("super.user@example.com", {"is_staff": True, "is_superuser": True}),
]


class Command(BaseCommand):
    """Create one regular, one staff and one superuser account, all idempotently."""

    help = "Create the demo sign-in accounts and a catalogue of products."

    def handle(self, *args, **options):
        """Refuse unless DEBUG is on, then create or reset each account."""
        # Known passwords: refusing to run without DEBUG is what keeps them off a
        # deployed site.
        if not settings.DEBUG:
            raise CommandError(
                "seed_demo creates accounts with a known password and only "
                "runs with DEBUG on."
            )

        user_model = get_user_model()
        # The address is the identifier whichever field the project made its
        # username, so a project that swapped in a custom user model still gets
        # three accounts rather than an integrity error.
        username_field = user_model.USERNAME_FIELD

        for email, flags in ACCOUNTS:
            user, created = user_model.objects.get_or_create(
                **{username_field: email}, defaults={"email": email, **flags}
            )
            for attribute, value in flags.items():
                setattr(user, attribute, value)
            user.set_password(PASSWORD)
            user.save()
            self.stdout.write(f"  {'created' if created else 'updated'}  {email}")

        self.stdout.write(
            self.style.SUCCESS(f"\nAll three sign in with the password {PASSWORD!r}.")
        )
        self.seed_catalogue()

    def seed_catalogue(self):
        """Create the categories and products the table pages show, once.

        Seeded from a fixed number, so every run draws the same catalogue and a
        screen looked at yesterday looks the same today.
        """
        if Product.objects.exists():
            self.stdout.write("  catalogue already seeded")
            return
        rng = random.Random(2026)  # noqa: S311 - demo data, not a secret
        categories = [
            Category.objects.create(name=name, slug=name.lower()) for name in CATEGORIES
        ]
        for n in range(1, PRODUCT_COUNT + 1):
            name = f"{rng.choice(ADJECTIVES)} {rng.choice(NOUNS).lower()} {n}"
            Product.objects.create(
                name=name,
                slug=f"product-{n}",
                sku=f"SKU-{n:05d}",
                category=rng.choice(categories),
                short_description=(
                    f"A {name.lower()} made to last, with a description long "
                    "enough to show how a wrapping column holds it."
                ),
                price=Decimal(rng.randint(500, 50000)) / 100,
                stock=rng.randint(0, 400),
                rating=Decimal(rng.randint(100, 500)) / 100,
                status=rng.choice(Product.STATUS_CHOICES)[0],
                priority=rng.choice(Product.PRIORITY_CHOICES)[0],
                is_featured=rng.random() < 0.2,
                is_available=rng.random() < 0.8,
                release_date=date(2025, 1, 1) + timedelta(days=rng.randint(0, 700)),
                tags=", ".join(rng.sample(["new", "sale", "eco", "gift"], 2)),
                barcode=f"40{rng.randint(10**10, 10**11 - 1)}",
            )
        self.stdout.write(f"  created  {PRODUCT_COUNT} products")
