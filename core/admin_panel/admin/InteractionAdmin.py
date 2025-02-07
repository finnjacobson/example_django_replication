from django.contrib import admin
from exchange.models.Contacts import Interaction

@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("contact__email", "type_of_interaction", "date", "notes")
    list_display = (
        "id",
        "contact",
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
        "contact",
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
        "contact",
        # "type_of_interaction",
        # "date",
        # "office_personnel",
        # "notes",
        # "positive_interaction",
        # "is_primary",
    )

    list_filter = ("type_of_interaction", "date", "positive_interaction")
