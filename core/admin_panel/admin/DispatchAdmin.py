from dal import autocomplete
from django.contrib import admin
from django import forms
from django.contrib.admin import RelatedOnlyFieldListFilter, SimpleListFilter
from django.contrib.admin.views.main import ChangeList
from django.db.models import Case, When, Value, IntegerField
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html_join
from django.utils.http import urlencode
from django.utils.safestring import mark_safe

from dispatch.models.Dispatch import *


# class NomexInline(admin.TabularInline):
#     model = Nomex
#     extra = 0
#     can_delete = True
#     ordering = ("-updated_at",)
#     readonly_fields = (
#         "edit_link",
#     )
#
#     fields = (
#         "type",
#         "size",
#         "serial_number",
#         "condition",
#         "edit_link",
#     )
#
#     def edit_link(self, instance):
#         if instance.pk:
#             url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
#             return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
#         return "-"
#
#     edit_link.short_description = ""
#
#
# class RadioInline(admin.TabularInline):
#     model = Radio
#     extra = 0
#     can_delete = True
#     ordering = ("-updated_at",)
#     readonly_fields = (
#         "edit_link",
#     )
#
#     fields = (
#         "make",
#         "model",
#         "serial_number",
#         "condition",
#         "edit_link",
#     )
#
#     def edit_link(self, instance):
#         if instance.pk:
#             url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
#             return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
#         return "-"
#
#     edit_link.short_description = ""
#
#
# class SawInline(admin.TabularInline):
#     model = Saw
#     extra = 0
#     can_delete = True
#     ordering = ("-updated_at",)
#     readonly_fields = (
#         "edit_link",
#     )
#
#     fields = (
#         "make",
#         "model",
#         "serial_number",
#         "condition",
#         "edit_link",
#     )
#
#     def edit_link(self, instance):
#         if instance.pk:
#             url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
#             return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
#         return "-"
#
#     edit_link.short_description = ""
#
#
# class TruckInline(admin.TabularInline):
#     model = Truck
#     extra = 0
#     can_delete = True
#     ordering = ("-updated_at",)
#     readonly_fields = (
#         "edit_link",
#     )
#
#     fields = (
#         "make",
#         "model",
#         "serial_number",
#         "owner",
#         "year",
#         "milage",
#         "passengers",
#         "vin_number",
#         "gvwr",
#         "color",
#         "fuel_type",
#         "insurance_expiration_date",
#         "registration_expiration_date",
#         "next_service_date",
#         "insurance_provider",
#         "registration_state",
#         "edit_link",
#     )
#
#     def edit_link(self, instance):
#         if instance.pk:
#             url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
#             return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
#         return "-"
#
#     edit_link.short_description = ""


# class DispatchForm(forms.ModelForm):
#     equipment_groups = forms.ModelMultipleChoiceField(
#         queryset=Equipment_group.objects.filter(dispatch__isnull=True),
#         required=False,
#         widget=admin.widgets.FilteredSelectMultiple("Equipment groups", is_stacked=False)
#     )
#
#     class Meta:
#         model = Dispatch
#         fields = "__all__"
#
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         if self.instance.pk:
#             self.fields["equipment_groups"].queryset = (
#                 Equipment_group.objects.filter(dispatch__isnull=True) |
#                 Equipment_group.objects.filter(dispatch=self.instance)
#             )
#             self.fields["equipment_groups"].initial = self.instance.equipment_group_entries.all()
#
#     def save(self, commit=True):
#         instance = super().save(commit=False)
#         if commit:
#             instance.save()
#         if instance.pk:
#             instance.equipment_group_entries.update(dispatch=None)
#             for group in self.cleaned_data["equipment_groups"]:
#                 group.dispatch = instance
#                 group.save()
#         return instance

class DispatchForm(forms.ModelForm):
    class Meta:
        model = Dispatch
        fields = "__all__"

    # def clean_equipment_group(self):
    #     eg = self.cleaned_data.get("equipment_group")
    #     if eg and eg.status == Status.ON_FIRE:
    #         raise ValidationError("This Equipment group is already 'On fire' and cannot be assigned.")
    #     return eg


class StatusCustomFilter(SimpleListFilter):
    title = "Status"
    parameter_name = "status"

    def lookups(self, request, model_admin):
        return [
            ("all", "All"),
            *[(choice.value, choice.label) for choice in Status],
            ("multiple", 'On Fire + Scheduled'),
        ]

    def queryset(self, request, queryset):
        value = self.value()
        if value == "multiple":
            return queryset.filter(status__in=[Status.ON_FIRE, Status.SCHEDULED])
        elif value in Status.values:
            return queryset.filter(status=value)
        return queryset  # "all" или None

    def choices(self, changelist):
        # Убираем дефолтный `All` (value="?")
        for lookup, title in self.lookup_choices:
            yield {
                "selected": self.value() == lookup,
                "query_string": changelist.get_query_string({self.parameter_name: lookup}),
                "display": title,
            }


