import django_filters
from django_filters.widgets import RangeWidget
from django import forms
from django.db.models import Q

from .models import Device, DiskModel, Disk
from apps.commons.models import DeviceKind, Protocol, OperatingSystem, Vendor, Socket, MemoryType
from .models import ProcessorModel


class DeviceFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        label='Поиск',
        method='search_devices',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'ip, модель, сер. или инв.номер',
        }),
    )
    kind = django_filters.MultipleChoiceFilter(
        choices=DeviceKind,
        field_name='device_model__kind',
        label='Тип устройства',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    protocol = django_filters.ModelMultipleChoiceFilter(
        queryset=Protocol.objects.all(),
        field_name='management_protocols',
        label='Протоколы подключения',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    operating_system = django_filters.ModelMultipleChoiceFilter(
        queryset=OperatingSystem.objects.all(),
        field_name='operating_system',
        label='Операционные системы',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    status = django_filters.MultipleChoiceFilter(
        choices=Device.Status.choices,
        field_name='status',
        label='Статус',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )

    def __init__(self, *args, kind=None, **kwargs):
        super().__init__(*args, **kwargs)
        if kind:
            self.filters.pop('kind', None)
            self.form.fields.pop('kind', None)

    def search_devices(self, queryset, name, value):
        value = (value or '').strip()
        if not value:
            return queryset
        return queryset.filter(
            Q(serial_number__icontains=value) |
            Q(inventory_number__icontains=value) |
            Q(management_ip__icontains=value) |
            Q(device_model__part_number__icontains=value) |
            Q(device_model__vendor__name__icontains=value)
        ).distinct()

    class Meta:
        model = Device
        fields = []   # все фильтры объявлены вручную — автогенерацию отключаем


class DiskModelFilter(django_filters.FilterSet):
    vendor = django_filters.ModelMultipleChoiceFilter(
        queryset=Vendor.objects.filter(
            pk__in=DiskModel.objects.values_list('vendor_id', flat=True)
        ).order_by('name'),
        field_name='vendor',
        label='Вендор',
        widget=forms.SelectMultiple(attrs={
            'class': 'js-select2 form-select',
        })
    )

    class Meta:
        model = DiskModel
        fields = ('vendor',)


class DiskFilter(django_filters.FilterSet):
    vendor = django_filters.ModelMultipleChoiceFilter(
        queryset=Vendor.objects.filter(
            pk__in=DiskModel.objects.values_list('vendor_id', flat=True)
        ).order_by('name'),
        field_name='disk_model__vendor',
        label='Вендор',
        widget=forms.SelectMultiple(attrs={
            'class': 'js-select2 form-select',
        })
    )
    status = django_filters.MultipleChoiceFilter(
        choices=Disk.DiskStatus.choices,
        field_name='status',
        label='Статус',
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input',
        })
    )

    class Meta:
        model = Disk
        fields = ('vendor', 'status')




NUMBER_RANGE_ATTRS = {
    'type': 'number',
    'class': 'form-control',
    'min': '0',
}


class ProcessorModelFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        label='Поиск',
        method='search_processors',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Модель, part number, производитель',
        }),
    )
    vendor = django_filters.ModelMultipleChoiceFilter(
        queryset=Vendor.objects.all(),
        label='Производитель',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    socket = django_filters.ModelMultipleChoiceFilter(
        queryset=Socket.objects.all(),
        label='Сокет',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    memory_type = django_filters.MultipleChoiceFilter(
        choices=MemoryType.choices,
        label='Тип памяти',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    segment = django_filters.MultipleChoiceFilter(
        choices=ProcessorModel.Segments.choices,
        label='Сегмент',
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )

    # Числовые диапазоны: два обычных number-инпута (от / до)
    cores = django_filters.RangeFilter(
        label='Ядра (от / до)',
        widget=RangeWidget(attrs=NUMBER_RANGE_ATTRS),
    )
    threads = django_filters.RangeFilter(
        label='Потоки (от / до)',
        widget=RangeWidget(attrs=NUMBER_RANGE_ATTRS),
    )
    base_frequency_mhz = django_filters.RangeFilter(
        label='Базовая частота, МГц (от / до)',
        widget=RangeWidget(attrs=NUMBER_RANGE_ATTRS | {'step': '100'}),
    )
    max_frequency_mhz = django_filters.RangeFilter(
        label='Макс. частота, МГц (от / до)',
        widget=RangeWidget(attrs=NUMBER_RANGE_ATTRS | {'step': '100'}),
    )
    l3_cache_mb = django_filters.RangeFilter(
        label='Кэш L3, МБ (от / до)',
        widget=RangeWidget(attrs=NUMBER_RANGE_ATTRS),
    )
    memory_speed_mts = django_filters.RangeFilter(
        label='Скорость памяти, MT/s (от / до)',
        widget=RangeWidget(attrs=NUMBER_RANGE_ATTRS | {'step': '100'}),
    )

    def search_processors(self, queryset, name, value):
        value = (value or '').strip()
        if not value:
            return queryset
        return queryset.filter(
            Q(model_name__icontains=value) |
            Q(part_number__icontains=value) |
            Q(vendor__name__icontains=value) |
            Q(socket__name__icontains=value)
        ).distinct()

    class Meta:
        model = ProcessorModel
        fields = []