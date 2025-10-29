import os

# from dalf.admin import DALFRelatedFieldAjax
from django.contrib import admin
from django.db.models import (
    Count, Prefetch, Sum, Value, DecimalField, F, OuterRef, Subquery, Case, When, ExpressionWrapper
)
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from django_admin_flexlist import FlexListAdmin

from company.models import DayOnFire
from dispatch.models.Dispatch import DispatchInvoicesProxy
from dispatch.models import Invoice


class HasInvoicesFilter(admin.SimpleListFilter):
    title = "Has invoices"
    parameter_name = "has_invoices"

    def lookups(self, request, model_admin):
        return (("1", "With invoices"), ("0", "Without invoices"))

    def queryset(self, request, queryset):
        queryset = queryset.annotate(_inv_cnt=Count("invoices_entries", distinct=True))
        if self.value() == "1":
            return queryset.filter(_inv_cnt__gt=0)
        if self.value() == "0":
            return queryset.filter(_inv_cnt=0)
        return queryset


@admin.register(DispatchInvoicesProxy)
class DispatchInvoicesAdmin(FlexListAdmin):
    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    list_display = (
        "dispatch_title",
        "invoices_column",
        "status_finance",
        "payroll_run",
        "payroll_ready",
        "notes_finance",
        "hours_day_on_fire",
        # "dof_hours",           # by crew_id
        "invoice_total",
        "estimated_hours",
        "invoice_difference",
    )
    list_editable = (
        "payroll_run",
        "payroll_ready",
        "status_finance",
        "notes_finance",
    )
    list_per_page = 100

    search_fields = (
        "ec_number",
        "company",
        "status",
        # "fire__incident_name",  # uncomment if you want search by fire
        # "fire__fire_number",
        # "fire__state",
        "invoices_entries__invoice_number",
        "invoices_entries__status",
    )

    list_filter = (
        "company",
        "status",
        # ("first_operational_period", admin.DateFieldListFilter),  # keep if useful
        HasInvoicesFilter,
        "invoices_entries__status",
        "status_finance",
        # ("invoices_entries", DALFRelatedFieldAjax),  # CHANGED: enable if you want AJAX pick by Invoice
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        qs = (
            qs.select_related("crew", "fire", "contract")  # NEW: added "contract"
              .prefetch_related(
                  Prefetch(
                      "invoices_entries",
                      queryset=Invoice.objects.only(
                          "id", "invoice_number", "invoice_amount", "status", "invoice_date", "file", "updated_at"
                      ).order_by("-updated_at")
                  )
              )
              # .annotate(_inv_cnt=Count("invoices_entries", distinct=True))  # CHANGED: for count sorting/filtering
        )

        zero_decimal = Value(0, output_field=DecimalField(max_digits=12, decimal_places=2))

        # old logic: sum by fire_id (kept as before)
        sub_by_fire = (
            DayOnFire.objects
            .filter(fire_run__crew__fire_id=OuterRef("fire_id"))
            .values("fire_run__crew__fire_id")
            .annotate(total=Coalesce(Sum("hours_per_day"), zero_decimal))
            .values("total")[:1]
        )

        # NEW: sum by crew_id (will be 0 if your FireCrew != Crew mapping is different)
        sub_by_crew = (
            DayOnFire.objects
            .filter(fire_run__crew__id=OuterRef("crew_id"))
            .values("fire_run__crew__id")
            .annotate(total=Coalesce(Sum("hours_per_day"), zero_decimal))
            .values("total")[:1]
        )

        qs = qs.annotate(
            _hours_day_on_fire=Subquery(sub_by_fire),
            _dof_hours=Subquery(sub_by_crew),  # NEW
            _invoice_total=Coalesce(Sum("invoices_entries__invoice_amount"), zero_decimal),  # NEW
        )

        # NEW: Estimated hours = Invoice total / contract.per_dof_hr
        est_expr = ExpressionWrapper(
            F("_invoice_total") / F("contract__per_dof_hr"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )
        qs = qs.annotate(
            _estimated_hours=Case(
                When(contract__per_dof_hr__gt=0, then=est_expr),
                default=Value(None),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )

        # NEW: Invoice difference = Estimated hours - DOF hours (by fire, keeps legacy comparable baseline)
        diff_expr = ExpressionWrapper(
            F("_estimated_hours") - F("_hours_day_on_fire"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )
        qs = qs.annotate(
            _invoice_difference=Case(
                When(_estimated_hours__isnull=False, then=diff_expr),
                default=Value(None),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )

        return qs


    @admin.display(description="Hours (day on fire)", ordering="_hours_day_on_fire")
    def hours_day_on_fire(self, obj):
        return round(float(getattr(obj, "_hours_day_on_fire", 0) or 0), 2)

    @admin.display(description="DOF hours (by crew)", ordering="_dof_hours")
    def dof_hours(self, obj):  # NEW
        v = getattr(obj, "_dof_hours", None)
        return "" if v is None else round(float(v or 0), 2)

    @admin.display(description="Invoice total", ordering="_invoice_total")
    def invoice_total(self, obj):  # NEW
        v = getattr(obj, "_invoice_total", None)
        return "" if v is None else round(float(v or 0), 2)

    @admin.display(description="Estimated hours", ordering="_estimated_hours")
    def estimated_hours(self, obj):  # NEW
        v = getattr(obj, "_estimated_hours", None)
        return "" if v is None else round(float(v or 0), 2)

    @admin.display(description="Invoice difference", ordering="_invoice_difference")
    def invoice_difference(self, obj):  # NEW
        v = getattr(obj, "_invoice_difference", None)
        return "" if v is None else round(float(v or 0), 2)

    @admin.display(description="Dispatch")
    def dispatch_title(self, obj):
        url = reverse("admin:dispatch_dispatch_change", args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, str(obj) or "-")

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

    # # CHANGED: optional count column with proper ordering
    # @admin.display(description="# Inv", ordering="_inv_cnt")
    # def invoice_count_col(self, obj):
    #     return obj._inv_cnt