class CustomDispatchChangeList(ChangeList):
    def get_ordering(self, request, queryset):
        ordering = super().get_ordering(request, queryset)
        return ("status_priority", *ordering)


@admin.register(Dispatch)
class DispatchAdmin(admin.ModelAdmin):
    def get_changelist(self, request, **kwargs):
        return CustomDispatchChangeList

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            status_priority=Case(
                When(status=Status.ON_FIRE, then=Value(0)),
                When(status=Status.SCHEDULED, then=Value(1)),
                default=Value(2),
                output_field=IntegerField(),
            )
        )

    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    form = DispatchForm

    list_per_page = 100
    search_fields = ("crew__name", "fire__incident_name", "fire__state", "fire__agency", "fire__fire_number")
    autocomplete_fields = ("crew", "contract", "fire", "equipment_group")
    list_display_links = ("updated_at",)

    # list_display_links = ("updated_at",)

    @admin.display(description="")
    def docx_link(self, instance):
        if instance.pk:
            url = reverse("dispatch_docs_docx_get") + "?" + urlencode({"id": str(instance.pk)})
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "docx")
        return "-"

    @admin.display(description="")
    def pdf_link(self, instance):
        if instance.pk:
            url = reverse("dispatch_docs_pdf_get") + "?" + urlencode({"id": str(instance.pk)})
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "pdf")
        return "-"

    @admin.display(description="Global status")
    def set_global_status(self, obj):
        return format_html(
            '<a class="button set_global_status on_fire" href="{}">Set "On Fire"</a><a class="button set_global_status not_on_fire" href="{}">Set "Not On Fire"</a>',
            reverse("dispatch_set_global_status", kwargs={"obj_id": obj.id, "status": Status.ON_FIRE}),
            reverse("dispatch_set_global_status", kwargs={"obj_id": obj.id, "status": Status.NOT_ON_FIRE}),
        )

    @admin.display(description="DOF")
    def day_on_fire_link(self, instance):
        if instance.pk:
            url = reverse("day_on_fire_service") + "?" + urlencode({"dispatch_id": str(instance.pk)})
            return format_html('<a href="{}" target="_blank" rel="noopener noreferrer">DOF</a>', url)
        return "-"

    @admin.display(description="Contract info")
    def contract_info(self, instance):
        if not instance or not instance.pk:
            return "-"

        contract = getattr(instance, "contract", None)
        if not contract:
            return "-"

        number = getattr(contract, "number", None) or "-"

        # Safe file URLs: only if file is set and has .url
        award_file = getattr(contract, "award_sheet_file", None)
        award_url = getattr(award_file, "url", None) if award_file else None

        full_file = getattr(contract, "full_contract", None)
        full_url = getattr(full_file, "url", None) if full_file else None

        parts = [format_html("<li>Number: {}</li>", number)]
        parts.append(
            format_html(
                '<li>{}</li>',
                format_html('<a href="{}" target="_blank" rel="noreferrer noopener">Award sheet file</a>', award_url)
                if award_url else ""
            )
        )
        parts.append(
            format_html(
                '<li>{}</li>',
                format_html('<a href="{}" target="_blank" rel="noreferrer noopener">Full Contract</a>', full_url)
                if full_url else ""
            )
        )
        return format_html("<ul>{}</ul>", format_html("".join(parts)))

    list_display = (
        "updated_at",
        "__str__",
        "company",
        "crew",
        "contract",
        "ec_number",
        "first_operational_period",
        "fourteenth_operational_period",
        "manifest_preview",
        "resource_order_preview",
        "status",
        "camp_location",
        "working_location",
        "needs_maintenance",
        "notes",
        "fire",
        # "equipment_group",
        "all_equipment_display",
        "docx_link",
        "pdf_link",
        "set_global_status",
        "day_on_fire_link",
        # "modified_by",
    )
    list_editable = (
        # "crew",
        # "fire",
        # "ec_number",
        # "equipment_group",
        "first_operational_period",
        "fourteenth_operational_period",
        "status",
        "camp_location",
        "working_location",
        "needs_maintenance",
        "company",
        # "notes",
    )
    ordering = ("-updated_at",)

    fields = (
        "equipment_group",
        "crew",
        "fire",
        "contract",
        "contract_info",
        "ec_number",
        ("manifest", "manifest_preview"),
        ("resource_order", "resource_order_preview"),
        "all_equipment_display",
        "first_operational_period",
        "fourteenth_operational_period",
        "status",
        "camp_location",
        "working_location",
        "needs_maintenance",
        "company",
        "notes",
        "set_global_status",
        "day_on_fire_link",
        ("updated_at", "modified_by"),
        ("docx_link", "pdf_link"),
    )
    readonly_fields = (
        "manifest_preview",
        "resource_order_preview",
        "all_equipment_display",
        "contract_info",
        "updated_at",
        "modified_by",
        "docx_link",
        "pdf_link",
        "set_global_status",
        "day_on_fire_link",
    )

    list_filter = (
        ("crew", RelatedOnlyFieldListFilter),
        ("fire", RelatedOnlyFieldListFilter),
        ("contract", RelatedOnlyFieldListFilter),
        ("equipment_group", RelatedOnlyFieldListFilter),
        StatusCustomFilter,
        "company",
        "needs_maintenance",
    )

    def changelist_view(self, request, extra_context=None):
        if "status" not in request.GET:
            q = request.GET.copy()
            q["status"] = "multiple"
            return HttpResponseRedirect(f"{request.path}?{q.urlencode()}")
        return super().changelist_view(request, extra_context)

    @admin.display(description="Equipment")
    def all_equipment_display(self, obj):
        def render_section(title, items):
            if not items:
                return ""
            return format_html(
                "<strong>{}</strong><ul style='font-style: italic; margin: 0 0 5px 10px;'>"
                "{}"
                "</ul>",
                title,
                format_html_join(
                    "",
                    "<li>{}</li>",
                    ((str(i),) for i in items)
                )
            )

        if not obj.equipment_group:
            return "-"

        eg = obj.equipment_group

        sections = [
            render_section("Truck:", eg.truck_entries.all()),
            render_section("Saw:", eg.saws_entries.all()),
            render_section("Phone:", eg.phone_entries.all()),
            render_section("Radio:", eg.radio_entries.all()),
            render_section("Nomex:", eg.nomex_entries.all()),
        ]
        return mark_safe("".join(sections)) if any(sections) else "-"

    class Media:
        js = ("admin/dispatch/dispatch_row_highlight.js",)
        css = {
            "all": (
                "admin/dispatch/dispatch_row_highlight.css",
                "admin/dispatch/global_status.css",
            )
        }


