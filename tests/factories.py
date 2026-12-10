"""One factory per model the suite builds rows of."""

import factory
from factory.django import DjangoModelFactory

from demo.models import Category, Product
from demo.samples.models import Keyword, Person, Sample


class CategoryFactory(DjangoModelFactory):
    class Meta:
        model = Category

    name = factory.Sequence(lambda n: f"Category {n}")
    slug = factory.Sequence(lambda n: f"category-{n}")


class ProductFactory(DjangoModelFactory):
    class Meta:
        model = Product

    name = factory.Sequence(lambda n: f"Product {n}")
    slug = factory.Sequence(lambda n: f"product-{n}")
    category = factory.SubFactory(CategoryFactory)
    description = "A product for tests"
    price = "9.99"
    sku = factory.Sequence(lambda n: f"SKU-{n:05d}")


class KeywordFactory(DjangoModelFactory):
    class Meta:
        model = Keyword

    name = factory.Sequence(lambda n: f"Keyword {n}")
    slug = factory.Sequence(lambda n: f"keyword-{n}")


class PersonFactory(DjangoModelFactory):
    class Meta:
        model = Person

    name = factory.Sequence(lambda n: f"Person {n}")


class SampleFactory(DjangoModelFactory):
    class Meta:
        model = Sample

    code = factory.Sequence(lambda n: f"SM-{n:05d}")
    name = factory.Sequence(lambda n: f"Sample {n}")
    kind = "rock"

    @factory.post_generation
    def keywords(self, create, extracted, **kwargs):
        if create and extracted:
            self.keywords.set(extracted)

    @factory.post_generation
    def contributors(self, create, extracted, **kwargs):
        if create and extracted:
            self.contributors.set(extracted)
