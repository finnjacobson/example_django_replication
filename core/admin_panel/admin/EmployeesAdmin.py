from django.contrib import admin
from django.db.models import Count
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.html import format_html
from django.utils.http import urlencode

# from company.models.EmployeesParameters import Employees_Parameters
from django.utils import formats
from django.utils.safestring import mark_safe

from company.models.Employees import Employees, DispatchingStatus, MSPA, IdentificationDocuments, CompanyManifest, DrugTest, NomexCheckOut, NomexCheckIn, \
    EmploymentPacket, IQCCard, Interaction, TaskBook, Availability, CurrentAssigned, Course, TrainingClass, Student, RateOfPay, Fire, FireRun, EmergencyContact


# class EmployeesParametersInline(admin.TabularInline):  # admin.StackedInline
#     def has_add_permission(self, request, obj=None):
#         return False
#
#     def get_queryset(self, request):
#         qs = super().get_queryset(request)
#         return qs.exclude(contacts_prop__param_mirror=True)
#
#     model = Employees_Parameters
#     fields = (
#         "contacts_prop",
#         "value",
#     )
#     readonly_fields = (
#         "contacts_prop",
#         "value",
#     )
#     extra = 0
#     can_delete = False
#     ordering = ["-updated_at"]


class EmergencyContactInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = EmergencyContact
    fk_name = "employee"
    fields = (
        "updated_at_link",
        "type",
        "relation_to_you",
        "is_primary",
        "relationship",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class MSPAInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = MSPA
    fields = (
        "updated_at_link",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class IdentificationDocumentsInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = IdentificationDocuments
    fields = (
        "updated_at_link",
        "type",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "number",
        "endorsement",
        "restriction",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
        "issue_date",
        "expiration_date",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class DispatchingStatusInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = DispatchingStatus
    fields = (
        "updated_at_link",
        "date",
        "time_temporary",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "dispatch_call_status_temporary",
        "dispatch_category_temporary",
        "ETA",
        "ETA_temporary",
        "location",
    )
    readonly_fields = (
        "updated_at_link",
        "date",
        "notes",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class CompanyManifestInline(admin.TabularInline):  # Или admin.StackedInline, если предпочитаешь
    model = CompanyManifest
    fields = (
        "updated_at_link",
        "year",
        "date_temporary",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class DrugTestInline(admin.TabularInline):
    model = DrugTest
    fields = (
        "updated_at_link",
        "date",
        "val_temporary",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class NomexCheckOutInline(admin.TabularInline):
    model = NomexCheckOut
    fields = (
        "updated_at_link",
        "date",
        "pants_serial_number",
        "shirt_serial_number",
    )
    readonly_fields = (
        "updated_at_link",
        "date",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class NomexCheckInInline(admin.TabularInline):
    model = NomexCheckIn
    fields = (
        "updated_at_link",
        "date",
        "pants_serial_number",
        "shirt_serial_number",
    )
    readonly_fields = (
        "updated_at_link",
        "date",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class EmploymentPacketInline(admin.TabularInline):
    model = EmploymentPacket
    fields = (
        "updated_at_link",
        "packet_name",
        "date_sent",
        "date_signed",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
        "date_sent",
        "date_signed",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class IQCCardInline(admin.TabularInline):
    model = IQCCard
    fields = (
        "updated_at_link",
        "position",
        "pack_test",
        "picture",
        "date",
    )
    readonly_fields = (
        "updated_at_link",
        "date",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class InteractionInline(admin.TabularInline):
    model = Interaction
    fields = (
        "updated_at_link",
        "type_of_interaction",
        "date",
        "notes",
        "negative_interaction",
    )
    readonly_fields = (
        "updated_at_link",
        "date",
        "notes",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class TaskBookInline(admin.TabularInline):
    model = TaskBook
    fields = (
        "updated_at_link",
        "type_of_taskbook",
        "initiated_date",
        "completed_date",
        "updated_date",
        "final_evaluator",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class AvailabilityInline(admin.TabularInline):
    model = Availability
    fields = (
        "updated_at_link",
        "availability_status",
        "date_of_change",
        "date_of_expected_future_change",
        "notes",
    )
    readonly_fields = (
        "updated_at_link",
        # "availability_status",
        "date_of_change",
        # "date_of_expected_future_change",
        "notes",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class CurrentAssignedInline(admin.TabularInline):
    model = CurrentAssigned
    fields = (
        "updated_at_link",
        "date",
    )
    readonly_fields = (
        "updated_at_link",
        # "date",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class CourseInline(admin.TabularInline):
    model = Course
    fields = (
        "updated_at_link",
        "training_class_type",
        "inperson_required",
        "governing_body",
    )
    readonly_fields = (
        "updated_at_link",
        # "training_class_type",
        # "inperson_required",
        # "governing_body",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class TrainingClassInline(admin.TabularInline):
    model = TrainingClass
    # fk_name = "employee"
    fields = (
        "updated_at_link",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
    )
    readonly_fields = (
        "updated_at_link",
        "instructor",
        # "course",
        # "test_score",
        # "inperson_component",
        # "online_component",
        # "location",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class StudentInline(admin.TabularInline):
    model = Student
    fields = (
        "updated_at_link",
        "test_score",
        "training_class",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
        # "training_class",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class RateOfPayInline(admin.TabularInline):
    model = RateOfPay
    fields = (
        "updated_at_link",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
    )
    readonly_fields = (
        "updated_at_link",
        # "base_rate",
        # "bonus_rate",
        # "office_rate",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class FireInline(admin.TabularInline):
    model = Fire
    fields = (
        "updated_at_link",
        "fire_number",
        "incident_name",
        "incident_type",
        "reliability_leaving",
        "agency",
        "state",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class FireRunInline(admin.TabularInline):
    model = FireRun
    fields = (
        "updated_at_link",
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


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
            self.model._meta.verbose_name = obj.email
        return obj

    inlines = [
        EmergencyContactInline,
        MSPAInline,
        IdentificationDocumentsInline,
        DispatchingStatusInline,
        CompanyManifestInline,
        DrugTestInline,
        NomexCheckOutInline,
        NomexCheckInInline,
        EmploymentPacketInline,
        IQCCardInline,
        InteractionInline,
        TaskBookInline,
        AvailabilityInline,
        CurrentAssignedInline,
        TrainingClassInline,
        StudentInline,
        RateOfPayInline,
        FireRunInline,
        # EmployeesParametersInline,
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
        "type",
        "last_modified_name",
        "last_modified_time",
        "updated_at",
        "refresh_link_exc",
    )
    list_editable = (
        "type",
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

    def employees_parameters_view(self, obj, request):
        base_url = reverse("employees_table_data")
        query_params = urlencode({"obj_id": obj.id})
        base_url_full = f"{base_url}?{query_params}"
        url_columns = reverse("employees_table_columns")
        url_columns_full = f"{url_columns}?{query_params}"

        html_content = render_to_string(
            "admin/employees_table/employees_table_for_insertion_to_admin.html",
            {"url": base_url_full, "url_columns": url_columns_full},
            request=request
        )
        return mark_safe(html_content)

    # employees_parameters_view.short_description = "Employees Parameters"

    def get_fieldsets(self, request, obj=None):
        fieldsets = [
            (None, {
                "fields": (
                    ("type", "refresh_link_exc",),
                    # "contact_id",
                    # "properties", -- удалить из системы
                    (
                        # "created_at",
                        "updated_at",
                        "last_modified_name",
                        "last_modified_time",
                        "datetime_created",
                    ),
                )
            }),
        ]

        if obj:
            fieldsets.append((
                None, {
                    "fields": (),
                    "description": self.employees_parameters_view(obj, request)
                }
            ))

        return fieldsets

    readonly_fields = (
        # "email",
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

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"  # Заголовок колонки

    class Media:
        css = {
            "all": (
                "core/custom_styles.css",
                "grappelli/css/admin_breadcrumbs.css",
                # "core/custom_inline.css",
            )
        }
        js = ("grappelli/js/admin_breadcrumbs.js",)
