from django.contrib import admin
from privser.models import Custom_Fields
from django.utils import formats

@admin.register(Custom_Fields)
class CustomFieldsAdmin(admin.ModelAdmin):
    list_per_page = 50
    search_fields = ("privser_id", "privser_name", "exchange_property_name")
    list_display = (
        "privser_name",
        "privser_dataType",
        "main_field",
        "exchange_property_name",
        "exchange_property",
        "date_time_format",
        "updated_at",
    )
    ordering = ("privser_name",)

    list_editable = ("exchange_property_name", "exchange_property")

    fields = [
        "privser_id",
        "privser_name",
        "main_field",
        "privser_fieldKey",
        "privser_placeholder",
        "privser_dataType",
        "privser_position",
        "date_time_format",
        "exchange_property_name",
        "exchange_property",
        ("created_at", "updated_at")
    ]
    readonly_fields = (
        "privser_id",
        "privser_name",
        "main_field",
        "privser_fieldKey",
        "privser_placeholder",
        "privser_dataType",
        "privser_position",
        "created_at",
        "updated_at",
    )

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"