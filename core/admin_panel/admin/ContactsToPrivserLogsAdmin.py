from django.contrib import admin
from privser.models import Contacts_To_Privser_Logs
from django.utils import formats

@admin.register(Contacts_To_Privser_Logs)
class ContactsToPrivserLogsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    search_fields = ("contacts__email",)
    list_display = (
        "contacts",
        "changed_properties",
        "errors",
        "status_code",
        "updated_at",
    )
    ordering = ("-updated_at",)

    fields = [
        "contacts",
        "changed_properties",
        "response_privser",
        "errors",
        "status_code",
        ("created_at", "updated_at")
    ]
    readonly_fields = (
        "contacts",
        "changed_properties",
        "response_privser",
        "errors",
        "created_at",
        "updated_at",
    )

    list_filter = ("status_code",)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"