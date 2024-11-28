from django.contrib import admin
from dbfightfire.models import Exchange_Sent_Parameters_Logs
from django.utils import formats

@admin.register(Exchange_Sent_Parameters_Logs)
class ExchangeSentParametersLogsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    search_fields = ('id', 'email')
    list_display = (
        'id',
        'email',
        'body',
        'status_code',
        'updated_at'
    )
    list_filter = ()
    ordering = ('-id',)

    fields = [
        'body',
        'status_code',
        ('created_at', 'updated_at')
    ]
    readonly_fields = ('email', 'created_at', 'updated_at',)

    # list_filter = ('status_code', 'email')
    list_filter = ('status_code',)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = 'Updated At'  # Заголовок колонки

# Register your models here.
# admin.site.register(Exchange_Sent_Parameters_Logs, ExchangeSentParametersLogsAdmin)