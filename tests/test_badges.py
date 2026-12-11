"""The badge both badge columns draw with."""

import re

import pytest

from mvp_tables.badges import Badge


def classes_of(markup):
    return re.search(r'class="([^"]*)"', markup).group(1).split()


class TestBadge:
    def test_a_badge_without_an_address_is_a_span(self):
        markup = Badge(text="Open").render()

        assert markup.startswith("<span")
        assert "<a " not in markup

    def test_a_badge_with_an_address_is_a_link_to_it(self):
        markup = Badge(text="Open", href="/samples/?keyword=3").render()

        assert markup.startswith("<a ")
        assert 'href="/samples/?keyword=3"' in markup

    def test_a_link_badge_carries_the_link_class_and_a_span_does_not(self):
        link = Badge(text="Open", href="/x/").render()
        span = Badge(text="Open").render()

        assert "mvp-badge-link" in classes_of(link)
        assert "mvp-badge-link" not in classes_of(span)

    def test_the_text_is_escaped(self):
        markup = Badge(text="<b>x</b>").render()

        assert "<b>" not in markup
        assert "&lt;b&gt;x&lt;/b&gt;" in markup

    def test_the_link_address_is_escaped(self):
        markup = Badge(text="Open", href='/a"><script>').render()

        assert "<script>" not in markup

    def test_the_extra_class_is_escaped_and_kept(self):
        markup = Badge(text="Open", css_class='mvp-a" onclick="x').render()

        assert 'onclick="x' not in markup
        assert "mvp-a" in markup

    def test_an_icon_is_drawn_before_the_text_and_hidden_from_assistive_technology(
        self,
    ):
        markup = Badge(text="Open", icon="export").render()

        assert markup.index("<i ") < markup.index("Open")
        assert 'aria-hidden="true"' in markup

    def test_a_hex_color_replaces_the_variant_class_and_sets_the_colour(self):
        markup = Badge(text="Open", variant="success", color="#1a2b3c").render()

        assert "--badge-color: #1a2b3c" in markup
        assert "badge-success" not in classes_of(markup)

    @pytest.mark.parametrize("color", ["#abc", "#abcd", "#aabbcc", "#aabbccdd"])
    def test_every_hex_length_is_a_colour(self, color):
        markup = Badge(text="Open", color=color).render()

        assert f"--badge-color: {color}" in markup

    @pytest.mark.parametrize(
        "color",
        [
            "red; background: url(//evil)",
            "#abc; color: red",
            "red",
            "#abcde",
            "#ggg",
            "",
        ],
    )
    def test_a_color_that_is_not_hex_is_dropped_and_the_variant_applies(self, color):
        markup = Badge(text="Open", variant="success", color=color).render()

        assert "style=" not in markup
        assert "badge-success" in classes_of(markup)

    def test_class_list_gives_size_style_and_variant(self):
        assert Badge.class_list("success", "outline", "md") == (
            "badge badge-md badge-outline badge-success"
        )

    def test_class_list_has_no_style_class_for_solid(self):
        assert Badge.class_list("success", "solid", "sm") == (
            "badge badge-sm badge-success"
        )

    def test_class_list_without_a_variant_has_none(self):
        assert Badge.class_list(None, "ghost", "xs") == "badge badge-xs badge-ghost"
