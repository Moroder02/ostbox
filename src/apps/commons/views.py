from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect

from .forms import VendorForm, CountryForm, OperatingSystemForm
from .models import Vendor, Country, OperatingSystem
from .filters import VendorFilter, CountryFilter, OperatingSystemFilter


# Vendor
def vendor_list(request):
    
    vendors_filter = VendorFilter(request.GET, queryset=Vendor.objects.all())
    
    form = VendorForm(request.POST or None)
    
    if request.method == 'POST' and form.is_valid():
        vendor = form.save()
        messages.success(request, 'Vendor created successfully.')
        return redirect('commons:vendor-detail', vendor.pk)
    
    context = {
        'filter': vendors_filter,
        'vendors': vendors_filter.qs,
        'form': form,
        'selected_countries': request.GET.getlist('country'),
    }
    if request.htmx:
        return render(request, 'commons/vendors/vendor_list.html#searching', context)
    return render(request, 'commons/vendors/vendor_list.html', context)


def vendor_manage(request, pk=None):
    if pk:
        vendor = get_object_or_404(Vendor, pk=pk)
    else:
        vendor = None
    vendors = Vendor.objects.all()
    if request.method == 'POST':
        form = VendorForm(request.POST, instance=vendor)
        if form.is_valid():
            vendor = form.save()
            action = "updated" if pk else "created"
            messages.success(request, f'Vendor {action} successfully.')
            return redirect('commons:vendor-detail', vendor.pk)
    else:
        form = VendorForm(instance=vendor)

    context = {
        'form': form,
        'vendor': vendor,
        'vendors': vendors
    }

    return render(request, 'commons/vendors/vendor_form.html', context)


def vendor_detail(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    return render(request, 'commons/vendors/vendor_detail.html', {'vendor': vendor})


def vendor_delete(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    if request.method == 'POST':
        vendor.delete()

        if request.headers.get('HX-Request'):
            return HttpResponse("", status=200)  # Возвращаем пустой ответ, htmx удалит строку

        messages.success(request, 'Vendor deleted successfully.')
        return redirect('commons:vendor-list')

    return render(request, 'commons/vendors/vendor_confirm_delete.html', {'vendor': vendor})


# Country
def country_list(request):
    
    countries_filter = CountryFilter(request.GET, queryset=Country.objects.all())
    
    form = CountryForm(request.POST or None)
    
    if request.method == 'POST' and form.is_valid():
        country = form.save()
        messages.success(request, 'Country created successfully.')
        return redirect('commons:country-list', country.pk)
    
    context = {
        'filter': countries_filter,
        'countries': countries_filter.qs,
        'form': form,
    }
    if request.htmx:
        return render(request, 'commons/countries/country_list.html#searching', context)
    return render(request, 'commons/countries/country_list.html', context)


def country_manage(request, pk=None):
    if pk:
        country = get_object_or_404(Country, pk=pk)
    else:
        country = None
    country = Country.objects.all()
    if request.method == 'POST':
        form = VendorForm(request.POST, instance=vendor)
        if form.is_valid():
            vendor = form.save()
            action = "updated" if pk else "created"
            messages.success(request, f'Vendor {action} successfully.')
            return redirect('commons:vendor-detail', vendor.pk)
    else:
        form = VendorForm(instance=vendor)

    context = {
        'form': form,
        'vendor': vendor,
        'vendors': vendors
    }

    return render(request, 'commons/vendors/vendor_form.html', context)


def vendor_detail(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    return render(request, 'commons/vendors/vendor_detail.html', {'vendor': vendor})


def vendor_delete(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    if request.method == 'POST':
        vendor.delete()

        if request.headers.get('HX-Request'):
            return HttpResponse("", status=200)  # Возвращаем пустой ответ, htmx удалит строку

        messages.success(request, 'Vendor deleted successfully.')
        return redirect('commons:vendor-list')

    return render(request, 'commons/vendors/vendor_confirm_delete.html', {'vendor': vendor})


