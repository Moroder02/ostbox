from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


def get_current_year() -> int:
    """Ленивое вычисление текущего года.

    Возвращает актуальное значение при каждом обращении, поэтому валидаторы
    не «устаревают» в долгих процессах (dev-сервер с autoreload, Celery-воркеры,
    shell-сессии), где модульная константа froze'лась бы на моменте импорта.
    """
    return timezone.now().year


# Обратная совместимость: CURRENT_YEAR остаётся импортируемым, но теперь это
# функция. Использование: MaxValueValidator(CURRENT_YEAR()).
CURRENT_YEAR = get_current_year

MIN_YEAR = 1900


class DeviceKind(models.TextChoices):
    # Единый стиль: имя и значение в верхнем регистре
    SERVER = "SERVER", _("Серверы")
    SWITCH = "SWITCH", _("Коммутаторы")
    ROUTER = "ROUTER", _("Маршрутизаторы")
    STORAGE_SYSTEM = "STORAGE_SYSTEM", _("СХД")
    FIREWALL = "FIREWALL", _("МСЭ")
    CRYPTO_GATE = "CRYPTO_GATE", _("Крипто-шлюзы")


class PortPhysicalType(models.TextChoices):
    # Единый стиль: имя и значение в верхнем регистре
    # Медные порты
    RJ45_FE = "RJ45_FE", _("RJ-45 (Fast Ethernet 10/100 Mbps)")
    RJ45_GE = "RJ45_GE", _("RJ-45 (Gigabit Ethernet 1 Gbps)")
    RJ45_10G = "RJ45_10G", _("RJ-45 (10GBASE-T)")
    GG45 = "GG45", _("GG45/ARJ45 (Категория 7/7A)")
    TERA = "TERA", _("TERA (Категория 7/7A)")

    # Оптические модули и слоты
    SFP = "SFP", _("SFP (100M/1G)")
    SFP_PLUS = "SFP_PLUS", _("SFP+ (10G)")
    SFP28 = "SFP28", _("SFP28 (25G)")
    QSFP_PLUS = "QSFP_PLUS", _("QSFP+ (40G)")
    QSFP28 = "QSFP28", _("QSFP28 (100G)")
    XFP = "XFP", _("XFP (10G)")

    # Консольный порт
    CONSOLE = "CONSOLE", _("Console (RJ45/USB-B/Mini-USB)")


class PortStatus(models.TextChoices):
    # Единый стиль: имя и значение в верхнем регистре
    ACTIVE = "ACTIVE", _("Активен")
    INACTIVE = "INACTIVE", _("Неактивен")
    DISABLED = "DISABLED", _("Отключен (Admin Down)")
    RESERVED = "RESERVED", _("Зарезервирован")
    FAULTY = "FAULTY", _("Неисправен")


class MemoryType(models.TextChoices):
    # Единый стиль: имя и значение в верхнем регистре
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
        ]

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
    # Единый стиль: имя и значение в верхнем регистре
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
        blank=True,
        default="",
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
            # Инвентарный номер уникален, если задан (не пустая строка)
            models.UniqueConstraint(
                fields=["inventory_number"],
                condition=~Q(inventory_number=""),
                name="%(app_label)s_%(class)s_inv_unique",
            ),
        ]

    def _normalize_identifiers(self):
        """Единая нормализация идентификаторов (приведение к верхнему регистру).

        Пустые/отсутствующие значения приводятся к "" (поле не допускает NULL),
        чтобы не смешивать NULL и пустую строку.
        """
        if self.serial_number:
            self.serial_number = self.serial_number.upper().strip()
        if self.inventory_number:
            self.inventory_number = self.inventory_number.upper().strip() or ""
        else:
            self.inventory_number = ""

    def clean(self):
        super().clean()

        # Единая нормализация перед валидацией
        self._normalize_identifiers()

        # Общее бизнес-правило для всех комплектующих
        if self.status == ComponentStatus.RETIRED and self.device_id is not None:
            raise ValidationError({
                "device": _("Списанное комплектующее не может быть привязано к устройству.")
            })

    def save(self, *args, **kwargs):
        # Гарантируем нормализацию даже при программном сохранении без вызова формы
        self._normalize_identifiers()

        super().save(*args, **kwargs)