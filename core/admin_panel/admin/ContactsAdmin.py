from django.contrib import admin
from django.utils.text import slugify
from django.db.models import Prefetch
# from django.db.models import OuterRef, Subquery, CharField, Prefetch

from company.models.Employees import ContactsExchange
from company.models.EmployeesParameters import Employees_Parameters
from exchange.models import Contacts_Prop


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
    ordering = ("-updated_at",)

@admin.register(ContactsExchange)
class ContactsAdmin(admin.ModelAdmin):
    def has_delete_permission(self, request, obj=None):
        return False

    search_fields = ("id", "email", "contact_id", "test")
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related(
            Prefetch(
                "employees_parameters_entries",
                queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                to_attr="cached_parameters"
            )
        )
        # Это для сортировки
        # qs = ContactsExchange.objects.prefetch_related(
        #     Prefetch(
        #         "employees_parameters_entries",
        #         queryset=Employees_Parameters.objects.select_related("contacts_prop"),
        #         to_attr="cached_parameters"
        #     )
        # )
        # param_names = Contacts_Prop.objects.filter(
        #     visibility=True, param_mirror=False
        # ).values_list("property_name", flat=True)
        #
        # annotations = {}
        # for param_name in param_names:
        #     field_alias = f"cached_{slugify(param_name).replace('-', '_')}"
        #     subquery = Employees_Parameters.objects.filter(
        #         employee=OuterRef("pk"),
        #         contacts_prop__property_name=param_name
        #     ).values("value")[:1]
        #
        #     annotations[field_alias] = Subquery(subquery, output_field=CharField())
        #
        # qs = qs.annotate(**annotations)
        #
        # return qs.annotate(**annotations)

    def get_dynamic_fields(self):
        param_names = Contacts_Prop.objects.filter(
            visibility=True, param_mirror=False
        ).values_list("property_name", flat=True)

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
                    return "-"

                _func.short_description = param_name
                # Для сортировки
                # _func.admin_order_field = f"cached_{slugify(param_name).replace('-', '_')}"
                return _func

            setattr(self.__class__, field_name, make_func(param_name))
            dynamic_fields.append(field_name)

        return dynamic_fields


    def get_list_display(self, request):
        """Формирует list_display, добавляя динамические поля с сортировкой."""
        base_fields = (
            "email",
            "contact_id",
            "phone",
            "first_name",
            "middle_name",
            "last_name",
            "job_title",
            "last_modified_name",
            "last_modified_time",
            "datetime_created",
            "updated_at",
            "test",
        )
        return list(base_fields) + self.get_dynamic_fields()
        # Для сортировки
        # return list(base_fields) + list(self.get_dynamic_fields())

    def changelist_view(self, request, extra_context=None):
        """Обновляет list_display перед рендерингом списка записей."""
        self.list_display = self.get_list_display(request)
        return super().changelist_view(request, extra_context)


    # inlines = (
    #     EmployeesParametersInline,
    # )

    # list_filter = ("status_code", "email")
    # list_filter = ("status_code",)
    # class Media:
    #     css = {
    #         "all": ("core/custom_inline.css",)
    #     }
    #     js = ("core/custom_inline.js",)
