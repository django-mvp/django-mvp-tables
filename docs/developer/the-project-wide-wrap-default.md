# The project-wide wrap default

Whether a column wraps when it names neither `mvp-col-wrap` nor
`mvp-col-nowrap` is a project setting, in django-mvp's `MVP_CONFIG`:

```python
MVP_CONFIG = {
    "table": {
        "wrap": True,  # every column wraps unless it says mvp-col-nowrap
    },
}
```

The default is `False`, so a dense table keeps one row per record until you
say otherwise. The column's own class wins, then this setting, then the
default.
