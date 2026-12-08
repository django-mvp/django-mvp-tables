"""The demo's navigation.

The documentation is the demo's main app, so its contents are the sidebar on
every page. The demo pages go on the documentation's menu, under its contents.
"""

# A menu entry whose view_name will not resolve is dropped without an error, so a
# page missing from the sidebar is usually a name that does not match the route.
from flex_menu import MenuItem

from demo.mounted import docs

docs.menu.append(
    MenuItem(
        name="table-pages",
        extra_context={"label": "Demos", "icon": "table"},
        children=[
            MenuItem(
                name="table-full",
                view_name="djangotables2",
                extra_context={"label": "Single table view", "icon": "table"},
            ),
            MenuItem(
                name="table-multiple",
                view_name="table-multiple",
                extra_context={"label": "Multiple tables", "icon": "table"},
            ),
        ],
    )
)
