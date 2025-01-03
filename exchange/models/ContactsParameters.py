from django.db import models

from exchange.models import Contacts


class Contacts_Parameters(models.Model):
    contacts = models.ForeignKey(Contacts, on_delete=models.CASCADE, related_name="parameters")
    name = models.CharField(max_length=255)
    value = models.CharField(max_length=255, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return ""

    class Meta:
        verbose_name = "Parameters"
        verbose_name_plural = "Parameters"