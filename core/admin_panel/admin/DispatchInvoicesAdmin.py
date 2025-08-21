import os

from dalf.admin import DALFRelatedFieldAjax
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
    list_filter = (
        ("dispatch_title", DALFRelatedFieldAjax),
    )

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

        def fmt_amount(x):
            return f"${x:,.2f}" if x is not None else ""

        rows = []
        for inv in invs:
            inv_url = reverse(f"admin:{app}_{model}_change", args=[inv.pk])

            meta_parts = []
            if inv.invoice_amount is not None:
                meta_parts.append(fmt_amount(inv.invoice_amount))
            if inv.status:
                meta_parts.append(inv.status)
            meta_html = " · ".join(meta_parts)

            file_html = ""
            if inv.file:
                filename = os.path.basename(inv.file.name)
                file_html = format_html(
                    '<div style="font-size:12px;">File: <a href="{}" target="_blank" title="{}">{}</a></div>',
                    inv.file.url,
                    inv.file.name,
                    filename,
                )

            rows.append(format_html(
                '<li style="margin:0; padding:6px 0; border-bottom:1px solid #eee;">'
                '<div><a href="{}"><strong>{}</strong></a></div>'
                '<div style="font-size:12px; color:#555;">{}</div>'
                '{}'
                '</li>',
                inv_url,
                inv.invoice_number or f"Invoice #{inv.pk}",
                meta_html,
                file_html,
            ))

        return format_html(
            '<ul style="list-style:none; margin:0; padding:0; line-height:1.35;">{}</ul>',
            format_html_join("", "{}", ((r,) for r in rows)),
        )
