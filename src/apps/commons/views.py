from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect

from .forms import VendorForm
from apps.devices.models.models import Vendor
from .filters import VendorFilter


def vendor_list(request):
    vendors_filter = VendorFilter(
        request.GET,
        queryset=Vendor.objects.all()
    )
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

