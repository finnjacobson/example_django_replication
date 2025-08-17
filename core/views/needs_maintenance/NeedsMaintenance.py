from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.urls import reverse
from django.views import View

from dispatch.models import Dispatch
from dispatch.models.Dispatch import Equipment_group, Nomex, Saw, Radio, Phone, Truck


@method_decorator(staff_member_required, name="dispatch")
class NeedsMaintenanceView(View):
    template_name = "admin/needs_maintenance/needs_maintenance.html"

    def get(self, request, *args, **kwargs):
        title = "Needs maintenance"

        dispatch_qs = (
            Dispatch.objects.filter(needs_maintenance=True)
            # .select_related("crew", "fire")
            .order_by("-updated_at")
        )

        equipment_group_qs = (
            Equipment_group.objects.filter(needs_maintenance=True)
            .order_by("-updated_at")
        )

        truck_qs = (
            Truck.objects.filter(needs_maintenance=True)
            .order_by("-updated_at")
        )

        saw_qs = (
            Saw.objects.filter(needs_maintenance=True)
            .order_by("-updated_at")
        )

        radio_qs = (
            Radio.objects.filter(needs_maintenance=True)
            .order_by("-updated_at")
        )

        phone_qs = (
            Phone.objects.filter(needs_maintenance=True)
            .order_by("-updated_at")
        )

        # nomex_qs = (
        #     Nomex.objects.filter(needs_maintenance=True)
        #     .order_by("-updated_at")
        # )

        def admin_change_url(obj):
            opts = obj._meta
            return reverse(f"admin:{opts.app_label}_{opts.model_name}_change", args=[obj.pk])

        dispatch_items = [(obj, admin_change_url(obj)) for obj in dispatch_qs]
        equipment_group_items = [(obj, admin_change_url(obj)) for obj in equipment_group_qs]
        truck_items = [(obj, admin_change_url(obj)) for obj in truck_qs]
        saw_items = [(obj, admin_change_url(obj)) for obj in saw_qs]
        radio_items = [(obj, admin_change_url(obj)) for obj in radio_qs]
        phone_items = [(obj, admin_change_url(obj)) for obj in phone_qs]
        # nomex_items = [(obj, admin_change_url(obj)) for obj in nomex_qs]

        context = {
            "title": title,
            "dispatch_items": dispatch_items,
            "equipment_group_items": equipment_group_items,
            "truck_items": truck_items,
            "saw_items": saw_items,
            "radio_items": radio_items,
            "phone_items": phone_items,
            # "nomex_items": nomex_items,
        }
        return render(request, self.template_name, context)
