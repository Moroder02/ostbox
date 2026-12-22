from django.contrib import messages
from django.db.models import ProtectedError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path

from .models import Country, OperatingSystem, Vendor
from .filters import CountryFilter, OperatingSystemFilter, VendorFilter
from .forms import CountryForm, OperatingSystemForm, VendorForm


class DirectoryCRUD:
    def __init__(
        self,
        model,
        form_class,
        filter_class,
        url_prefix,
        list_title,
        list_template='commons/generic/generic_list.html',
        detail_template='commons/generic/generic_detail.html',
        form_template='commons/generic/generic_form.html',
        confirm_delete_template='commons/generic/generic_confirm_delete.html',
        extra_context_fn=None,
    ):
        self.model = model
        self.form_class = form_class
        self.filter_class = filter_class
        self.url_prefix = url_prefix
        self.list_title = list_title
        self.list_template = list_template
        self.detail_template = detail_template
        self.form_template = form_template
        self.confirm_delete_template = confirm_delete_template
        self.extra_context_fn = extra_context_fn
        self.verbose_name = model._meta.verbose_name

    def get_base_context(self):
        """Базовый контекст для универсальных шаблонов."""
        return {
            'verbose_name': self.verbose_name,
            'verbose_name_plural': self.model._meta.verbose_name_plural,
            'list_title': self.list_title,
            'url_list': f'commons:{self.url_prefix}-list',
            'url_create': f'commons:{self.url_prefix}-create',
            'url_detail': f'commons:{self.url_prefix}-detail',
            'url_update': f'commons:{self.url_prefix}-update',
            'url_delete': f'commons:{self.url_prefix}-delete',
        }

    def get_extra_context(self, request):
        return self.extra_context_fn(request) if self.extra_context_fn else {}

    def list_view(self, request):
        qs = self.model.objects.all()
        obj_filter = self.filter_class(request.GET, queryset=qs)
        form = self.form_class(request.POST or None)

        if request.method == 'POST' and form.is_valid():
            obj = form.save()
            messages.success(request, f'{self.verbose_name} успешно создан.')
            return redirect(f'commons:{self.url_prefix}-detail', obj.pk)

        context = {
            'filter': obj_filter,
            'objects': obj_filter.qs,
            'object_list': obj_filter.qs,
            'form': form,
            **self.get_base_context(),
            **self.get_extra_context(request),
        }

        if getattr(request, 'htmx', False):
            return render(request, f'{self.list_template}#searching', context)

        return render(request, self.list_template, context)

    def manage_view(self, request, pk=None):
        obj = get_object_or_404(self.model, pk=pk) if pk else None

        if request.method == 'POST':
            form = self.form_class(request.POST, instance=obj)
            if form.is_valid():
                obj = form.save()
                action = 'обновлен' if pk else 'создан'
                messages.success(request, f'{self.verbose_name} успешно {action}.')
                return redirect(f'commons:{self.url_prefix}-detail', obj.pk)
        else:
            form = self.form_class(instance=obj)

        context = {
            'form': form,
            'object': obj,
            'objects': self.model.objects.all(),
            **self.get_base_context(),
        }
        return render(request, self.form_template, context)

    def detail_view(self, request, pk):
        obj = get_object_or_404(self.model, pk=pk)
        context = {
            'object': obj,
            **self.get_base_context(),
        }
        return render(request, self.detail_template, context)

    def delete_view(self, request, pk):
        obj = get_object_or_404(self.model, pk=pk)

        if request.method == 'POST':
            try:
                obj.delete()
                if request.headers.get('HX-Request'):
                    return HttpResponse('', status=200)
                messages.success(request, f'{self.verbose_name} удален.')
                return redirect(f'commons:{self.url_prefix}-list')
            except ProtectedError:
                messages.error(
                    request,
                    f'Невозможно удалить «{obj}», так как этот объект используется в других записях.',
                )
                return redirect(f'commons:{self.url_prefix}-detail', pk=obj.pk)

        context = {
            'object': obj,
            **self.get_base_context(),
        }
        return render(request, self.confirm_delete_template, context)

    def get_urls(self, plural_path):
        """Генерирует стандартный набор CRUD-маршрутов."""
        return [
            path(f'{plural_path}/', self.list_view, name=f'{self.url_prefix}-list'),
            path(f'{self.url_prefix}/<int:pk>/', self.detail_view, name=f'{self.url_prefix}-detail'),
            path(f'{plural_path}/create/', self.manage_view, name=f'{self.url_prefix}-create'),
            path(f'{plural_path}/<int:pk>/edit/', self.manage_view, name=f'{self.url_prefix}-update'),
            path(f'{plural_path}/<int:pk>/delete/', self.delete_view, name=f'{self.url_prefix}-delete'),
        ]


# --- Инициализация CRUD для справочников ---

vendor_crud = DirectoryCRUD(
    model=Vendor,
    form_class=VendorForm,
    filter_class=VendorFilter,
    url_prefix='vendor',
    list_title='Производители устройств',
    list_template='commons/vendors/vendor_list.html',
    detail_template='commons/vendors/vendor_detail.html',
    extra_context_fn=lambda req: {'selected_countries': req.GET.getlist('country')},
)

country_crud = DirectoryCRUD(
    model=Country,
    form_class=CountryForm,
    filter_class=CountryFilter,
    url_prefix='country',
    list_title='Страны',
)

os_crud = DirectoryCRUD(
    model=OperatingSystem,
    form_class=OperatingSystemForm,
    filter_class=OperatingSystemFilter,
    url_prefix='os',
    list_title='Операционные системы',
)
