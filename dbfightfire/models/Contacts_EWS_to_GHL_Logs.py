from django.db import models
from dbfightfire.models import Contacts_EWS

class Contacts_EWS_to_GHL_Logs(models.Model):

    contacts_ews = models.ForeignKey(Contacts_EWS, on_delete=models.CASCADE, related_name="children", default=0)

    # contacts_ews_id = models.CharField(max_length=255)
    changed_properties = models.JSONField(default=dict, blank=True, null=True)
    status_code = models.PositiveSmallIntegerField(choices=Contacts_EWS.StatusCode, default=Contacts_EWS.StatusCode.NEW)
    body = models.JSONField(default=dict, blank=True, null=True)
    errors = models.JSONField(default=dict, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'GHL: _logs'
        verbose_name_plural = 'GHL: _logs'

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = 'Updated'

    def __str__(self):
        return self.contacts_ews.email
