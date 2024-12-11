from django.db import models

class Privser_Custom_Fields(models.Model):

    privser_id = models.CharField(max_length=255, blank=True, null=True, unique=False)
    main_field = models.BooleanField(default=False)
    privser_name = models.CharField(max_length=255, unique=False)
    privser_fieldKey = models.CharField(max_length=255, blank=True, null=True)
    privser_placeholder = models.CharField(max_length=255, blank=True, null=True)
    privser_dataType = models.CharField(max_length=255, blank=True, null=True)
    privser_position = models.CharField(max_length=50, blank=True, null=True)
    date_time_format = models.CharField(max_length=50, blank=True, null=True)
    exchange_property_name = models.CharField(max_length=255, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Privser: Custom field"
        verbose_name_plural = "Privser: Custom fields"

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = "Updated"

    def __str__(self):
        return self.privser_name
