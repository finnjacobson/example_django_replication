from django.contrib import admin
from company.models.Employees import DispatchingStatus

@admin.register(DispatchingStatus)
class DispatchingStatusAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    def short_name(self, obj):
        if len(obj.employee.email) > 36:
            return f"{obj.employee.email[:36]}..."
        return obj.employee.email

    short_name.short_description = "Email"

    list_per_page = 100
    search_fields = ("employee__email", "dispatch_status",)
    list_display = (
        "id",
        "short_name",
        "date",
        "time_temporary",
        # "office_personnel",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "dispatch_call_status_temporary",
        "dispatch_category_temporary",
        "ETA",
        "ETA_temporary",
        "location",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    list_editable = ("dispatch_status",)

    fields = [
        "employee",
        "date",
        "time_temporary",
        # "office_personnel",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "dispatch_call_status_temporary",
        "dispatch_category_temporary",
        "ETA",
        "ETA_temporary",
        "location",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "date",
        # "office_personnel",
        # "notes",
        # "positive_interaction",
        # "dispatch_status",
        # "ETA",
        # "location",
        # "is_primary",
    )

    list_filter = ("dispatch_status",)
