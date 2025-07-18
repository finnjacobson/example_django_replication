from django.db import models
from company.models import FireCrew
from core.utils import model_directory_path
from dispatch.models import Dispatch


class ContractType(models.TextChoices):
    ENGINE = "Engine", "Engine"
    CREW = "Crew", "Crew"


class Contracts(models.Model):
    # dispatch = models.OneToOneField(Dispatch, null=True, on_delete=models.SET_NULL, verbose_name="Dispatch")
    dispatch = models.ManyToManyField(Dispatch, blank=True, verbose_name="Dispatches")
    firecrew = models.OneToOneField(FireCrew, null=True, on_delete=models.SET_NULL, verbose_name="Crew")

    number = models.CharField(max_length=100, blank=False, null=False, unique=False, verbose_name="Contract number")
    type_category = models.CharField(
        max_length=25,
        choices=ContractType.choices,
        default=ContractType.ENGINE,
        blank=False,
        null=False,
        verbose_name="Type category"
    )
    type_number = models.IntegerField(blank=True, null=True, verbose_name="Type number")
    dispatch_address = models.CharField(max_length=255, blank=True, null=True, verbose_name="Dispatch address")
    region = models.PositiveSmallIntegerField(blank=True, null=True, verbose_name="Region")
    agency = models.CharField(max_length=100, blank=True, null=True, verbose_name="Agency")
    rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Rate")
    expiration_date = models.DateField(blank=True, null=True, verbose_name="Expiration date")

    award_sheet_file = models.FileField(upload_to=model_directory_path, blank=True, null=True, verbose_name="Award sheet file")

    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Contract"
        verbose_name_plural = "Contracts"

    def __str__(self):
        return self.number
