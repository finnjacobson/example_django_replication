from django.contrib import admin
from company.models.Employees import TaskBook

@admin.register(TaskBook)
class TaskBookAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "type_of_taskbook", "initiated_date", "completed_date")
    list_display = (
        "id",
        "employee",
        "type_of_taskbook",
        "initiated_date",
        "completed_date",
        "updated_date",
        "final_evaluator",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-initiated_date", "-completed_date")

    fields = [
        "employee",
        "type_of_taskbook",
        "initiated_date",
        "completed_date",
        "updated_date",
        "final_evaluator",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "type_of_taskbook",
        # "initiated_date",
        # "completed_date",
        # "final_evaluator",
        # "link_to_document",
        # "is_primary",
    )

    list_filter = ("type_of_taskbook", )
