import os

from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html, format_html_join

from dispatch.models.Dispatch import DispatchInvoicesProxy
from dispatch.models import Invoice


@admin.register(DispatchInvoicesProxy)
class DispatchInvoicesAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    list_display = (
        "dispatch_title",
        "invoices_column",
        "payroll_ready",
        "payroll_date",
    )
    list_editable = (
        "payroll_ready",
        "payroll_date",
    )
    list_per_page = 100
    search_fields = ()
    list_filter = ()

    @admin.display(
        description="Dispatch",
        # ordering="-updated_at"
    )
    def dispatch_title(self, obj):
        url = reverse(f"admin:dispatch_dispatch_change", args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, str(obj))

    @admin.display(
        description="Invoices",
        # ordering="-updated_at"
    )
    def invoices_column(self, obj):
        invs = obj.invoices_entries.all()
        if not invs:
            return "-"
        app = Invoice._meta.app_label
        model = Invoice._meta.model_name
        rows = []
        for inv in invs:
            invoice_link = reverse(f"admin:{app}_{model}_change", args=[inv.pk])
            file_html = ""
            if inv.file:
                filename = os.path.basename(inv.file.name)
                file_html = format_html(
                    ' - <a href="{}" target="_blank">{}</a>',
                    inv.file.url,
                    filename,
                )
            rows.append(
                format_html(
                    '<a href="{}">{}</a> - {}{}{}',
                    invoice_link,
                    inv.invoice_number or f"Invoice #{inv.pk}",
                    f"${inv.invoice_amount}" if inv.invoice_amount is not None else "",
                    f", {inv.status}" if inv.status else "",
                    # f", {inv.invoice_date.strftime('%Y-%m-%d')}" if inv.invoice_date else "",
                    file_html,
                )
            )
        return format_html(
            '<div style="line-height:1.3;">{}</div>',
            format_html_join("", "{}<br>", ((r,) for r in rows)),
        )
