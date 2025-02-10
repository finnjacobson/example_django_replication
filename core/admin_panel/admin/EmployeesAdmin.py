from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.EmployeesParameters import Employees_Parameters
from django.utils import formats
from company.models.Employees import Employees, DispatchingStatus, MSPA, IdentificationDocuments, CompanyManifest, DrugTest, NomexCheckOut, NomexCheckIn, \
    EmploymentPacket, IQCCard, Interaction, TaskBook, Availability, CurrentAssigned, Course, TrainingClass, Student, RateOfPay, Fire, Crew, FireRun, DayOnFire, \
    CrewTimeReport, EmergencyContact


class EmployeesParametersInline(admin.TabularInline):  # admin.StackedInline
    def has_add_permission(self, request, obj=None):
        return False

    model = Employees_Parameters
    fields = (
        "employees_parameters",
        "value",
        "updated_at",
    )
    readonly_fields = (
        "employees_parameters",
        "value",
        "updated_at",
    )
    extra = 0
    can_delete = False
    ordering = ["-updated_at"]


class EmergencyContactInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = EmergencyContact
    fk_name = "employee"
    fields = (
        "updated_at_link",
        "modified_by",
        "type",
        "relation_to_you",
        "is_primary",
        "relationship",
        # "link_to_document",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class MSPAInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = MSPA
    fields = (
        "updated_at_link",
        "modified_by",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        # "link_to_document",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        # "MSPA_number",
        # "link_to_document",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class IdentificationDocumentsInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = IdentificationDocuments
    fields = (
        "updated_at_link",
        "modified_by",
        "type",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "number",
        # "link_to_document",
        "endorsement",
        "restriction",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "type",
        "issue_date",
        "expiration_date",
        # "number",
        # "link_to_document",
        # "endorsement",
        # "restriction",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class DispatchingStatusInline(admin.TabularInline):  # admin.StackedInline
    # def has_add_permission(self, request, obj=None):
    #     return False

    model = DispatchingStatus
    fields = (
        "updated_at_link",
        "modified_by",
        "date",
        "time_temporary",
        # "office_personnel",
        "notes",
        "positive_interaction",
        "dispatch_status",
        "dispatch_call_status_temporary",
        "dispatch_category_temporary",
        "ETA",
        "ETA_temporary",
        "location",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        "date",
        # "office_personnel",
        "notes",
        # "positive_interaction",
        # "dispatch_status",
        # "ETA",
        # "location",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class CompanyManifestInline(admin.TabularInline):  # Или admin.StackedInline, если предпочитаешь
    model = CompanyManifest
    fields = (
        "updated_at_link",
        "modified_by",
        # "employee",
        "year",
        "date_temporary",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "employee",
        # "year",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class DrugTestInline(admin.TabularInline):
    model = DrugTest
    fields = (
        "updated_at_link",
        "modified_by",
        "date",
        "val_temporary",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "date",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class NomexCheckOutInline(admin.TabularInline):
    model = NomexCheckOut
    fields = (
        "updated_at_link",
        "modified_by",
        "date",
        "pants_serial_number",
        "shirt_serial_number",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        "date",
        # "pants_serial_number",
        # "shirt_serial_number",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class NomexCheckInInline(admin.TabularInline):
    model = NomexCheckIn
    fields = (
        "updated_at_link",
        "modified_by",
        # "date",
        "pants_serial_number",
        "shirt_serial_number",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "date",
        # "pants_serial_number",
        # "shirt_serial_number",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class EmploymentPacketInline(admin.TabularInline):
    model = EmploymentPacket
    fields = (
        "updated_at_link",
        "modified_by",
        "packet_name",
        "date_sent",
        "date_signed",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "packet_name",
        "date_sent",
        "date_signed",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class IQCCardInline(admin.TabularInline):
    model = IQCCard
    fields = (
        "updated_at_link",
        "modified_by",
        "position",
        "pack_test",
        "picture",
        "date",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "position",
        # "pack_test",
        # "picture",
        "date",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class InteractionInline(admin.TabularInline):
    model = Interaction
    fields = (
        "updated_at_link",
        "modified_by",
        "type_of_interaction",
        "date",
        # "office_personnel",
        "notes",
        "positive_interaction",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "type_of_interaction",
        "date",
        # "office_personnel",
        "notes",
        "positive_interaction",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class TaskBookInline(admin.TabularInline):
    model = TaskBook
    fields = (
        "updated_at_link",
        "modified_by",
        "type_of_taskbook",
        "initiated_date",
        "completed_date",
        "updated_date",
        "final_evaluator",
        # "link_to_document",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "type_of_taskbook",
        # "initiated_date",
        # "completed_date",
        # "final_evaluator",
        # "link_to_document",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class AvailabilityInline(admin.TabularInline):
    model = Availability
    fields = (
        "updated_at_link",
        "modified_by",
        "availability_status",
        "date_of_change",
        "date_of_expected_future_change",
        # "office_personnel",
        "notes",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "availability_status",
        "date_of_change",
        # "date_of_expected_future_change",
        # "office_personnel",
        "notes",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class CurrentAssignedInline(admin.TabularInline):
    model = CurrentAssigned
    fields = (
        "updated_at_link",
        "modified_by",
        "date",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "date",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class CourseInline(admin.TabularInline):
    model = Course
    fields = (
        "updated_at_link",
        "modified_by",
        "training_class_type",
        "inperson_required",
        "governing_body",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "training_class_type",
        # "inperson_required",
        # "governing_body",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class TrainingClassInline(admin.TabularInline):
    model = TrainingClass
    fk_name = "employee"
    fields = (
        "updated_at_link",
        "modified_by",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        "instructor",
        # "course",
        # "test_score",
        # "inperson_component",
        # "online_component",
        # "location",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class StudentInline(admin.TabularInline):
    model = Student
    fields = (
        "updated_at_link",
        "test_score",
        "training_class",
        "link_to_document",
        "modified_by",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "training_class",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class RateOfPayInline(admin.TabularInline):
    model = RateOfPay
    fields = (
        "updated_at_link",
        "modified_by",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "base_rate",
        # "bonus_rate",
        # "office_rate",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class FireInline(admin.TabularInline):
    model = Fire
    fields = (
        "updated_at_link",
        "modified_by",
        "fire_number",
        "incident_name",
        "incident_type",
        "agency",
        "state",
        "month_year",
        "hotline_shifts",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "fire_number",
        # "incident_name",
        # "incident_type",
        # "agency",
        # "state",
        # "month_year",
        # "hotline_shifts",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


# class CrewInline(admin.TabularInline):
#     model = Crew
#     fk_name = "crew_boss"
#     fields = (
#         "updated_at_link",
#         "crew_boss",
#         "fire",
#         "c_number",
#         "contract",
#         "modified_by",
#         # "is_primary",
#     )
#     readonly_fields = (
#         "updated_at_link",
#         "modified_by",
#         # "fire",
#         # "c_number",
#         # "contract",
#         # "crew_boss",
#         # "is_primary",
#     )
#     extra = 0
#     can_delete = True
#     ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class FireRunInline(admin.TabularInline):
    model = FireRun
    fields = (
        "updated_at_link",
        "modified_by",
        "crew",
        "job_title",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "crew",
        # "job_title",
        # "CRWB_potential",
        # "rating",
        # "ranking",
        # "professionalism_rating",
        # "attitude_rating",
        # "sawyer_rating",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class DayOnFireInline(admin.TabularInline):
    model = DayOnFire
    fields = (
        "updated_at_link",
        "modified_by",
        "fire_run",
        "job_title",
        "date",
        "clockin1",
        "clockout1",
        "clockin2",
        "clockout2",
        "hours_per_day",
        "CTR_picture",
        "reliability_leaving",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "fire_run",
        # "job_title",
        # "date",
        # "clockin1",
        # "clockout1",
        # "clockin2",
        # "clockout2",
        # "hours_per_day",
        # "CTR_picture",
        # "reliability_leaving",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


class CrewTimeReportInline(admin.TabularInline):
    model = CrewTimeReport
    fields = (
        "updated_at_link",
        "modified_by",
        "fire_run",
        "employee",
        # "link_to_document",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        # "fire_run",
        # "employee",
        # "link_to_document",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


@admin.register(Employees)
class EmployeesAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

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
        # CrewInline,
        FireRunInline,
        CrewTimeReportInline,
        EmployeesParametersInline,
    ]

    list_per_page = 100
    search_fields = ("id", "email", "last_modified_name", "contact_id")

    def refresh_link_exc(self, obj):
        return format_html(
            '<a class="button" style="background: var(--button-bg);" href="/admin/update/contact/from/exchange/{}">Refresh</a>',
            obj.id
        )

    refresh_link_exc.short_description = "Refresh from Exchange"

    def short_email(self, obj):
        if len(obj.email) > 36:
            return f"{obj.email[:36]}..."
        return obj.email

    short_email.short_description = "Email"

    list_display = (
        "short_email",
        "last_modified_name",
        "last_modified_time",
        "updated_at",
        "refresh_link_exc",
    )
    ordering = ("-last_modified_time",)

    fields = [
        "email",
        "refresh_link_exc",
        "contact_id",
        # "properties", -- удалить из системы
        "last_modified_name",
        "last_modified_time",
        ("created_at", "updated_at"),
    ]
    readonly_fields = (
        "email",
        "refresh_link_exc",
        "contact_id",
        "last_modified_name",
        "last_modified_time",
        "created_at",
        "updated_at"
    )

    # list_filter = ("status_code", "email")
    # list_filter = ("status_code",)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"  # Заголовок колонки

    # class Media:
    #     css = {
    #         "all": ("core/custom_inline.css",)
    #     }
    #     js = ("core/custom_inline.js",)
