# Where the table component goes

The component draws no background, border or shadow of its own. Whatever holds
it gives it its surface:

- In a `<c-card>`, it is a card.
- In an empty `<c-modal>`, it is a dialog, and fills it.
- Directly on a page, it sits on the page's own ground.

The cells that stick while the rows scroll need an opaque ground, which is the
one stylesheet variable the component reads. `--mvp-table-surface` is the page's
colour by default, and the card colour inside a card or a dialog. A host that
puts the table on another surface sets the variable on the table inside it:

```css
.my-panel .mvp-table {
  --mvp-table-surface: var(--color-base-300);
}
```
