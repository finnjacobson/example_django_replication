from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django_admin_flexlist import FlexListAdmin

from core.models import HelpTicket


class AttachedToFilter(SimpleListFilter):
    title = "Attached to"
    parameter_name = "attached_to"

    #     employee = models.ForeignKey("company.Employees", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_employee")
    #     crew = models.ForeignKey("company.Crew", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_crew")
    #     dispatch = models.ForeignKey("dispatch.Dispatch", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_dispatch")
    #     equipment_group = models.ForeignKey("dispatch.Equipment_group", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_equipment_group")
    #     saw = models.ForeignKey("dispatch.Saw", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_saw")
    #     radio = models.ForeignKey("dispatch.Radio", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_radio")
    #     phone = models.ForeignKey("dispatch.Phone", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_phone")
    #     truck = models.ForeignKey("dispatch.Truck", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_truck")

    def lookups(self, request, model_admin):
        return [
            ("employee", "Employee"),
            ("crew", "Crew"),
            ("dispatch", "Dispatch"),
            ("equipment_group", "Equipment group"),
            ("saw", "Saw"),
            ("radio", "Radio"),
            ("phone", "Phone"),
            ("truck", "Truck"),
        ]

    def queryset(self, request, queryset):
        v = self.value()
        if v == "employee":
            return queryset.filter(employee__isnull=False)
        if v == "crew":
            return queryset.filter(crew__isnull=False)
        if v == "dispatch":
            return queryset.filter(dispatch__isnull=False)
        if v == "equipment_group":
            return queryset.filter(equipment_group__isnull=False)
        if v == "saw":
            return queryset.filter(saw__isnull=False)
        if v == "radio":
            return queryset.filter(radio__isnull=False)
        if v == "phone":
            return queryset.filter(phone__isnull=False)
        if v == "truck":
            return queryset.filter(truck__isnull=False)
        if v == "none":
            return queryset.filter(
                employee__isnull=True,
                dispatch__isnull=True,
                crew__isnull=True,
                equipment_group__isnull=True,
                saw__isnull=True,
                radio__isnull=True,
                phone__isnull=True,
                truck__isnull=True,
            )
        return queryset


@admin.register(HelpTicket)
class HelpTicketAdmin(FlexListAdmin):
    list_per_page = 100

    autocomplete_fields = (
        "employee",
        "crew",
        "dispatch",
        "equipment_group",
        "saw",
        "radio",
        "phone",
        "truck",
        "created_by",
        "responsible_person",
    )

    list_display = ("id", "title", "status", "priority", "created_at", "get_attached_display")
    list_filter = (AttachedToFilter, "status", "priority")

    def get_attached_display(self, obj):
        name, instance = obj.get_attached()
        return f"{name}:{getattr(instance, 'id', '')}" if name else "—"

    get_attached_display.short_description = "Attached"
