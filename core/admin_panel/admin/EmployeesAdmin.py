from django.contrib import admin
from django.db.models import Count, Prefetch
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse

# from company.models.EmployeesParameters import Employees_Parameters
from django.utils.safestring import mark_safe

from company.models import Employees_Parameters
from company.models.Employees import *

from exchange.models import Contacts_Prop


# admin.StackedInline
# admin.TabularInline

# class EmployeesParametersInline(admin.TabularInline):  # admin.StackedInline
#     def has_add_permission(self, request, obj=None):
#         return False
#
#     def get_queryset(self, request):
#         qs = super().get_queryset(request)
#         return qs.exclude(contacts_prop__param_mirror=True).filter(contacts_prop__property_name="text_body")
#
#     model = Employees_Parameters
#     fields = (
#         # "contacts_prop",
#         "value",
#     )
#     readonly_fields = (
#         # "contacts_prop",
#         "value",
#     )
#     extra = 0
#     can_delete = False
#     # ordering = ["-updated_at"]


class EmergencyContactInline(admin.StackedInline):
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = EmergencyContact
    fk_name = "employee"
    fields = (
        "type",
        "relation_to_you",
        "is_primary",
        "relationship",
        "edit_link",
    )
    readonly_fields = (
        "relationship",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class MSPAInline(admin.StackedInline):
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = MSPA
    fields = (
        "issue_date",
        "expiration_date",
        "MSPA_number",
        # "document",
        "document_preview",
        "edit_link",
    )
    readonly_fields = (
        "document_preview",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class IdentificationDocumentsInline(admin.StackedInline):
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = IdentificationDocuments
    fields = (
        "type",
        "issue_date",
        "expiration_date",
        "number",
        "endorsement",
        "restriction",
        # "document",
        "document_preview",
        "edit_link",
    )
    readonly_fields = (
        "document_preview",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class DispatchingStatusInline(admin.StackedInline):
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = DispatchingStatus
    fields = (
        "date",
        "positive_interaction",
        "dispatch_status",
        "dispatch_category",
        "ETA",
        "location",
        "notes",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class CompanyManifestInline(admin.StackedInline):
    model = CompanyManifest
    fields = (
        "date",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class DrugTestInline(admin.StackedInline):
    model = DrugTest
    fields = (
        "date",
        "result",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class NomexCheckOutInline(admin.StackedInline):
    model = NomexCheckOut
    fields = (
        "date",
        "pants_serial_number",
        "shirt_serial_number",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class NomexCheckInInline(admin.StackedInline):
    model = NomexCheckIn
    fields = (
        "date",
        "pants_serial_number",
        "shirt_serial_number",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class EmploymentPacketInline(admin.StackedInline):
    model = EmploymentPacket
    fields = (
        "packet_name",
        "date_sent",
        "date_signed",
        # "document",
        "document_preview",
        "edit_link",
    )
    readonly_fields = (
        "document_preview",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class IQCCardInline(admin.StackedInline):
    model = IQCCard
    fields = (
        "position",
        "pack_test",
        "document",
        "date",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class InteractionInline(admin.StackedInline):
    model = Interaction
    fields = (
        "type_of_interaction",
        "date",
        "negative_interaction",
        "notes",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class TaskBookInline(admin.StackedInline):
    model = TaskBook
    fields = (
        "type_of_taskbook",
        "initiated_date",
        "completed_date",
        "updated_date",
        "final_evaluator",
        # "document",
        "document_preview",
        "edit_link",
    )
    readonly_fields = (
        "document_preview",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class AvailabilityInline(admin.StackedInline):
    model = Availability
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]
    readonly_fields = (
        "edit_link",
    )

    fields = (
        "availability_status",
        "date_of_change",
        "date_of_expected_future_change",
        "location",
        "travel_time",
        "notes",
        "edit_link",
    )

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class CurrentAssignedInline(admin.StackedInline):
    model = CurrentAssigned
    fields = (
        "date",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class CourseInline(admin.StackedInline):
    model = Course
    fields = (
        "training_type",
        "inperson_required",
        "governing_body",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class TrainingClassInline(admin.StackedInline):
    model = TrainingClass
    # fk_name = "employee"
    fields = (
        "instructor",
        "course",
        "test_score",
        "date",
        "location",
        # "document",
        "document_preview",
        "edit_link",
    )
    readonly_fields = (
        "document_preview",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class StudentInline(admin.StackedInline):
    model = Student
    fields = (
        "test_score",
        "training_class",
        # "document",
        "document_preview",
        "edit_link",
    )
    readonly_fields = (
        "document_preview",
        "training_class",
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class RateOfPayInline(admin.StackedInline):
    model = RateOfPay
    fields = (
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year",
        "date",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class FireInline(admin.StackedInline):
    model = Fire
    fields = (
        "fire_number",
        "incident_name",
        "incident_type",
        "reliability_leaving",
        "agency",
        "state",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class FireRunInline(admin.StackedInline):
    model = FireRun
    fields = (
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
        "edit_link",
    )
    readonly_fields = (
        "edit_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def edit_link(self, instance):
        if instance.pk:
            url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.pk])
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "edit")
        return "-"

    edit_link.short_description = ""


class EmployeesStateFilter(admin.SimpleListFilter):
    title = "Type"
    parameter_name = "type"

    def lookups(self, request, model_admin):
        types = Employees.objects.values("type").annotate(count=Count("type"))
        return [(employee_type["type"], f"{employee_type["type"]} ({employee_type["count"]})") for employee_type in types]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(type=self.value())
        return queryset


def crew_list_display(obj):
    if not obj.fire_crew:
        return "No crew assigned"
    return f"<b>{obj.fire_crew.name}</b>"

def get_employee_params_dict(employee, params):
    param_dict = {p.contacts_prop.id: p.value for p in getattr(employee, "parameters", [])}
    return {param: param_dict.get(param[0], "") for param in params}


@admin.register(Employees)
class EmployeesAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def get_model_perms(self, request):
        return {}

    def changelist_view(self, request, extra_context=None):
        return redirect(reverse("employees_table"))

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related(
            "emergency_contact_entries_as_employee",
            "mspa_entries",
            "identification_documents_entries",
            "dispatching_status_entries",
            "company_manifest_entries",
            "drug_test_entries",
            "nomex_checkout_entries",
            "nomex_checkin_entries",
            "employment_packet_entries",
            "IQC_card_entries",
            "interaction_entries",
            "task_book_entries",
            "availability_entries",
            "current_assigned_entries",
            "training_class_entries_as_instructor",
            "student_entries",
            "rate_of_pay_entries",
            "fire_run_entries",
        )

    def get_object(self, request, object_id, from_field=None):
        obj = super().get_object(request, object_id, from_field)
        if obj:
            full_name = " ".join(filter(None, [obj.first_name, obj.middle_name, obj.last_name]))
            full_info = ", ".join(filter(None, [full_name, obj.email, obj.job_title]))
            self.model._meta.verbose_name = full_info
        return obj

    inlines = [
        # EmployeesParametersInline,
        AvailabilityInline,
        TrainingClassInline,
        CurrentAssignedInline,
        DispatchingStatusInline,
        DrugTestInline,
        EmergencyContactInline,
        EmploymentPacketInline,
        FireRunInline,
        IdentificationDocumentsInline,
        InteractionInline,
        IQCCardInline,
        CompanyManifestInline,
        MSPAInline,
        NomexCheckInInline,
        NomexCheckOutInline,
        RateOfPayInline,
        StudentInline,
        TaskBookInline,
    ]

    list_per_page = 100
    search_fields = ("email", "id")

    @admin.display(description="Refresh from Exchange")
    def refresh_link_exc(self, obj):
        return format_html(
            '<a class="button" style="background: var(--button-bg);" href="/admin/update/contact/from/exchange/{}">Refresh</a>',
            obj.id
        )

    refresh_link_exc.short_description = "Refresh from Exchange"

    @admin.display(description="Email")
    def short_email(self, obj):
        if len(obj.email) > 36:
            return f"{obj.email[:36]}..."
        return obj.email

    short_email.short_description = "Email"

    list_display = (
        "short_email",
        "phone",
        "type",
        "first_name",
        "middle_name",
        "last_name",
        "job_title",
        "crew_list",
        "last_modified_name",
        "last_modified_time",
        "updated_at",
        "refresh_link_exc",
    )
    list_editable = (
        "type",
        "first_name",
        "middle_name",
        "last_name",
        "job_title",
    )
    ordering = ("-last_modified_time",)

    # fields = [
    #     "email",
    #     "refresh_link_exc",
    #     "contact_id",
    #     # "properties", -- удалить из системы
    #     "type",
    #     "last_modified_name",
    #     "last_modified_time",
    #     ("created_at", "updated_at"),
    #     "employees_parameters_view",
    # ]

    def crew_list(self, obj):
        if not obj.fire_crew or not obj.fire_crew.name:
            return "-"
        return obj.fire_crew.name

    crew_list.short_description = "Crew"

    # def employees_parameters_view(self, obj, request):
    #     base_url = reverse("employees_table_data")
    #     query_params = urlencode({"obj_id": obj.id})
    #     base_url_full = f"{base_url}?{query_params}"
    #     from company.services.EmployeesService import EmployeesService
    #     from core.models.FieldsSettings import Type
    #     type_param = Type.EMPLOYEES_AJAX.name
    #     all_params = EmployeesService.get_fields_for_employee_table(user=request.user, type_param=type_param)
    #     all_columns = ["-"] + all_params
    #     not_editable_fields = ["id", "-"]
    #
    #     html_content = render_to_string(
    #         "admin/employees_table/employees_table_for_insertion_to_admin.html",
    #         {
    #             "url": base_url_full,
    #             "columns": all_columns,
    #             "not_editable_fields": not_editable_fields,
    #         },
    #         request=request
    #     )
    #     return mark_safe(html_content)

    def employees_info_block_for_admin(self, obj, request):
        employee = Employees.objects.prefetch_related(
            Prefetch(
                "employees_parameters_entries",
                queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                to_attr="parameters"
            )
        ).get(id=obj.id)

        all_params = list(
            Contacts_Prop.objects.filter(visibility=True, param_mirror=False)
            .values_list("id", "property_name", "property_type").order_by("property_name")
        )

        print("all_params", all_params)

        data = get_employee_params_dict(employee, all_params)

        html_content = render_to_string(
            "admin/employees/employees_info_block.html",
            {
                "employee_id": employee.id,
                "data": data,
            },
            request=request
        )

        print("data", data)
        return mark_safe(html_content)

    # employees_parameters_view.short_description = "Employees Parameters"

    def get_fieldsets(self, request, obj=None):
        fieldsets = [
            (None, {
                "fields": (
                    ("fire_crew", "type", "refresh_link_exc",),
                    # "contact_id",
                    "document_preview",
                    "document",
                    (
                        # "created_at",
                        "updated_at",
                        "last_modified_name",
                        "last_modified_time",
                        "datetime_created",
                    ),
                ),
            }),
        ]

        if obj:
            # fieldsets.append((
            #     None, {
            #         "fields": (),
            #         "description": self.employees_parameters_view(obj, request)
            #     }
            # ))
            fieldsets.append((
                None, {
                    "fields": (),
                    "description": self.employees_info_block_for_admin(obj, request)
                }
            ))
        return fieldsets

    readonly_fields = (
        # "email",
        "document_preview",
        "refresh_link_exc",
        "contact_id",
        "last_modified_name",
        "last_modified_time",
        "datetime_created",
        "created_at",
        "updated_at",
        # "employees_parameters_view",
    )

    # list_filter = ("status_code", "email")
    list_filter = (EmployeesStateFilter,)

    class Media:
        css = {
            "all": (
                "core/custom_styles.css",
                "grappelli/css/admin_breadcrumbs.css",
                # "core/custom_inline.css",
                "admin/css/employee_params_form.css",
            )
        }
        js = (
            "grappelli/js/admin_breadcrumbs.js",
            "admin/js/employee_params_form.js",
        )
