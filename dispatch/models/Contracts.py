# from django.core.exceptions import ValidationError
from django.db import models
from core.utils import model_directory_path


class ContractType(models.TextChoices):
    ENGINE = "Engine", "Engine"
    CREW = "Crew", "Crew"


class Contracts(models.Model):
    # dispatch = models.OneToOneField(Dispatch, null=True, on_delete=models.SET_NULL, verbose_name="Dispatch")
    # dispatch = models.ManyToManyField(Dispatch, blank=True, verbose_name="Dispatches")
    # firecrew = models.OneToOneField("company.FireCrew", blank=True, unique=False, null=True, on_delete=models.SET_NULL, verbose_name="Crew")
    truck = models.ForeignKey("dispatch.Truck", blank=True, null=True, on_delete=models.SET_NULL, verbose_name="Truck")

    number = models.CharField(max_length=100, blank=False, null=False, unique=False, verbose_name="Contract number")
    award_number = models.CharField(max_length=100, blank=True, null=True, verbose_name="Award Number")
    resource_number = models.CharField(max_length=100, blank=True, null=True, verbose_name="Resource Number")
    type_category = models.CharField(
        max_length=25,
        choices=ContractType.choices,
        blank=True,
        null=True,
        editable=True,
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

    # def clean(self):
    #     if bool(self.firecrew) == bool(self.truck):
    #         raise ValidationError("Please specify either Crew or Truck, but not both.")

    # def save(self, *args, **kwargs):
    #     if self.firecrew and not self.truck:
    #         self.type_category = ContractType.CREW
    #     elif self.truck and not self.firecrew:
    #         self.type_category = ContractType.ENGINE
    #     super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Contract"
        verbose_name_plural = "Contracts"

    def __str__(self):
        parts = []
        if self.resource_number:
            parts.append(self.resource_number)
        if self.type_category:
            parts.append(self.type_category)
        if self.agency:
            parts.append(self.agency)
        if self.region:
            parts.append(str(self.region))
        return ", ".join(parts)
