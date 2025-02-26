from django.contrib import admin
from django.utils.html import format_html

from company.models.Employees import ContactsExchange
from company.models.EmployeesParameters import Employees_Parameters
from django.utils import formats


class EmployeesParametersInline(admin.TabularInline):  # admin.StackedInline
    def has_add_permission(self, request, obj=None):
        return False

    model = Employees_Parameters
    fields = (
        "contacts_prop",
        "value",
        "updated_at",
    )
    readonly_fields = (
        "contacts_prop",
        "value",
        "updated_at",
    )
    extra = 0
    can_delete = False
    ordering = ["-updated_at"]

@admin.register(ContactsExchange)
class ContactsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    inlines = [
        EmployeesParametersInline,
    ]

    list_per_page = 100
    search_fields = ("id", "email", "last_modified_name", "contact_id")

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
        "last_modified_name",
        "last_modified_time",
        "datetime_created",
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
        ("datetime_created", "last_modified_time"),
        ("created_at", "updated_at"),
    ]
    readonly_fields = (
        "email",
        "refresh_link_exc",
        "contact_id",
        "last_modified_name",
        "last_modified_time",
        "datetime_created",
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
