"""Sphinx settings for the demo's documentation."""

project = "django-mvp-tables"
html_theme = "daisyui"
extensions = ["mvp_sphinx.navigation", "myst_parser"]
myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3
exclude_patterns = ["_build"]
