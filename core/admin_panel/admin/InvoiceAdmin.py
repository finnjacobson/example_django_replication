from django.contrib import admin
from django_admin_flexlist import FlexListAdmin

from dispatch.models import Invoice


@admin.register(Invoice)
class InvoiceAdmin(FlexListAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("invoice_number",)
    autocomplete_fields = ("dispatch",)
    list_display_links = ("updated_at",)

    list_display = (
        "updated_at",
        "dispatch",
        "invoice_date",
        "status",
        "dispatch__company",
        "invoice_number",
        "dispatch__fire__incident_name",
        "dispatch__fire__fire_number",
        "dispatch__ec_number",
        "start_date",
        "finish_date",
        "number_of_days",
        "invoice_amount",
        "dispatch__crew__crew_boss",
        "date_paid",
        "check_amount",
        "change_in_payment",
        "file",
        "notes",
    )
    list_editable = (
        "dispatch",
        "invoice_date",
        "status",
        "invoice_number",
        "start_date",
        "finish_date",
        "number_of_days",
        "invoice_amount",
        "date_paid",
        "check_amount",
        "change_in_payment",
    )
    ordering = ("-updated_at",)

    fields = (
        "dispatch",
        "invoice_date",
        "status",
        "invoice_number",
        "start_date",
        "finish_date",
        "number_of_days",
        "invoice_amount",
        "date_paid",
        "check_amount",
        "change_in_payment",
        "file",
        "notes",
        ("created_at", "updated_at")
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_filter = (
        "status",
    )
