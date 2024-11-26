from django.contrib import admin
from dbfightfire.models import Contacts_EWS
from django.utils import formats

@admin.register(Contacts_EWS)
class ContactsEWSAdmin(admin.ModelAdmin):
    search_fields = ('email', 'last_modified_name')
    list_display = (
        'email',
        'changed_properties',
        'last_modified_name',
        'last_modified_time',
        'status_code',
        'updated_at'
    )
    ordering = ('-last_modified_time',)

    list_editable = ('status_code',)

    fields = [
        # 'email',
        'contact_id',
        'changed_properties',
        'properties',
        'last_modified_name',
        'last_modified_time',
        'status_code',
        ('created_at', 'updated_at')
    ]
    readonly_fields = (
        'email',
        'contact_id',
        'last_modified_name',
        'last_modified_time',
        'created_at',
        'updated_at'
    )

    # list_filter = ('status_code', 'email')
    list_filter = ('status_code',)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = 'Updated At'  # Заголовок колонки