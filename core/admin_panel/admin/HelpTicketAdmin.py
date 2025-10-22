from django import forms
from django.contrib import admin
from django.http import HttpResponseRedirect
from django_admin_flexlist import FlexListAdmin

from company.models import Employees
from core.admin_panel.admin.TaskAdmin import CategoryTreeFilter
from core.models import HelpTicket, Task, Category


class AttachedToFilter(admin.SimpleListFilter):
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


class AssignedCombinedFilter(admin.SimpleListFilter):
    title = "Assigned"
    parameter_name = "assigned_to_combined"
    MAX_LOOKUPS = 100

    def lookups(self, request, model_admin):
        qs = model_admin.get_queryset(request)
        assigned_ids = list(
            qs.filter(assigned_to__isnull=False)
            .order_by()
            .values_list("assigned_to", flat=True)
            .distinct()[: self.MAX_LOOKUPS]
        )
        assigned_ids = [i for i in assigned_ids if i]
        employees = Employees.objects.filter(pk__in=assigned_ids)
        lookups = [
            ("all", "All"),
            ("me", "Assigned to me"),
            ("unassigned", "Unassigned"),
        ]
        for e in employees:
            label = e
            lookups.append((str(e.pk), label))
        return lookups

    def queryset(self, request, queryset):
        val = self.value()
        if not val or val == "all":
            return queryset
        if val == "me":
            emp = getattr(request.user, "employee", None)
            if emp:
                return queryset.filter(assigned_to=emp, status__in=["processing", "send"])
            return queryset.filter(assigned_to__user=request.user, status__in=["processing", "send"])
        if val == "unassigned":
            return queryset.filter(assigned_to__isnull=True)
        try:
            return queryset.filter(assigned_to__pk=int(val))
        except Exception:
            return queryset

    # ---- вот эта штука убирает дефолтный duplicate "All" ----
    def choices(self, changelist):
        for lookup, title in self.lookup_choices:
            yield {
                "selected": self.value() == lookup,
                "query_string": changelist.get_query_string({self.parameter_name: lookup}),
                "display": title,
            }


class StatusCombinedFilter(admin.SimpleListFilter):
    title = "Status"
    parameter_name = "status_combined"

    def lookups(self, request, model_admin):
        return [
            ("all", "All"),
            ("send", "Send"),
            ("processing", "Processing"),
            ("completed", "Completed"),
            ("unresolved", "Unresolved"),
            ("processing_send", "Processing & Send"),
        ]

    def queryset(self, request, queryset):
        val = self.value()
        if not val or val == "all":
            return queryset
        if val == "processing_send":
            return queryset.filter(status__in=["processing", "send"])
        return queryset.filter(status=val)

    # переопределяем choices(), чтобы убрать дефолтный дублирующий "All"
    def choices(self, changelist):
        for lookup, title in self.lookup_choices:
            yield {
                "selected": self.value() == lookup,
                "query_string": changelist.get_query_string({self.parameter_name: lookup}),
                "display": title,
            }


# widget для ясного отображения дерева в выпадашке
class CategoryChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f'{"— " * (obj.get_depth() - 1)}{obj.name}'


class HelpTicketForm(forms.ModelForm):
    category = CategoryChoiceField(
        queryset=Category.objects.all().order_by("path"), required=False
    )

    class Meta:
        model = HelpTicket
        fields = "__all__"


@admin.register(HelpTicket)
class HelpTicketAdmin(FlexListAdmin):
    form = HelpTicketForm
    list_per_page = 100

    # def changelist_view(self, request, extra_context=None):
    #     if "assigned_to_combined" not in request.GET:
    #         q = request.GET.copy()
    #         q["assigned_to_combined"] = "me"
    #         return HttpResponseRedirect(f"{request.path}?{q.urlencode()}")
    #     return super().changelist_view(request, extra_context)

    def changelist_view(self, request, extra_context=None):
        q = request.GET.copy()
        changed = False

        if not q.get("assigned_to_combined"):
            q["assigned_to_combined"] = "me"
            changed = True

        if not q.get("status_combined"):
            q["status_combined"] = "unresolved"
            changed = True

        if changed:
            return HttpResponseRedirect(f"{request.path}?{q.urlencode()}")

        return super().changelist_view(request, extra_context)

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
    # raw_id_fields = (
    #     "employees",
    #     "firecrew",
    #     "dispatch",
    #     "equipment_group",
    #     "saw",
    #     "radio",
    #     "phone",
    #     "truck",
    #     "created_by",
    #     "created_for",
    #     "assigned_to",
    # )

    list_display = (
        "created_at",
        "title",
        "created_for",
        "assigned_to",
        "get_attached_display",
        "status",
        "priority",
        "document_preview",
        "category",
        "tools",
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
        "category",
        "tools",
        "created_by",
        "created_by_admin",
        # "date_opened",
        "date_completed",
        ("created_at",
         "updated_at"),
    )

    def get_readonly_fields(self, request, obj=None):
        # superuser всегда может редактировать всё
        # if request.user.is_superuser:
        #     return super().get_readonly_fields(request, obj)

        # если создаём новый объект — не делаем массовый readonly (пользователь создаёт)
        if obj is None:
            return super().get_readonly_fields(request, obj)

        # если created_by_admin установлен и НЕ равен текущему юзеру — делаем почти всё readonly
        # creator = getattr(obj, "created_by_admin", None)
        # if creator and creator != request.user:
        if False:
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
                "category",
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

    list_filter = (
        AssignedCombinedFilter,
        AttachedToFilter,
        StatusCombinedFilter,
        "priority",
        CategoryTreeFilter,
        "tools",
        # ("assigned_to", admin.RelatedOnlyFieldListFilter),
        ("created_for", admin.RelatedOnlyFieldListFilter),
        ("created_by", admin.RelatedOnlyFieldListFilter),
        ("created_by_admin", admin.RelatedOnlyFieldListFilter),
        # ("created_for", DALFRelatedFieldAjax),
        # ("assigned_to", DALFRelatedFieldAjax),
    )
    search_fields = ("title",)

    def get_attached_display(self, obj):
        name, instance = obj.get_attached()
        if not name:
            return "—"
        return name

    get_attached_display.short_description = "Attached"

    def save_model(self, request, obj, form, change):
        if not change and request.user.is_authenticated:
            obj.created_by_admin = request.user
            employee = getattr(request.user, "employee", None)
            if employee and not obj.created_by:
                obj.created_by = employee
        super().save_model(request, obj, form, change)

    class Media:
        js = ("admin/js/help_ticket_attach.js",)
        css = {"all": (
            "admin/css/help_ticket_attach.css",
        )}
