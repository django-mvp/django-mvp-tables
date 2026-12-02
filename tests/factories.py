"""One factory per model the suite builds rows of."""

import factory
from factory.django import DjangoModelFactory

from demo.models import Category, Product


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
