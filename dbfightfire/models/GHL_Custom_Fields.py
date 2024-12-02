from django.db import models

class GHL_Custom_Fields(models.Model):

    ghl_id = models.CharField(max_length=255, unique=True)
    main_field = models.BooleanField(default=False)
    ghl_name = models.CharField(max_length=255, unique=False)
    ghl_fieldKey = models.CharField(max_length=255)
    ghl_placeholder = models.CharField(max_length=255, blank=True)
    ghl_dataType = models.CharField(max_length=255)
    ghl_position = models.CharField(max_length=50)
    date_time_format = models.CharField(max_length=50, blank=True)
    aws_property_name = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'GHL: Custom field'
        verbose_name_plural = 'GHL: Custom fields'

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = 'Updated'

    def __str__(self):
        return self.ghl_name
