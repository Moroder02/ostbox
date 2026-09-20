from django.contrib import admin

from apps.commons.models import OperatingSystem, Protocol, Socket, Vendor


# Register your models here.
@admin.register(OperatingSystem)
class OperatingSystemAdmin(admin.ModelAdmin):
    pass


@admin.register(Protocol)
class ProtocolAdmin(admin.ModelAdmin):
    pass


@admin.register(Socket)
class SocketAdmin(admin.ModelAdmin):
    pass


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    pass