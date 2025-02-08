from django.contrib import admin
from company.models.Employees import DispatchingStatus

@admin.register(DispatchingStatus)
class DispatchingStatusAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("employee__email", "dispatch_status",)
    list_display = (
        "id",
        "employee",
        "date",
        # "office_personnel",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "ETA",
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
        # "office_personnel",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "ETA",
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
