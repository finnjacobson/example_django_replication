from django.contrib import admin
from exchange.models.Contacts import RateOfPay

@admin.register(RateOfPay)
class RateOfPayAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("base_rate", "bonus_rate", "office_rate")
    list_display = (
        "id",
        "base_rate",
        "bonus_rate",
        "office_rate",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-base_rate", "-bonus_rate", "-office_rate")

    fields = [
        "base_rate",
        "bonus_rate",
        "office_rate",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "base_rate",
        # "bonus_rate",
        # "office_rate",
        # "is_primary",
    )

    list_filter = ()
