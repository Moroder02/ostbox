from django.db import models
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
    """Справочник стран производства/регистрации."""
    name = models.CharField(
        max_length=100,
        verbose_name=_("Название"),
    )
    code = models.CharField(
        max_length=2,
        verbose_name=_("Код ISO (2 символа)"),
        help_text=_("Например: RU, US, CN"),
    )

    class Meta:
        ordering = ["name"]
        verbose_name = _("Страна")
        verbose_name_plural = _("Страны")
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                name="country_name_unique",
            ),
            models.UniqueConstraint(
                fields=["code"],
                name="country_code_unique",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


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


class Socket(models.Model):
    """Справочник сокетов процессоров"""

    class SocketType(models.TextChoices):
        PGA = "PGA", _("PGA (Pin Grid Array)")
        LGA = "LGA", _("LGA (Land Grid Array)")
        BGA = "BGA", _("BGA (Ball Grid Array)")
        OTHER = "OTHER", _("Другой")

    name = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="Название сокета",
        help_text="Например: LGA1700, AM5, SP5",
    )
    full_name = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Полное название",
        help_text="Например: Intel LGA 1700, AMD Socket AM5",
    )
    socket_type = models.CharField(
        max_length=10,
        choices=SocketType,
        blank=True,
        verbose_name="Тип сокета",
    )
    vendor = models.CharField(
        max_length=20,
        choices=[
            ('INTEL', 'Intel'),
            ('AMD', 'AMD'),
            ('ARM', 'ARM'),
            ('OTHER', 'Другой'),
        ],
        blank=True,
        verbose_name="Производитель",
    )
    release_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Год выпуска",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )

    class Meta:
        verbose_name = "Сокет"
        verbose_name_plural = "Сокеты"
        ordering = ['vendor', 'name']

    def __str__(self):
        return self.name
