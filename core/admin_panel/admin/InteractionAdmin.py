from django.contrib import admin
from company.models.Employees import Interaction

@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "type_of_interaction", "date", "notes")
    list_display = (
        "employee",
        "type_of_interaction",
        "date",
        "notes",
        "negative_interaction",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    fields = [
        "employee",
        "type_of_interaction",
        "date",
        "notes",
        "negative_interaction",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
    )

    list_filter = ("type_of_interaction", "date", "negative_interaction")
