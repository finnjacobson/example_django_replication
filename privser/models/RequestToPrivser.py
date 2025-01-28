from django.db import models
from exchange.models import Contacts as ContactsExchange

class Request_To_Privser(models.Model):
    class StatusCode(models.IntegerChoices):
        NEW = 0, "New"
        IN_PROGRESS = 1, "In Progress"
        COMPLETED = 5, "Completed"
        CANCELED = 19, "Canceled"
        EMAIL_ERRORS = 35, "EMAIL ERRORS"
        ERROR = 400, "Error"
        CRITICAL = 404, "Critical"

    contacts = models.ForeignKey(ContactsExchange, on_delete=models.CASCADE, related_name="children", default=1)

    # contacts_id = models.IntegerField()
    changed_properties = models.JSONField(default=dict, blank=True, null=True)
    response_privser = models.JSONField(default=dict, blank=True, null=True)
    status_code = models.PositiveSmallIntegerField(choices=StatusCode, default=StatusCode.NEW)
    errors = models.JSONField(default=dict, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Request"
        verbose_name_plural = "Requests"

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = "Updated"

    def __str__(self):
        return self.contacts.email if self.contacts.email else "None"
        # return self.contacts.email
