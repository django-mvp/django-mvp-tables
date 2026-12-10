"""Management command that fills the samples table with a varied catalogue."""

import random
from datetime import date, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from demo.samples.models import Keyword, Person, Sample

KEYWORDS = [
    ("Geothermal", "#d9480f"),
    ("Heat flow", "#e8590c"),
    ("Granite", "#5f3dc4"),
    ("Basalt", "#343a40"),
    ("Sandstone", "#e67700"),
    ("Groundwater", "#1971c2"),
    ("Hydrothermal", "#0c8599"),
    ("Isotopes", "#2f9e44"),
    ("Porosity", "#862e9c"),
    ("Permeability", "#a61e4d"),
    ("Thermal conductivity", "#c92a2a"),
    ("Borehole", "#495057"),
    ("Upper Rhine Graben", "#087f5b"),
    ("Black Forest", "#2b8a3e"),
    ("Quaternary", "#5c940d"),
    ("Mineralogy", "#364fc7"),
    ("Geochemistry", "#0b7285"),
    ("Radiogenic heat", "#c2255c"),
]
PEOPLE = [
    "Anna Köhler",
    "Ben Okafor",
    "Chen Wei",
    "Dana Petrova",
    "Elif Yilmaz",
    "Felix Braun",
    "Grace Mensah",
    "Hannah Schulz",
    "Iván Ortega",
    "Julia Novak",
]
NAMES = {
    "rock": [
        "Granite outcrop",
        "Basalt flow",
        "Sandstone block",
        "Gneiss sample",
        "Limestone face",
    ],
    "water": [
        "Spring water",
        "Borehole water",
        "River inflow",
        "Thermal spring",
        "Lake profile",
    ],
    "soil": ["Topsoil profile", "Loess layer", "Floodplain soil", "Forest soil"],
    "core": ["Core section", "Drill core", "Cuttings composite"],
    "gas": ["Soil gas", "Well-head gas", "Spring gas"],
    "thin_section": ["Thin section", "Polished section"],
}
PREFIX = {
    "rock": "RK",
    "water": "WT",
    "soil": "SL",
    "core": "CR",
    "gas": "GS",
    "thin_section": "TS",
}

#: More than three pages at the table's 25 rows a page.
SAMPLE_COUNT = 84

#: Keywords given no colour of their own, so the neutral fallback shows.
UNCOLOURED = ["Borehole", "Quaternary"]


def sample_name(rng, kind):
    """Return a name for a sample of this type, such as ``Granite outcrop C12``."""
    return f"{rng.choice(NAMES[kind])} {rng.choice('ABCDEFGH')}{rng.randint(1, 40)}"


class Command(BaseCommand):
    """Replace the samples with a fixed set that reaches every state of the columns."""

    help = "Create the samples the icon and badge columns show, replacing any there."

    def handle(self, *args, **options):
        """Refuse unless DEBUG is on, then recreate the samples."""
        if not settings.DEBUG:
            raise CommandError(
                "seed_samples deletes samples and only runs with DEBUG on."
            )
        rng = random.Random(42)  # noqa: S311 - demo data, not a secret
        Sample.objects.all().delete()
        Keyword.objects.all().delete()
        Person.objects.all().delete()
        keywords = [
            Keyword.objects.create(
                name=name,
                slug=name.lower().replace(" ", "-"),
                color="" if name in UNCOLOURED else color,
            )
            for name, color in KEYWORDS
        ]
        people = [Person.objects.create(name=name) for name in PEOPLE]
        counts = dict.fromkeys(PREFIX, 0)
        start = date(2023, 3, 1)
        for i in range(SAMPLE_COUNT):
            kind = rng.choices(list(PREFIX), weights=[30, 18, 10, 12, 6, 8])[0]
            counts[kind] += 1
            status = rng.choices(
                ["draft", "in_review", "published", "retracted"],
                weights=[25, 15, 55, 5],
            )[0]
            access = rng.choices(
                ["open", "embargoed", "restricted"], weights=[65, 20, 15]
            )[0]
            collected = (
                start + timedelta(days=rng.randint(0, 900))
                if rng.random() < 0.9
                else None
            )
            sample = Sample.objects.create(
                code=f"{PREFIX[kind]}-{counts[kind]:03d}",
                name=sample_name(rng, kind),
                kind=kind,
                status=status,
                access=access,
                has_image=rng.random() < 0.45,
                dataset_url=(
                    f"https://doi.org/10.5880/example.{2023 + i % 3}.{i:03d}"
                    if status == "published"
                    else ""
                ),
                collected=collected,
            )
            # Every count from none to eight, so the +N fold and the empty cell show.
            keyword_count = rng.choices(
                range(9), weights=[6, 10, 16, 18, 14, 10, 8, 6, 4]
            )[0]
            sample.keywords.set(rng.sample(keywords, keyword_count))
            contributor_count = rng.choices(range(5), weights=[5, 40, 30, 15, 10])[0]
            sample.contributors.set(rng.sample(people, contributor_count))
        self.stdout.write(
            f"{Sample.objects.count()} samples, {len(keywords)} keywords, "
            f"{len(people)} people"
        )
