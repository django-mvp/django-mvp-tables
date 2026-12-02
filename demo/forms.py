"""The form the demo's Add button opens."""

from django import forms

from demo.models import Product


class ProductForm(forms.ModelForm):
    """A product's name, description and price."""

    class Meta:
        model = Product
        fields = ["name", "description", "price"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }
