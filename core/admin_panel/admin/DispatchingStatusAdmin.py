from django.contrib import admin
from django.utils.safestring import mark_safe
from company.models.Employees import DispatchingStatus

@admin.register(DispatchingStatus)
class DispatchingStatusAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "dispatch_status",)
    autocomplete_fields = ["employee"]

    list_display = (
        "employee",
        "date",
        "time_temporary",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "status_preview",
        "dispatch_call_status_temporary",
        "dispatch_category_temporary",
        "ETA",
        "ETA_temporary",
        "location",
        # "updated_at",
        # "modified_by",
    )
    ordering = ("-updated_at",)

    list_editable = (
        "dispatch_status",
        "positive_interaction",
        "ETA",
        "location",
    )

    fields = [
        "employee",
        "date",
        "time_temporary",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "dispatch_call_status_temporary",
        "dispatch_category_temporary",
        "ETA",
        "ETA_temporary",
        "location",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "employee",
        "updated_at",
        "modified_by",
    )

    list_filter = ("dispatch_status",)

    def get_row_css_class(self, obj, index):
        return f"row-status-{obj.dispatch_status.replace(' ', '_')}"

    def status_preview(self, obj):
        color = obj.get_status_color()
        return mark_safe(
            f'<div style="width: 100px; height: 20px; background-color: {color}; border: 1px solid #000;"></div>'
        )

    status_preview.short_description = "Color"
