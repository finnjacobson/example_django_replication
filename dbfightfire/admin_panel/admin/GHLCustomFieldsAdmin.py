from django.contrib import admin
from dbfightfire.models import GHL_Custom_Fields
from django.utils import formats

@admin.register(GHL_Custom_Fields)
class GHLCustomFieldsAdmin(admin.ModelAdmin):
    list_per_page = 500
    search_fields = ('ghl_id', 'ghl_name', 'aws_property_name')
    list_display = (
        'ghl_name',
        'ghl_dataType',
        'main_field',
        'aws_property_name',
        'date_time_format',
        'updated_at',
    )
    ordering = ('ghl_name',)

    list_editable = ('aws_property_name',)

    fields = [
        'ghl_id',
        'ghl_name',
        'main_field',
        'ghl_fieldKey',
        'ghl_placeholder',
        'ghl_dataType',
        'ghl_position',
        'date_time_format',
        'aws_property_name',
        ('created_at', 'updated_at')
    ]
    readonly_fields = (
        'ghl_id',
        'ghl_name',
        'main_field',
        'ghl_fieldKey',
        'ghl_placeholder',
        'ghl_dataType',
        'ghl_position',
        'created_at',
        'updated_at',
    )

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = 'Updated At'