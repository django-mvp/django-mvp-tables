"""Sidebar navigation for the demo project, registered by ``DemoConfig.ready``."""

# A menu entry whose view_name will not resolve is dropped without an error, so a
# page missing from the sidebar is usually a name that does not match the route.
from flex_menu import MenuItem
from mvp.menus import AppMenu

AppMenu.extend(
    [
        MenuItem(
            name="overview",
            view_name="overview",
            extra_context={"label": "Overview", "icon": "overview"},
        ),
        MenuItem(
            name="documentation",
            extra_context={"label": "Documentation", "icon": "overview"},
            children=[
                MenuItem(
                    name="docs",
                    view_name="docs",
                    extra_context={"label": "The table components", "icon": "table"},
                ),
                MenuItem(
                    name="docs-view",
                    view_name="docs-view",
                    extra_context={"label": "The table view", "icon": "table"},
                ),
            ],
        ),
        MenuItem(
            name="table-pages",
            extra_context={"label": "Table pages", "icon": "table"},
            children=[
                MenuItem(
                    name="table-full",
                    view_name="djangotables2",
                    extra_context={"label": "Full-page table", "icon": "table"},
                ),
                MenuItem(
                    name="table-fill",
                    view_name="table-fill",
                    extra_context={"label": "Filling the page", "icon": "table"},
                ),
                MenuItem(
                    name="table-custom-toolbar",
                    view_name="table-custom-toolbar",
                    extra_context={"label": "Custom toolbar", "icon": "table"},
                ),
                MenuItem(
                    name="table-column-behaviour",
                    view_name="table-column-behaviour",
                    extra_context={"label": "Column behaviour", "icon": "table"},
                ),
                MenuItem(
                    name="table-none",
                    view_name="table-none",
                    extra_context={"label": "No rows", "icon": "table"},
                ),
                MenuItem(
                    name="table-bare",
                    view_name="table-bare",
                    extra_context={"label": "Bare table", "icon": "table"},
                ),
                MenuItem(
                    name="table-anywhere",
                    view_name="table-anywhere",
                    extra_context={"label": "Tables anywhere", "icon": "table"},
                ),
            ],
        ),
    ]
)
