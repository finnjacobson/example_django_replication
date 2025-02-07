from django.contrib import admin
from exchange.models.Contacts import EmploymentPacket

@admin.register(EmploymentPacket)
class EmploymentPacketAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("contact__email", "packet_name", "date_sent", "date_signed")
    list_display = (
        "id",
        "contact",
        "packet_name",
        "date_sent",
        "date_signed",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date_sent",)

    fields = [
        "contact",
        "packet_name",
        "date_sent",
        "date_signed",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "contact",
        # "packet_name",
        # "date_sent",
        # "date_signed",
        # "link_to_document",
        # "is_primary",
    )

    list_filter = ()
