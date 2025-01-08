from django.db import models

from exchange.models import Contacts_Prop


class Custom_Fields(models.Model):

    privser_id = models.CharField(max_length=255, blank=True, null=True, unique=False)
    main_field = models.BooleanField(default=False)
    privser_name = models.CharField(max_length=255, unique=False)
    privser_fieldKey = models.CharField(max_length=255, blank=True, null=True)
    privser_placeholder = models.CharField(max_length=255, blank=True, null=True)
    privser_dataType = models.CharField(max_length=255, blank=True, null=True)
    privser_position = models.CharField(max_length=50, blank=True, null=True)
    # date_time_format = models.CharField(max_length=50, blank=True, null=True) # вроде как тут это не нужно
    exchange_property_name = models.CharField(max_length=255, blank=True, null=True)
    exchange_property = models.OneToOneField(Contacts_Prop, on_delete=models.DO_NOTHING, blank=True, null=True)
    no_sync = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Custom field"
        verbose_name_plural = "Custom fields"

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = "Updated"

    def __str__(self):
        return self.privser_name
