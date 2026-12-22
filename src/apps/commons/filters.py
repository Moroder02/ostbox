import django_filters
from django import forms
from django.db.models import Q

from .models import Country, OperatingSystem, Vendor


class BaseNameFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        field_name='name',
        lookup_expr='icontains',
        label='Поиск',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Поиск...',
            }
        ),
    )


class CountryFilter(BaseNameFilter):
    class Meta:
        model = Country
        fields = ('search',)


class OperatingSystemFilter(BaseNameFilter):
    class Meta:
        model = OperatingSystem
        fields = ('search',)


class VendorFilter(BaseNameFilter):
    country = django_filters.ModelMultipleChoiceFilter(
        queryset=Country.objects.all().order_by('name'),
        field_name='country',
        label='Страна',
        widget=forms.CheckboxSelectMultiple(
            attrs={
                'class': 'form-check-input',
            }
        ),
    )

    class Meta:
        model = Vendor
        fields = ('search', 'country')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.filters['search'].method = 'filter_search'
        self.filters['search'].field.widget.attrs['placeholder'] = 'Поиск вендора..'

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset

        return queryset.filter(
            Q(name__icontains=value) | Q(country__name__icontains=value)
        ).distinct()
