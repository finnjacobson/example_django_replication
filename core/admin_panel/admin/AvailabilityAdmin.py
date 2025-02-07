from django.contrib import admin
from exchange.models.Contacts import Availability

@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("contact__email", "availability_status", "date_of_change")
    list_display = (
        "id",
        "contact",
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
        "contact",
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
        "contact",
        # "availability_status",
        # "date_of_change",
        # "date_of_expected_future_change",
        # "office_personnel",
        # "notes",
        # "is_primary",
    )

    list_filter = ("availability_status", "date_of_change")
