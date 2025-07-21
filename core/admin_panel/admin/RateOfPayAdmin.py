from django.contrib import admin
from company.models.Employees import RateOfPay

@admin.register(RateOfPay)
class RateOfPayAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "base_rate", "bonus_rate", "office_rate")
    autocomplete_fields = ("employee",)
    list_display_links = ("updated_at",)

    list_display = (
        "employee",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year",
        "date",
        "updated_at",
    )
    list_editable = (
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year",
        "date",
    )
    ordering = ()

    fields = (
        "employee",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year",
        "date",
        ("updated_at",
        "modified_by"),
    )
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ()
