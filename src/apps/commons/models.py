from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

CURRENT_YEAR = timezone.now().year
MIN_YEAR = 1900


class DeviceKind(models.TextChoices):
    SERVER = "server", _("Серверы")
    SWITCH = "switch", _("Коммутаторы")
    ROUTER = "router", _("Маршрутизаторы")
    STORAGE_SYSTEM = "storage_system", _("СХД")
    FIREWALL = "firewall", _("МСЭ")
    CRYPTO_GATE = "crypto_gate", _("Крипто-шлюзы")


class PortPhysicalType(models.TextChoices):
    # Медные порты
    RJ45_FE = "rj45_fe", _("RJ-45 (Fast Ethernet 10/100 Mbps)")
    RJ45_GE = "rj45_ge", _("RJ-45 (Gigabit Ethernet 1 Gbps)")
    RJ45_10G = "rj45_10g", _("RJ-45 (10GBASE-T)")
    GG45 = "gg45", _("GG45/ARJ45 (Категория 7/7A)")
    TERA = "tera", _("TERA (Категория 7/7A)")

    # Оптические модули и слоты
    SFP = "sfp", _("SFP (100M/1G)")
    SFP_PLUS = "sfp_plus", _("SFP+ (10G)")
    SFP28 = "sfp28", _("SFP28 (25G)")
    QSFP_PLUS = "qsfp_plus", _("QSFP+ (40G)")
    QSFP28 = "qsfp28", _("QSFP28 (100G)")
    XFP = "xfp", _("XFP (10G)")

    # Консольный порт
    CONSOLE = "console", _("Console (RJ45/USB-B/Mini-USB)")


class PortStatus(models.TextChoices):
    ACTIVE = "active", _("Активен")
    INACTIVE = "inactive", _("Неактивен")
    DISABLED = "disabled", _("Отключен (Admin Down)")
    RESERVED = "reserved", _("Зарезервирован")
    FAULTY = "faulty", _("Неисправен")


class MemoryType(models.TextChoices):
    DDR3 = "DDR3", _("DDR3")
    DDR4 = "DDR4", _("DDR4")
    DDR5 = "DDR5", _("DDR5")
    LPDDR4 = "LPDDR4", _("LPDDR4/4X")
    LPDDR5 = "LPDDR5", _("LPDDR5/5X")
    OTHER = "OTHER", _("Другой")
    
    
class Country(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name=_("Название"),
        unique=True
    )

    class Meta:
        ordering = ["name"]
        verbose_name = _("Страна")
        verbose_name_plural = _("Страны")

    def __str__(self):
        return self.name


class Vendor(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name=_("Название"),
    )
    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="vendors",
        blank=True,
        null=True,
        verbose_name=_("Страна"),
    )

    class Meta:
        ordering = ["name"]
        verbose_name = _("Производитель")
        verbose_name_plural = _("Производители")
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                name="vendor_name_unique",
            ),
        ]

    def __str__(self):
        return self.name


class OperatingSystem(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name=_("Название"),
    )

    class Meta:
        ordering = ["name"]
        verbose_name = _("Операционная система")
        verbose_name_plural = _("Операционные системы")
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                name="operating_system_name_unique",
            ),
        ]

    def __str__(self):
        return self.name


class Protocol(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name=_("Название"),
    )

    class Meta:
        ordering = ["name"]
        verbose_name = _("Протокол")
        verbose_name_plural = _("Протоколы")
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                name="protocol_name_unique",
            ),
        ]

    def __str__(self):
        return self.name


class ComponentStatus(models.TextChoices):
    ACTIVE = "ACTIVE", _("В эксплуатации")
    SPARE = "SPARE", _("В резерве (ЗИП)")
    FAULTY = "FAULTY", _("Неисправен")
    RETIRED = "RETIRED", _("Списан")
    

class AbstractComponent(models.Model):
    """
    Базовая абстрактная модель для физических комплектующих
    (процессоры, модули памяти, диски и т.д.).
    """

    serial_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Серийный номер"),
    )
    inventory_number = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        verbose_name=_("Инвентарный номер"),
        help_text=_("Внутренний номер учета организации"),
    )
    status = models.CharField(
        max_length=16,
        choices=ComponentStatus,
        default=ComponentStatus.SPARE,
        verbose_name=_("Статус"),
    )
    device = models.ForeignKey(
        "devices.Device",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        # %(class)s автоматически создаст related_name: 'processors', 'rams', 'disks'
        related_name="%(class)ss",
        verbose_name=_("Устройство"),
    )

    class Meta:
        abstract = True
        indexes = [
            models.Index(
                fields=["status"],
                name="%(app_label)s_%(class)s_status_idx",
            ),
            models.Index(
                fields=["serial_number"],
                name="%(app_label)s_%(class)s_sn_idx",
            ),
        ]
        constraints = [
            # Серийный номер уникален, если он указан (не пустая строка)
            models.UniqueConstraint(
                fields=["serial_number"],
                condition=~Q(serial_number=""),
                name="%(app_label)s_%(class)s_sn_unique",
            ),
            # Инвентарный номер уникален, если задан (не NULL и не пустая строка)
            models.UniqueConstraint(
                fields=["inventory_number"],
                condition=~Q(inventory_number__isnull=True) & ~Q(inventory_number=""),
                name="%(app_label)s_%(class)s_inv_unique",
            ),
        ]

    def clean(self):
        super().clean()

        # Единая нормализация перед валидацией
        if self.serial_number:
            self.serial_number = self.serial_number.upper().strip()

        if self.inventory_number:
            self.inventory_number = self.inventory_number.upper().strip()
        elif self.inventory_number == "":
            # Превращаем пустую строку в None, чтобы не конфликтовать с unique
            self.inventory_number = None

        # Общее бизнес-правило для всех комплектующих
        if self.status == ComponentStatus.RETIRED and self.device_id is not None:
            raise ValidationError({
                "device": _("Списанное комплектующее не может быть привязано к устройству.")
            })

    def save(self, *args, **kwargs):
        # Гарантируем нормализацию даже при программном сохранении без вызова формы
        if self.serial_number:
            self.serial_number = self.serial_number.upper().strip()
        if self.inventory_number:
            self.inventory_number = self.inventory_number.upper().strip()
        elif self.inventory_number == "":
            self.inventory_number = None

        super().save(*args, **kwargs)