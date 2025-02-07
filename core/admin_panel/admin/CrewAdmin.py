from django.contrib import admin
from exchange.models.Contacts import Crew

@admin.register(Crew)
class CrewAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("contact__email", "fire__incident_name", "c_number")
    list_display = (
        "id",
        "contact",
        "fire",
        "c_number",
        "contract",
        "crew_boss",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("fire", "c_number")

    fields = [
        "contact",
        "fire",
        "c_number",
        "contract",
        "crew_boss",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "contact",
        # "fire",
        # "c_number",
        # "contract",
        # "crew_boss",
        # "is_primary",
    )

    list_filter = ("fire",)
