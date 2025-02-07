from django.db import models

from company.models import Employees
from exchange.models import Contacts_Prop


class Employees_Parameters(models.Model):
    # employees = models.ForeignKey(Employees, on_delete=models.CASCADE, related_name="employees_entries")
    # employees_parameters = models.ForeignKey(Contacts_Prop, on_delete=models.CASCADE, related_name='employees_parameters_entries')
    # contacts = models.ForeignKey(Contacts, on_delete=models.CASCADE, related_name="contacts_parameters_entries")
    # contacts_parameters = models.ForeignKey(Contacts_Prop, on_delete=models.CASCADE, related_name='contacts_parameters_entries')
    # value = models.TextField(blank=True, null=True)
    # modified_by = models.CharField(max_length=100, blank=True, null=True)
    # sync_updated_at = models.DateTimeField(blank=True, null=True)
    # updated_at = models.DateTimeField(auto_now=True)

    employees = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="employees_entries",
        db_index=True,
        db_constraint=False,
        db_column='employees_id'
    )
    employees_parameters = models.ForeignKey(
        Contacts_Prop,
        on_delete=models.CASCADE,
        related_name='employees_parameters_entries',
        db_index=True,
        db_constraint=False,
        db_column='employees_parameters_id'
    )
    # contacts = models.ForeignKey(
    #     Contacts,
    #     on_delete=models.CASCADE,
    #     related_name="contacts_entries",
    #     db_index=True,
    #     db_constraint=False,
    #     db_column='contacts_exc_id'
    # )
    # contacts_parameters = models.ForeignKey(
    #     Contacts_Prop,
    #     on_delete=models.CASCADE,
    #     related_name='contacts_parameters_entries',  # Изменено имя related_name для уникальности
    #     db_index=True,
    #     db_constraint=False,
    #     db_column='contacts_exc_parameters_id'
    # )
    value = models.TextField(blank=True, null=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)
    sync_updated_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return ""

    class Meta:
        verbose_name = "Parameters"
        verbose_name_plural = "Parameters"
        indexes = [
            models.Index(fields=['employees']),
            models.Index(fields=['employees_parameters']),
        ]