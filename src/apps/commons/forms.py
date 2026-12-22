from django import forms
from .models import Country, OperatingSystem, Vendor


def build_model_form(model_class, fields_list, widgets_dict=None):
    """Фабрика ModelForm с автоматическим добавлением Bootstrap-класса form-control."""
    default_widgets = {
        field: forms.TextInput(attrs={'class': 'form-control'})
        for field in fields_list
    }
    if widgets_dict:
        default_widgets.update(widgets_dict)

    meta = type(
        'Meta',
        (),
        {
            'model': model_class,
            'fields': fields_list,
            'widgets': default_widgets,
        },
    )
    return type(f'{model_class.__name__}Form', (forms.ModelForm,), {'Meta': meta})


CountryForm = build_model_form(Country, ['name'])

OperatingSystemForm = build_model_form(OperatingSystem, ['name'])

VendorForm = build_model_form(
    Vendor,
    ['name', 'country'],
    {'country': forms.Select(attrs={'class': 'form-control'})},
)
