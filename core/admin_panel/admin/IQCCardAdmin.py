from django.contrib import admin
from exchange.models.Contacts import IQCCard

@admin.register(IQCCard)
class IQCCardAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("contact__email", "position", "pack_test", "picture", "date")
    list_display = (
        "id",
        "contact",
        "position",
        "pack_test",
        "picture",
        "date",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    fields = [
        "contact",
        "position",
        "pack_test",
        "picture",
        "date",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "contact",
        # "position",
        # "pack_test",
        # "picture",
        # "date",
        # "is_primary",
    )

    list_filter = ("date",)
