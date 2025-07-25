from django.contrib import admin
from django import forms
from django.contrib.admin import RelatedOnlyFieldListFilter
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


@admin.register(Dispatch)
class DispatchAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    # form = DispatchForm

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

    list_display = (
        "updated_at",
        "__str__",
        "crew",
        "fire",
        "contract",
        "ec_number",
        "all_equipment_display",
        "manifest_preview",
        "resource_order_preview",
        "equipment_group",
        "status",
        "needs_maintenance",
        "notes",
        "docx_link",
        "pdf_link",
        # "modified_by",
    )
    list_editable = (
        # "crew",
        # "fire",
        "ec_number",
        "equipment_group",
        "status",
        "needs_maintenance",
        # "notes",
    )
    ordering = ("-updated_at",)

    fields = (
        "equipment_group",
        "crew",
        "fire",
        "contract",
        "ec_number",
        ("manifest", "manifest_preview"),
        ("resource_order", "resource_order_preview"),
        "all_equipment_display",
        "status",
        "needs_maintenance",
        "notes",
        ("updated_at", "modified_by"),
        ("docx_link", "pdf_link"),
    )
    readonly_fields = (
        "manifest_preview",
        "resource_order_preview",
        "all_equipment_display",
        "updated_at",
        "modified_by",
        "docx_link",
        "pdf_link",
    )

    list_filter = (
        ("crew", RelatedOnlyFieldListFilter),
        ("fire", RelatedOnlyFieldListFilter),
        ("contract", RelatedOnlyFieldListFilter),
        ("equipment_group", RelatedOnlyFieldListFilter),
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

        if not obj.equipment_group:
            return "-"

        eg = obj.equipment_group

        sections = [
            render_section("Phone:", eg.phone_entries.all()),
            render_section("Truck:", eg.truck_entries.all()),
            render_section("Radio:", eg.radio_entries.all()),
            render_section("Saw:", eg.saws_entries.all()),
            render_section("Nomex:", eg.nomex_entries.all()),
        ]
        return mark_safe("".join(sections)) if any(sections) else "-"


class EquipmentGroupForm(forms.ModelForm):
    phone = forms.ModelMultipleChoiceField(
        queryset=Phone.objects.filter(equipment_group__isnull=True),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple("Phone", is_stacked=False)
    )
    nomex = forms.ModelMultipleChoiceField(
        queryset=Nomex.objects.filter(equipment_group__isnull=True),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple("Nomex", is_stacked=False)
    )
    radio = forms.ModelMultipleChoiceField(
        queryset=Radio.objects.filter(equipment_group__isnull=True),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple("Radio", is_stacked=False)
    )
    saw = forms.ModelMultipleChoiceField(
        queryset=Saw.objects.filter(equipment_group__isnull=True),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple("Saw", is_stacked=False)
    )
    truck = forms.ModelMultipleChoiceField(
        queryset=Truck.objects.filter(equipment_group__isnull=True),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple("Truck", is_stacked=False)
    )

    class Meta:
        model = Equipment_group
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["phone"].queryset = Phone.objects.filter(equipment_group__isnull=True) | Phone.objects.filter(equipment_group=self.instance)
            self.fields["phone"].initial = self.instance.phone_entries.all()

            self.fields["nomex"].queryset = Nomex.objects.filter(equipment_group__isnull=True) | Nomex.objects.filter(equipment_group=self.instance)
            self.fields["nomex"].initial = self.instance.nomex_entries.all()

            self.fields["radio"].queryset = Radio.objects.filter(equipment_group__isnull=True) | Radio.objects.filter(equipment_group=self.instance)
            self.fields["radio"].initial = self.instance.radio_entries.all()

            self.fields["saw"].queryset = Saw.objects.filter(equipment_group__isnull=True) | Saw.objects.filter(equipment_group=self.instance)
            self.fields["saw"].initial = self.instance.saws_entries.all()

            self.fields["truck"].queryset = Truck.objects.filter(equipment_group__isnull=True) | Truck.objects.filter(equipment_group=self.instance)
            self.fields["truck"].initial = self.instance.truck_entries.all()

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        if instance.pk:
            instance.phone_entries.update(equipment_group=None)
            for obj in self.cleaned_data["phone"]:
                obj.equipment_group = instance
                obj.save()

            instance.nomex_entries.update(equipment_group=None)
            for obj in self.cleaned_data["nomex"]:
                obj.equipment_group = instance
                obj.save()

            instance.radio_entries.update(equipment_group=None)
            for obj in self.cleaned_data["radio"]:
                obj.equipment_group = instance
                obj.save()

            instance.saws_entries.update(equipment_group=None)
            for obj in self.cleaned_data["saw"]:
                obj.equipment_group = instance
                obj.save()

            instance.truck_entries.update(equipment_group=None)
            for obj in self.cleaned_data["truck"]:
                obj.equipment_group = instance
                obj.save()

        return instance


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
        "phone",
        "nomex",
        "radio",
        "saw",
        "truck",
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
            render_section("Phone:", eg.phone_entries.all()),
            render_section("Truck:", eg.truck_entries.all()),
            render_section("Radio:", eg.radio_entries.all()),
            render_section("Saw:", eg.saws_entries.all()),
            render_section("Nomex:", eg.nomex_entries.all()),
        ]
        return mark_safe("".join(sections)) if any(sections) else "-"

    # inlines = (
    #     NomexInline,
    #     RadioInline,
    #     SawInline,
    #     TruckInline,
    # )
