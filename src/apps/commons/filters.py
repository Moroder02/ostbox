import django_filters
from django import forms
from django.db.models import Q

from .models import Vendor, Country


class VendorFilter(django_filters.FilterSet):

    search = django_filters.CharFilter(
        method='filter_search',
        label='Поиск',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Поиск вендора..',
        })
    )

    country = django_filters.ModelMultipleChoiceFilter(
        queryset=Country.objects.all().order_by('name'),
        field_name='country',
        label='Страна',
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input',
        })
    )

    class Meta:
        model = Vendor
        fields = ('search', 'country')

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset

        val_lower = value.lower()

        matched_countries = [
            code for code, label in Country
            if val_lower in str(label).lower()
        ]

        return queryset.filter(
            Q(name__icontains=value) | Q(country__name__icontains=value).distinct()
        )

