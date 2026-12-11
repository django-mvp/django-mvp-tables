"""The factories the suite builds demo rows with, and the demo models they build."""

import pytest
from django.apps import apps
from django.core.management import call_command

from tests.factories import KeywordFactory, PersonFactory, SampleFactory


@pytest.mark.django_db
class TestSampleFactories:
    def test_a_sample_is_built_with_a_unique_code(self):
        first, second = SampleFactory(), SampleFactory()

        assert first.code != second.code

    def test_keywords_and_contributors_are_attached_when_given(self):
        keyword, person = KeywordFactory(), PersonFactory()

        sample = SampleFactory(keywords=[keyword], contributors=[person])

        assert list(sample.keywords.all()) == [keyword]
        assert list(sample.contributors.all()) == [person]

    def test_a_sample_has_no_keywords_or_contributors_unless_asked(self):
        sample = SampleFactory()

        assert not sample.keywords.exists()
        assert not sample.contributors.exists()


class TestSampleModels:
    def test_every_field_has_a_verbose_name_and_help_text(self):
        lacking = []
        for model in apps.get_app_config("samples").get_models():
            for field in model._meta.get_fields():
                if field.auto_created or not hasattr(field, "help_text"):
                    continue
                declared = field.deconstruct()[3]
                if not field.help_text or "verbose_name" not in declared:
                    lacking.append(f"{model.__name__}.{field.name}")

        assert lacking == []

    @pytest.mark.django_db
    def test_the_migrations_are_complete(self):
        call_command("makemigrations", "--check", "--dry-run", verbosity=0)
