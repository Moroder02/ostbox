from django.contrib import admin

from apps.devices.models.models import DeviceModel, Device, NetworkPortGroup, PhysicalNetworkPort

from apps.devices.models.storages import Disk, DiskModel

from apps.devices.models.cpu import Processor, ProcessorModel

from apps.devices.models.ram import RAM, RAMModel


# Register your models here.
@admin.register(DeviceModel)
class DeviceModelAdmin(admin.ModelAdmin):
    pass


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    pass


@admin.register(Disk)
class DiskAdmin(admin.ModelAdmin):
    pass


@admin.register(DiskModel)
class DiskModelAdmin(admin.ModelAdmin):
    pass


@admin.register(NetworkPortGroup)
class NetworkPortGroupAdmin(admin.ModelAdmin):
    pass


@admin.register(PhysicalNetworkPort)
class PhysicalNetworkPortAdmin(admin.ModelAdmin):
    pass


@admin.register(Processor)
class ProcessorAdmin(admin.ModelAdmin):
    pass


@admin.register(ProcessorModel)
class ProcessorModelAdmin(admin.ModelAdmin):
    pass


@admin.register(RAM)
class RAMAdmin(admin.ModelAdmin):
    pass


@admin.register(RAMModel)
class RAMModelAdmin(admin.ModelAdmin):
    pass