class EquipmentGroupForm(forms.ModelForm):
    truck = forms.ModelMultipleChoiceField(
        queryset=Truck.objects.none(),
        required=False,
        widget=autocomplete.ModelSelect2Multiple(
            url="truck-autocomplete",
            forward=["instance_id"]
        )
    )
    saw = forms.ModelMultipleChoiceField(
        queryset=Saw.objects.none(),
        required=False,
        widget=autocomplete.ModelSelect2Multiple(
            url="saw-autocomplete",
            forward=["instance_id"],
        )
    )
    phone = forms.ModelMultipleChoiceField(
        queryset=Phone.objects.none(),
        required=False,
        widget=autocomplete.ModelSelect2Multiple(
            url="phone-autocomplete",
            forward=["instance_id"]
        )
    )
    radio = forms.ModelMultipleChoiceField(
        queryset=Radio.objects.none(),
        required=False,
        widget=autocomplete.ModelSelect2Multiple(
            url="radio-autocomplete",
            forward=["instance_id"]
        )
    )
    nomex = forms.ModelMultipleChoiceField(
        queryset=Nomex.objects.none(),
        required=False,
        widget=autocomplete.ModelSelect2Multiple(
            url="nomex-autocomplete",
            forward=["instance_id"]
        )
    )

    class Meta:
        model = Equipment_group
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = self.instance

        if instance.pk and "instance_id" not in self.data:
            self.data = self.data.copy()
            self.data["instance_id"] = str(instance.pk)

        if instance.pk:
            for field_name, related_name, model in [
                ("truck", "truck_entries", Truck),
                ("saw", "saws_entries", Saw),
                ("phone", "phone_entries", Phone),
                ("radio", "radio_entries", Radio),
                ("nomex", "nomex_entries", Nomex),
            ]:
                selected = getattr(instance, related_name).all()
                self.fields[field_name].queryset = model.objects.filter(equipment_group__isnull=True) | selected
                self.fields[field_name].initial = selected
        else:
            self.fields["truck"].queryset = Truck.objects.filter(equipment_group__isnull=True)
            self.fields["saw"].queryset = Saw.objects.filter(equipment_group__isnull=True)
            self.fields["phone"].queryset = Phone.objects.filter(equipment_group__isnull=True)
            self.fields["radio"].queryset = Radio.objects.filter(equipment_group__isnull=True)
            self.fields["nomex"].queryset = Nomex.objects.filter(equipment_group__isnull=True)

        # Расширяем queryset выбранными из POST
        # for field_name, model in [
        #     ("phone", Phone),
        #     ("nomex", Nomex),
        #     ("radio", Radio),
        #     ("saw", Saw),
        #     ("truck", Truck),
        # ]:
        #     try:
        #         ids = [int(x) for x in self.data.getlist(field_name)]
        #         if ids:
        #             self.fields[field_name].queryset |= model.objects.filter(pk__in=ids)
        #     except Exception as e:
        #         print(f"Patch queryset failed for {field_name}: {e}")

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()

        if instance.pk:
            for field_name, model, related_name in [
                ("truck", Truck, "truck_entries"),
                ("saw", Saw, "saws_entries"),
                ("phone", Phone, "phone_entries"),
                ("radio", Radio, "radio_entries"),
                ("nomex", Nomex, "nomex_entries"),
            ]:
                getattr(instance, related_name).exclude(pk__in=[obj.pk for obj in self.cleaned_data.get(field_name, [])]).update(equipment_group=None)
                for obj in self.cleaned_data.get(field_name, []):
                    if obj.equipment_group_id != instance.pk:
                        obj.equipment_group = instance
                        obj.save()

        # if instance.pk:
        #     instance.phone_entries.update(equipment_group=None)
        #     for obj in self.cleaned_data.get("phone", []):
        #         obj.equipment_group = instance
        #         obj.save()
        #
        #     instance.nomex_entries.update(equipment_group=None)
        #     for obj in self.cleaned_data.get("nomex", []):
        #         obj.equipment_group = instance
        #         obj.save()
        #
        #     instance.radio_entries.update(equipment_group=None)
        #     for obj in self.cleaned_data.get("radio", []):
        #         obj.equipment_group = instance
        #         obj.save()
        #
        #     instance.saws_entries.update(equipment_group=None)
        #     for obj in self.cleaned_data.get("saw", []):
        #         obj.equipment_group = instance
        #         obj.save()
        #
        #     instance.truck_entries.update(equipment_group=None)
        #     for obj in self.cleaned_data.get("truck", []):
        #         obj.equipment_group = instance
        #         obj.save()

        return instance

    # def save_m2m(self):
    #     pass


