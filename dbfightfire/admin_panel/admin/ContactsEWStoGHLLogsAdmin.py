from django.contrib import admin
from dbfightfire.models import Contacts_EWS_to_GHL_Logs
from django.utils import formats

@admin.register(Contacts_EWS_to_GHL_Logs)
class ContactsEWStoGHLLogsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    verbose_name = 'Custom Model Name'
    verbose_name_plural = 'Custom Models Name'

    search_fields = ('contacts_ews__email',)
    list_display = (
        'contacts_ews',
        'changed_properties',
        'body',
        'errors',
        'status_code',
        'updated_at',
    )
    ordering = ('-updated_at',)

    fields = [
        'contacts_ews',
        'changed_properties',
        'body',
        'errors',
        'status_code',
        ('created_at', 'updated_at')
    ]
    readonly_fields = (
        'contacts_ews',
        'changed_properties',
        'errors',
        'created_at',
        'updated_at',
    )

    list_filter = ('status_code',)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = 'Updated At'