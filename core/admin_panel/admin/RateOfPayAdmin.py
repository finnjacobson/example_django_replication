from django.contrib import admin
from company.models.Employees import RateOfPay

@admin.register(RateOfPay)
class RateOfPayAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("base_rate", "bonus_rate", "office_rate")
    autocomplete_fields = ["employee"]
    list_display = (
        "employee",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
    )
    list_editable = (
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
    )
    ordering = ("-base_rate", "-bonus_rate", "-office_rate")

    fields = [
        "employee",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ()
