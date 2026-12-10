"""PROTOTYPE: the samples pages in the demo's sidebar."""

from flex_menu import MenuItem

from demo.mounted import docs

docs.menu.append(
    MenuItem(
        name="columns-prototype",
        extra_context={"label": "Icon and badge columns", "icon": "grid"},
        children=[
            MenuItem(
                name="samples",
                view_name="samples",
                extra_context={"label": "Samples table", "icon": "table"},
            ),
            MenuItem(
                name="columns-gallery",
                view_name="columns-gallery",
                extra_context={"label": "Every column option", "icon": "list-view"},
            ),
        ],
    )
)
