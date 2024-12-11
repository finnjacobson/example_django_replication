from django.db import models
from exchange.models import Exchange_Contacts

class Request_To_Exchange(models.Model):
    class StatusCode(models.IntegerChoices):
        NEW = 0, "New"
        IN_PROGRESS = 1, "In Progress"
        COMPLETED = 5, "Completed"
        CANCELED = 19, "Canceled"
        ERROR = 400, "Error"

    exchange_contacts = models.ForeignKey(Exchange_Contacts, on_delete=models.CASCADE, related_name="request_to_exchange", blank=True, null=True)

    request = models.JSONField(default=dict)
    status_code = models.PositiveSmallIntegerField(choices=StatusCode, default=StatusCode.NEW)
    errors = models.JSONField(default=dict, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Request"
        verbose_name_plural = "Requests"

    def updated_at_readable(self):
        return self.updated.strftime("%d-%m-%Y %H:%M:%S")


    def __str__(self):
        return self.exchange_contacts.email if self.exchange_contacts.email else "None"
        # return self.exchange_contacts.email