@admin.register(Equipment_group)
class EquipmentGroupAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    form = EquipmentGroupForm

    list_per_page = 100
    search_fields = ("name",)
    # autocomplete_fields = ("dispatch")
    # list_display_links = ("updated_at",)
    list_display_links = ("updated_at",)

    list_display = (
        "updated_at",
        "name",
        "all_equipment_display",
        "status",
        "needs_maintenance",
        "notes",
        # "dispatch",
        # "modified_by",
    )
    list_editable = (
        "status",
        "needs_maintenance",
        # "notes",
        # "crew",
    )
    ordering = ("-updated_at",)

    fields = (
        "name",
        # "dispatch",
        "truck",
        "saw",
        "phone",
        "radio",
        "nomex",
        "status",
        "needs_maintenance",
        "notes",
        ("updated_at", "modified_by")
    )
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = (
        "status",
        "needs_maintenance",
    )

    @admin.display(description="Equipment")
    def all_equipment_display(self, obj):
        def render_section(title, items):
            if not items:
                return ""
            return format_html(
                "<strong>{}</strong><ul style='font-style: italic; margin: 0 0 5px 10px;'>"
                "{}"
                "</ul>",
                title,
                format_html_join(
                    "",
                    "<li>{}</li>",
                    ((str(i),) for i in items)
                )
            )

        if not obj:
            return "-"

        eg = obj

        sections = [
            render_section("Truck:", eg.truck_entries.all()),
            render_section("Saw:", eg.saws_entries.all()),
            render_section("Phone:", eg.phone_entries.all()),
            render_section("Radio:", eg.radio_entries.all()),
            render_section("Nomex:", eg.nomex_entries.all()),
        ]
        return mark_safe("".join(sections)) if any(sections) else "-"

    # inlines = (
    #     NomexInline,
    #     RadioInline,
    #     SawInline,
    #     TruckInline,
    # )
