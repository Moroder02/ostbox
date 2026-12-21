from django.contrib import admin

from apps.commons.models import OperatingSystem, Protocol, Vendor, Country


# Register your models here.
@admin.register(OperatingSystem)
class OperatingSystemAdmin(admin.ModelAdmin):
    pass


@admin.register(Protocol)
class ProtocolAdmin(admin.ModelAdmin):
    pass


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    pass


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    pass