# Settings

The package has no Django settings of its own. It reads two keys of django-mvp's `MVP_CONFIG`,
under `"table"`:

| Key | Values | Default | What it does |
| --- | --- | --- | --- |
| `MVP_CONFIG["table"]["layout"]` | `"fill"`, `"card"` | `"fill"` | How a table page is drawn, for every view that does not set `table_layout` itself. See [Choosing the layout](../developer/choosing-the-layout.md). |
| `MVP_CONFIG["table"]["wrap"]` | `True`, `False` | `False` | Whether a cell wraps by default. See [The project-wide wrap default](../developer/the-project-wide-wrap-default.md). |

`mvp_tables.apps.MvpTablesConfig` has the label `mvp_tables`. Its `tailwind_css` attribute names
`tailwind/index.css`, which `python manage.py mvp_tailwind build` imports into the project's
stylesheet.
