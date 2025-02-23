from django.contrib import admin
from django.utils.html import format_html

from privser.models import Contacts as ContactsPrivser, Contacts_Parameters
from django.utils import formats

class ContactsParametersInline(admin.TabularInline):  #admin.StackedInline
    def has_add_permission(self, request, obj=None):
        return False

    def custom_fields_name_and_privser_name(self, obj):
        return format_html("{}<br/>({})", obj.custom_fields_privser_name, obj.name)
    custom_fields_name_and_privser_name.short_description = "Name"

    model = Contacts_Parameters
    fields = (
        # "name",
        # "custom_fields_privser_name",
        "custom_fields_name_and_privser_name",
        "value",
        "updated_at",
    )
    readonly_fields = (
        # "name",
        # "custom_fields_privser_name",
        "custom_fields_name_and_privser_name",
        "value",
        "updated_at",
    )
    extra = 0
    can_delete = False
    ordering = ["name"]

@admin.register(ContactsPrivser)
class ContactsPrivserAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    # def execute_link(self, obj):
    #     return format_html(
    #         '<a class="button" style="background: var(--delete-button-bg);" href="/create/request/to/privser/{}">Create</a>',
    #         obj.id
    #     )
    # execute_link.short_description = "Create"

    inlines = [ContactsParametersInline]

    list_per_page = 100
    search_fields = ("id", "email", "contact_id")

    def refresh_link_privser(self, obj):
        return format_html(
            '<a class="button" style="background: var(--button-bg);" href="/admin/update/contact/from/privser/{}">Refresh</a>',
            obj.id
        )
    refresh_link_privser.short_description = "Refresh from Privser"

    @admin.display(description="Email")
    def short_email(self, obj):
        if len(obj.email) > 36:
            return f"{obj.email[:36]}..."
        return obj.email
    short_email.short_description = "Email"

    list_display = (
        "short_email",
        # "changed_properties",
        "last_activity",
        "date_updated",
        # "status_code",
        "updated_at",
        "refresh_link_privser",
        # "execute_link"
    )
    ordering = ("-updated_at",)

    # list_editable = ("status_code",)

    fields = [
        # "email",
        "contact_id",
        "refresh_link_privser",
        # "changed_properties",
        # "properties", -- удалить из системы
        "last_activity",
        "date_updated",
        # "status_code",
        ("created_at", "updated_at")
    ]
    readonly_fields = (
        "email",
        "refresh_link_privser",
        "contact_id",
        "last_activity",
        "date_updated",
        "created_at",
        "updated_at"
    )

    # list_filter = ("status_code", "email")
    # list_filter = ("status_code",)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"  # Заголовок колонки
