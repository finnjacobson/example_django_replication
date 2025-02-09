from django.contrib import admin
from company.models.Employees import Availability

@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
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
    search_fields = ("employee__email", "availability_status", "date_of_change")
    list_display = (
        "id",
        "short_name",
        "availability_status",
        "date_of_change",
        "date_of_expected_future_change",
        # "office_personnel",
        "notes",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date_of_change",)

    fields = [
        "employee",
        "availability_status",
        "date_of_change",
        "date_of_expected_future_change",
        # "office_personnel",
        "notes",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "availability_status",
        # "date_of_change",
        # "date_of_expected_future_change",
        # "office_personnel",
        # "notes",
        # "is_primary",
    )

    list_filter = ("availability_status", "date_of_change")
