# Changing the parts

Each part of the page is a block in `table_view.html`. Empty a block to leave its
part out, or fill it to replace the part:

| Block | Holds |
| --- | --- |
| `page.table_container` | The card, round the table. Replace it to put the table somewhere other than a card |
| `page.table` | The table component, with its parts |
| `page.title_bar` | `<c-mvp-tables.table.title-bar />` |
| `page.toolbar` | `<c-mvp-tables.table.toolbar />` |
| `page.pager` | `<c-mvp-tables.table.pager />` |
| `page.content` | The region that is swapped when the table changes, holding all of the above |

```django
{% extends "table_view.html" %}
{% block page.toolbar %}
  <c-mvp-tables.table.toolbar search="false">
    <c-slot name="actions">
      <c-button icon="export" text="Export" href="{% url 'product-export' %}" />
    </c-slot>
  </c-mvp-tables.table.toolbar>
{% endblock page.toolbar %}
```

Each part fills itself from the page, so a part declared bare needs no
attributes. [The parts](../../README.md#the-table-component) take attributes and slots to
customise what they draw.
