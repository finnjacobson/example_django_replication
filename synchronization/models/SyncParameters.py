from django.db import models

from exchange.models import Contacts_Prop
from privser.models import Custom_Fields
from synchronization.models import Sync


class Sync_Parameters(models.Model):
    sync = models.ForeignKey(Sync, on_delete=models.DO_NOTHING, related_name="sync_parameters")
    privser_custom_fields = models.OneToOneField(Custom_Fields, on_delete=models.DO_NOTHING, blank=True, null=True)
    privser_value = models.JSONField(default=dict, blank=True, null=True)
    privser_apply = models.BooleanField(default=False)
    exchange_property = models.OneToOneField(Contacts_Prop, on_delete=models.DO_NOTHING, blank=True, null=True)
    exchange_value = models.JSONField(default=dict, blank=True, null=True)
    exchange_apply = models.BooleanField(default=False)

    def __str__(self):
        return ""

    class Meta:
        verbose_name = "Sync Parameter"
        verbose_name_plural = "Sync Parameters"