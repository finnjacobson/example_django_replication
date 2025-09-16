from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django_admin_flexlist import FlexListAdmin

from core.models import HelpTicket


class AttachedToFilter(SimpleListFilter):
    title = "Attached to"
    parameter_name = "attached_to"

    def lookups(self, request, model_admin):
        return [
            ("employees", "Employees"),
            ("firecrew", "FireCrew"),
            ("dispatch", "Dispatch"),
            ("equipment_group", "Equipment group"),
            ("saw", "Saw"),
            ("radio", "Radio"),
            ("phone", "Phone"),
            ("truck", "Truck"),
            ("none", "No attachment"),
        ]

    def queryset(self, request, queryset):
        v = self.value()
        if v == "employees":
            return queryset.filter(employees__isnull=False)
        if v == "firecrew":
            return queryset.filter(firecrew__isnull=False)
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
                employees__isnull=True,
                firecrew__isnull=True,
                dispatch__isnull=True,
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
        "employees",
        "firecrew",
        "dispatch",
        "equipment_group",
        "saw",
        "radio",
        "phone",
        "truck",
        "created_by",
        "created_for",
        "assigned_to",
    )

    # fallback for huge tables (если автокомплит не работает) — добавь raw_id_fields
    raw_id_fields = (
        "employees",
        "firecrew",
        "dispatch",
        "equipment_group",
        "saw",
        "radio",
        "phone",
        "truck",
        "created_by",
        "created_for",
        "assigned_to",
    )

    list_display = (
        "created_at",
        "title",
        "created_for",
        "assigned_to",
        "get_attached_display",
        "status",
        "priority",
        "document_preview",
        "created_by",
        "created_by_admin",
    )

    # list_editable = (
    # )
    ordering = ("priority", "-updated_at",)

    fields = (
        "title",
        "employees",
        "firecrew",
        "dispatch",
        "equipment_group",
        "saw",
        "radio",
        "phone",
        "truck",
        "status",
        "priority",
        ("created_for",
         "assigned_to",),
        "body",
        "note",
        "document",
        "created_by",
        "created_by_admin",
        # "date_opened",
        "date_completed",
        ("created_at",
         "updated_at"),
    )

    def get_readonly_fields(self, request, obj=None):
        print("get_readonly_fields")
        # superuser всегда может редактировать всё
        # if request.user.is_superuser:
        #     return super().get_readonly_fields(request, obj)

        # если создаём новый объект — не делаем массовый readonly (пользователь создаёт)
        if obj is None:
            return super().get_readonly_fields(request, obj)

        # если created_by_admin установлен и НЕ равен текущему юзеру — делаем почти всё readonly
        creator = getattr(obj, "created_by_admin", None)
        if creator and creator != request.user:
            return (
                "title",
                "employees",
                "firecrew",
                "dispatch",
                "equipment_group",
                "saw",
                "radio",
                "phone",
                "truck",
                "priority",
                "created_for",
                "assigned_to",
                "body",
                "document",
                "created_by",
                "created_by_admin",
                "date_completed",
                "created_at",
                "updated_at",
            )
        else:
            return (
                "created_by",
                "created_by_admin",
                "created_at",
                "updated_at",
            )

    readonly_fields = (
        # "date_opened",
        "created_by",
        "created_by_admin",
        "created_at",
        "updated_at",
    )

    list_filter = (AttachedToFilter, "status", "priority")
    search_fields = ("title",)

    def get_attached_display(self, obj):
        name, instance = obj.get_attached()
        if not name:
            return "—"
        return name

    get_attached_display.short_description = "Attached"

    def document_preview(self, obj):
        return obj.document_preview()

    document_preview.short_description = "Preview"
    document_preview.allow_tags = True

    def save_model(self, request, obj, form, change):
        if not change and request.user.is_authenticated:
            obj.created_by_admin = request.user
            employee = getattr(request.user, "employee", None)
            if employee and not obj.created_by:
                obj.created_by = employee
        super().save_model(request, obj, form, change)

    class Media:
        js = ("admin/js/help_ticket_attach.js",)
        css = {"all": ("admin/css/help_ticket_attach.css",)}
