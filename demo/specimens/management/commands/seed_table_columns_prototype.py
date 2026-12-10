"""PROTOTYPE: fill the samples table with enough variety to reach every state of the new columns."""

import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from demo.specimens.models import Keyword, Person, Sample

KEYWORDS = [
    ("Geothermal", "#d9480f"), ("Heat flow", "#e8590c"), ("Granite", "#5f3dc4"),
    ("Basalt", "#343a40"), ("Sandstone", "#e67700"), ("Groundwater", "#1971c2"),
    ("Hydrothermal", "#0c8599"), ("Isotopes", "#2f9e44"), ("Porosity", "#862e9c"),
    ("Permeability", "#a61e4d"), ("Thermal conductivity", "#c92a2a"), ("Borehole", "#495057"),
    ("Upper Rhine Graben", "#087f5b"), ("Black Forest", "#2b8a3e"), ("Quaternary", "#5c940d"),
    ("Mineralogy", "#364fc7"), ("Geochemistry", "#0b7285"), ("Radiogenic heat", "#c2255c"),
]
PEOPLE = [
    "Anna Köhler", "Ben Okafor", "Chen Wei", "Dana Petrova", "Elif Yılmaz",
    "Felix Braun", "Grace Mensah", "Hannah Schulz", "Iván Ortega", "Julia Novak",
]
NAMES = {
    "rock": ["Granite outcrop", "Basalt flow", "Sandstone block", "Gneiss sample", "Limestone face"],
    "water": ["Spring water", "Borehole water", "River inflow", "Thermal spring", "Lake profile"],
    "soil": ["Topsoil profile", "Loess layer", "Floodplain soil", "Forest soil"],
    "core": ["Core section", "Drill core", "Cuttings composite"],
    "gas": ["Soil gas", "Well-head gas", "Spring gas"],
    "thin_section": ["Thin section", "Polished section"],
}
PREFIX = {"rock": "RK", "water": "WT", "soil": "SL", "core": "CR", "gas": "GS", "thin_section": "TS"}


class Command(BaseCommand):
    help = "Create the samples the icon and badge columns prototype shows (replaces any already there)."

    def handle(self, *args, **options):
        rng = random.Random(42)
        Sample.objects.all().delete()
        Keyword.objects.all().delete()
        Person.objects.all().delete()
        keywords = [
            Keyword.objects.create(name=n, slug=n.lower().replace(" ", "-"), color=c) for n, c in KEYWORDS
        ]
        # Two without a colour of their own, so the neutral fallback shows.
        Keyword.objects.filter(name__in=["Borehole", "Quaternary"]).update(color="")
        people = [Person.objects.create(name=n) for n in PEOPLE]
        counts = {k: 0 for k in PREFIX}
        start = date(2023, 3, 1)
        for i in range(84):
            kind = rng.choices(list(PREFIX), weights=[30, 18, 10, 12, 6, 8])[0]
            counts[kind] += 1
            status = rng.choices(["draft", "in_review", "published", "retracted"], weights=[25, 15, 55, 5])[0]
            access = rng.choices(["open", "embargoed", "restricted"], weights=[65, 20, 15])[0]
            sample = Sample.objects.create(
                code=f"{PREFIX[kind]}-{counts[kind]:03d}",
                name=f"{rng.choice(NAMES[kind])} {rng.choice('ABCDEFGH')}{rng.randint(1, 40)}",
                kind=kind,
                status=status,
                access=access,
                has_image=rng.random() < 0.45,
                dataset_url=(
                    f"https://doi.org/10.5880/example.{2023 + i % 3}.{i:03d}" if status == "published" else ""
                ),
                collected=start + timedelta(days=rng.randint(0, 900)) if rng.random() < 0.9 else None,
            )
            # Every count from none to eight, so the +N fold and the empty cell both show.
            n_kw = rng.choices(range(9), weights=[6, 10, 16, 18, 14, 10, 8, 6, 4])[0]
            sample.keywords.set(rng.sample(keywords, n_kw))
            n_people = rng.choices(range(5), weights=[5, 40, 30, 15, 10])[0]
            sample.contributors.set(rng.sample(people, n_people))
        self.stdout.write(f"{Sample.objects.count()} samples, {len(keywords)} keywords, {len(people)} people")
