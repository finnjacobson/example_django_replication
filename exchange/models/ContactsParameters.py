from django.db import models

from exchange.models import Contacts as ContactsExchange, Contacts_Prop


class Contacts_Parameters(models.Model):
    contacts = models.ForeignKey(ContactsExchange, on_delete=models.CASCADE, related_name="exc_parameters")
    contacts_parameters = models.ForeignKey(Contacts_Prop, on_delete=models.CASCADE, related_name='contacts_exc_parameters')
    # name = models.CharField(max_length=255)
    value = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return ""

    class Meta:
        verbose_name = "Parameters"
        verbose_name_plural = "Parameters"
        indexes = [
            models.Index(fields=['contacts']),
            models.Index(fields=['contacts_parameters']),
        ]