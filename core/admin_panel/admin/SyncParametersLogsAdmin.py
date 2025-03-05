from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from synchronization.models import Sync_Parameters_Logs


@admin.register(Sync_Parameters_Logs)
class SyncParametersLogsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Email")
    def short_email(self, obj):
        if len(obj.email) > 36:
            return f"{obj.email[:36]}..."
        return obj.email

    short_email.short_description = "Email"

    list_display = (
        "id",
        "short_email",
        "employee",
        "contact_privser",
        "privser_custom_fields",
        "source_system",
        "target_system",
        "property_name",
        "old_value",
        "new_value",
        "old_value_updated",
        "new_value_updated",
        "created_at",
        "updated_at",
        "status_code",
        "body",
    )
    list_editable = ("status_code",)
    list_filter = ("source_system", "target_system", "status_code", "created_at")
    search_fields = ("email", "employee__first_name", "employee__last_name", "contact_privser__email")
    ordering = ("-created_at",)

    def execute_link(self, obj):
        url = reverse("sync_parameters_logs_execute", kwargs={"sync_parameters_logs_id": obj.id})
        return format_html(
            '<a class="button" style="background: var(--delete-button-bg);" href="{}">Execute</a>',
            url
        )

    execute_link.short_description = ""

    fields = [
        (
            "email",
            "employee",
            "contact_privser",
            "execute_link",
        ),
        "privser_custom_fields",
        (
            "source_system",
            "target_system",
        ),
        (
            "property_name",
            "old_value",
            "new_value",
        ),
        (
            "old_value_updated",
            "new_value_updated",
        ),
        (
            "created_at", "updated_at"
        ),
        "status_code",
        "body",
    ]
    readonly_fields = (
        "execute_link",
        "email",
        "employee",
        "contact_privser",
        "privser_custom_fields",
        "source_system",
        "target_system",
        "property_name",
        "new_value",
        "old_value",
        "new_value_updated",
        "old_value_updated",
        "created_at",
        "updated_at"
    )

    def get_queryset(self, request):
        all = request.GET.get('all', 'false').lower()
        queryset = super().get_queryset(request).select_related("employee", "contact_privser", "privser_custom_fields")
        if all == 'true':
            return queryset
        return queryset.filter(removed=False)

    class Media:
        pass
