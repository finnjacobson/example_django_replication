from django.contrib import admin
from exchange.models import Contacts_Parameters
from django.utils import formats
from exchange.models.Contacts import Contacts

class ContactsParametersInline(admin.TabularInline):  #admin.StackedInline
    def has_add_permission(self, request, obj=None):
        return False

    model = Contacts_Parameters
    fields = (
        "name",
        "value",
        "updated_at",
    )
    readonly_fields = (
        "name",
        "value",
        "updated_at",
    )
    extra = 0
    can_delete = False
    ordering = ["name"]

@admin.register(Contacts)
class ContactsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    inlines = [ContactsParametersInline]

    list_per_page = 500
    search_fields = ("id", "email", "last_modified_name")
    list_display = (
        "email",
        "last_modified_name",
        "last_modified_time",
        "updated_at",
    )
    ordering = ("-last_modified_time",)

    fields = [
        "email",
        "contact_id",
        # "properties", -- удалить из системы
        "last_modified_name",
        "last_modified_time",
        ("created_at", "updated_at")
    ]
    readonly_fields = (
        "email",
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
