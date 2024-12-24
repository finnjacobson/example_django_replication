from django.contrib import admin
from django.utils.html import format_html

from privser.models import Request_To_Privser
from django.utils import formats

@admin.register(Request_To_Privser)
class RequestToPrivserAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def execute_link(self, obj):
        return format_html(
            '<a class="button" style="background: var(--delete-button-bg);" href="/request/to/privser/{}">Execute</a>',
            obj.id
        )
    execute_link.short_description = "Execute"

    search_fields = ("contacts__email",)
    list_display = (
        "id",
        "contacts",
        "changed_properties",
        "errors",
        "status_code",
        "updated_at",
        "execute_link",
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