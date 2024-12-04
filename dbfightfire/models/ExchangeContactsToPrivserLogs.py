from django.db import models
from dbfightfire.models import Exchange_Contacts

class Exchange_Contacts_To_Privser_Logs(models.Model):
    class StatusCode(models.IntegerChoices):
        NEW = 0, 'New'
        IN_PROGRESS = 1, 'In Progress'
        COMPLETED = 5, 'Completed'
        CANCELED = 19, 'Canceled'
        ERROR = 400, 'Error'

    exchange_contacts = models.ForeignKey(Exchange_Contacts, on_delete=models.CASCADE, related_name="children", default=1)

    # exchange_contacts_id = models.CharField(max_length=255)
    changed_properties = models.JSONField(default=dict, blank=True, null=True)
    response_privser = models.JSONField(default=dict, blank=True, null=True)
    status_code = models.PositiveSmallIntegerField(choices=StatusCode, default=StatusCode.NEW)
    errors = models.JSONField(default=dict, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Privser: _logs'
        verbose_name_plural = 'Privser: _logs'

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = 'Updated'

    def __str__(self):
        return self.exchange_contacts.email if self.exchange_contacts.email else 'None'
        # return self.exchange_contacts.email
