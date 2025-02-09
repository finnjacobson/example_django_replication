from django.contrib import admin
from company.models.Employees import Interaction

@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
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
    search_fields = ("employee__email", "type_of_interaction", "date", "notes")
    list_display = (
        "id",
        "short_name",
        "type_of_interaction",
        "date",
        # "office_personnel",
        "notes",
        "positive_interaction",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    fields = [
        "employee",
        "type_of_interaction",
        "date",
        # "office_personnel",
        "notes",
        "positive_interaction",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "type_of_interaction",
        # "date",
        # "office_personnel",
        # "notes",
        # "positive_interaction",
        # "is_primary",
    )

    list_filter = ("type_of_interaction", "date", "positive_interaction")
