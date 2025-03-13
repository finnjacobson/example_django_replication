from django.contrib import admin
from django.db.models import Prefetch
from django.utils.html import format_html
from django.utils.text import slugify

from company.models.Employees import ContactsExchange
from company.models.EmployeesParameters import Employees_Parameters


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
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.prefetch_related(
            Prefetch(
                "employees_parameters_entries",
                queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                to_attr="cached_parameters"
            )
        )

    def get_dynamic_fields(self):
        """Создает динамические методы для параметров."""
        param_names = Employees_Parameters.objects.select_related("contacts_prop").values_list(
            "contacts_prop__property_name", flat=True
        ).distinct()

        dynamic_fields = []
        for param_name in param_names:
            field_name = f"param_{slugify(param_name).replace('-', '_')}"

            if hasattr(self.__class__, field_name):
                dynamic_fields.append(field_name)
                continue

            def make_func(param_name):
                def _func(self, obj):
                    for param in getattr(obj, "cached_parameters", []):
                        if param.contacts_prop.property_name == param_name:
                            return param.value
                    return ""

                _func.short_description = param_name
                return _func

            method = make_func(param_name)
            method.short_description = param_name  # Название столбца в админке

            setattr(self.__class__, field_name, method)
            dynamic_fields.append(field_name)

        return dynamic_fields

    def get_list_display(self, request):
        """Формирует list_display, добавляя динамические поля."""
        base_fields = (
            "phone",
            "first_name",
            "middle_name",
            "last_name",
            "job_title",
            "last_modified_name",
            "last_modified_time",
            "datetime_created",
            "updated_at",
        )
        return list(base_fields) + self.get_dynamic_fields()

    def changelist_view(self, request, extra_context=None):
        """Обновляет `list_display` перед рендерингом списка записей."""
        self.list_display = self.get_list_display(request)
        return super().changelist_view(request, extra_context)

    # list_filter = ("status_code", "email")
    # list_filter = ("status_code",)
    # class Media:
    #     css = {
    #         "all": ("core/custom_inline.css",)
    #     }
    #     js = ("core/custom_inline.js",)
