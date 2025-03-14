import traceback
from datetime import datetime
from urllib.parse import urlencode

from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.html import format_html
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Prefetch, OuterRef, Subquery, Q, Case, When,  CharField

from company.models import Employees_Parameters, Employees
from company.services.EmployeesService import EmployeesService
from exchange.models import Contacts_Prop
from exchange.services.ExchangeApiService import ExchangeApiService


class EmployeesTableView(View):
    def get(self, request, *args, **kwargs):
        query_string = urlencode(request.GET)
        url = reverse("employees_table_data")
        url_columns = reverse("employees_table_columns")
        url_for_fields = reverse("employees_table_filter_fields")

        title = "Employees"
        if request.GET.get("manifested_in_2024", None) is not None:
            title = "Only Contacts that manifested in 2024"
        if request.GET.get("manifested_in_2025", None) is not None:
            title = "Only Contacts that manifested in 2025"
        if request.GET.get("updated_in_2025", None) is not None:
            title = "Contacts that are refreshed in 2025"
        if request.GET.get("last_login_ld_12m", None) is not None:
            title = "Contacts that have a LD last login in the last 12 months"

        if query_string:
            url = f"{url}?{query_string}"
            url_columns = f"{url_columns}?{query_string}"

        return render(
            request,
            "admin/employees_table/employees_table_all_page.html",
            {
                "url": url,
                "url_columns": url_columns,
                "url_for_fields": url_for_fields,
                "title": title
            }
        )


class EmployeesTableColumnsView(View):
    def dispatch(self, request, *args, **kwargs):
        obj_id = request.GET.get("obj_id", None)
        try:
            if obj_id:
                main_columns = []
            else:
                main_columns = ["email"]
            response = {
                "data": main_columns + EmployeesService.get_available_params_for_employee(user = request.user, get_list=True),
                "not_editable_fields": ["id", "email"],
            }
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class EmployeesTableData(View):
    def dispatch(self, request, *args, **kwargs):
        obj_id = request.GET.get("obj_id", None)
        manifested_in_2024 = request.GET.get("manifested_in_2024", None)
        manifested_in_2025 = request.GET.get("manifested_in_2025", None)
        updated_in_2025 = request.GET.get("updated_in_2025", None)
        last_login_ld_12m = request.GET.get("last_login_ld_12m", None)
        try:
            draw = int(request.POST.get("draw", 1))
            start = int(request.POST.get("start", 0))  # Сдвиг для пагинации
            length = int(request.POST.get("length", 10))  # Кол-во записей на странице
            # search_value = request.POST.get("search[value]", "").strip()
            order_column_index = int(request.POST.get("order[0][column]", 0))
            order_dir = request.POST.get("order[0][dir]", None)

            all_params = EmployeesService.get_available_params_for_employee(user = request.user, get_list=True)

            if obj_id:
                employees_qs = [Employees.objects.prefetch_related(
                    Prefetch(
                        "employees_parameters_entries",
                        queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                        to_attr="parameters"
                    )
                ).get(id=obj_id)]
                total_records = 1
                filtered_records = 1
            else:
                if order_column_index is not None and order_dir is not None and order_column_index != 0:
                    all_columns = ["email"] + all_params
                    order_column_name = all_columns[order_column_index]

                    # sorted_param_subquery = Employees_Parameters.objects.filter(
                    #     employee=OuterRef("pk"),
                    #     contacts_prop__property_name=order_column_name  # Динамический выбор параметра
                    # ).order_by("-value").values("value")[:1]  # Сортируем и берём 1 значение
                    # employees_qs = Employees.objects.annotate(
                    #     sorted_param=Subquery(sorted_param_subquery)  # Аннотируем поле для сортировки
                    # ).order_by("-sorted_param" if order_dir == "desc" else "sorted_param").prefetch_related(
                    #     Prefetch(
                    #         "employees_parameters_entries",
                    #         queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                    #         to_attr="parameters"
                    #     )
                    # )
                    # так будет быстрее, чем вариант выше

                    # Это хороший и рабочий вариант. Но ниже мы сделали под value_date
                    # employees_qs = Employees.objects.annotate(
                    #     sorted_param=Subquery(
                    #         Employees_Parameters.objects.filter(
                    #             employee=OuterRef("pk"),
                    #             contacts_prop__property_name=order_column_name
                    #         ).values("value")[:1]
                    #     )
                    # ).prefetch_related(
                    #     Prefetch(
                    #         "employees_parameters_entries",
                    #         queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                    #         to_attr="parameters"
                    #     )
                    # ).order_by("-sorted_param" if order_dir == "desc" else "sorted_param")

                    # Получаем тип параметра напрямую
                    param_type_subquery = Contacts_Prop.objects.filter(
                        property_name=order_column_name
                    ).values("property_type")[:1]

                    # Подзапрос для получения значения
                    value_subquery = Employees_Parameters.objects.filter(
                        employee=OuterRef("pk"),
                        contacts_prop__property_name=order_column_name
                    ).values("value")[:1]

                    # Подзапрос для получения даты
                    value_date_subquery = Employees_Parameters.objects.filter(
                        employee=OuterRef("pk"),
                        contacts_prop__property_name=order_column_name
                    ).values("value_date")[:1]

                    # Выбираем, по чему сортировать — по строке или по дате
                    employees_qs = Employees.objects.annotate(
                        param_type=Subquery(param_type_subquery),
                        sorted_param=Case(
                            When(param_type="SystemTime", then=Subquery(value_date_subquery)),
                            default=Subquery(value_subquery),
                            output_field=CharField()  # для строк, можно заменить на DateField для дат, если надо
                        )
                    ).prefetch_related(
                        Prefetch(
                            "employees_parameters_entries",
                            queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                            to_attr="parameters"
                        )
                    ).order_by("-sorted_param" if order_dir == "desc" else "sorted_param")
                elif order_column_index is not None and order_dir is not None and order_column_index == 0:
                    employees_qs = Employees.objects.prefetch_related(
                        Prefetch(
                            "employees_parameters_entries",
                            queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                            to_attr="parameters"
                        )
                    )
                    if order_dir == "desc":
                        employees_qs = employees_qs.order_by("-email")
                    else:
                        employees_qs = employees_qs.order_by("email")
                else:
                    employees_qs = Employees.objects.prefetch_related(
                        Prefetch(
                            "employees_parameters_entries",
                            queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                            to_attr="parameters"
                        )
                    ).order_by("-updated_at")


                column_filters = {}
                for i in range(len(request.POST)):
                    column_name_key = f"columns[{i}][search][value]"
                    if column_name_key in request.POST and request.POST[column_name_key].strip():
                        column_filters[i] = request.POST[column_name_key].strip()

                if column_filters:
                    search_filters = Q()
                    all_columns = ["email"] + all_params  # Поля из DataTables

                    for col_index, filter_value in column_filters.items():
                        if col_index < len(all_columns):  # Проверка, что индекс в пределах списка
                            column_name = all_columns[col_index]

                            if column_name in ["email", "first_name", "middle_name", "last_name", "phone", "job_title"]:
                                # Фильтрация по основным полям Employees
                                search_filters &= Q(**{f"{column_name}__icontains": filter_value})
                            else:
                                # Фильтрация по параметрам в employees_parameters_entries
                                search_filters &= Q(
                                    employees_parameters_entries__contacts_prop__property_name=column_name,
                                    employees_parameters_entries__value__icontains=filter_value
                                )

                    employees_qs = employees_qs.filter(search_filters).distinct()

                # if search_value:
                #     # employees_qs = employees_qs.filter(email__icontains=search_value) # только для поиска по емеилу
                #     # это новый код для поиска по всем параметрам
                #     search_filters = Q(email__icontains=search_value)
                #     search_filters |= Q(employees_parameters_entries__value__icontains=search_value)
                #     employees_qs = employees_qs.filter(search_filters).distinct()

                if manifested_in_2024 is not None:
                    search_filters = Q(company_manifest_entries__year="2024")
                    employees_qs = employees_qs.filter(search_filters).distinct()

                if manifested_in_2025 is not None:
                    search_filters = Q(company_manifest_entries__year="2025")
                    employees_qs = employees_qs.filter(search_filters).distinct()

                if updated_in_2025 is not None:
                    search_filters = Q(updated_at__gte=datetime(2025, 1, 1), updated_at__lt=datetime(2026, 1, 1))
                    # search_filters = Q(last_modified_time__gte=datetime(2025, 1, 1), last_modified_time__lt=datetime(2026, 1, 1))
                    employees_qs = employees_qs.filter(search_filters).distinct()

                if last_login_ld_12m is not None:
                    search_filters = Q(
                        employees_parameters_entries__value__gte="2025-01-01",
                        employees_parameters_entries__value__lt="2026-01-01",
                        employees_parameters_entries__contacts_prop_id=73
                    )
                    employees_qs = employees_qs.filter(search_filters).distinct()

                total_records = Employees.objects.count()
                filtered_records = employees_qs.count()
                employees_qs = employees_qs[start:start + length]

            data = []
            for employee in employees_qs:
                url_edit = reverse("admin:%s_%s_change" % (Employees._meta.app_label, Employees._meta.model_name), args=[employee.id])
                link_edit = format_html("<a href='{}'>{}</a>", url_edit, employee.email)
                row = {
                    "id": employee.id,
                    "email": link_edit,
                }

                if obj_id:
                    del row["email"]
                param_dict = {p.contacts_prop.property_name: p.value for p in employee.parameters}
                for param in all_params:
                    row[param] = param_dict.get(param, "")

                data.append(row)

            response = {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": filtered_records,
                "data": data,
                "not_editable_fields": ["id", "email"]
            }

            return JsonResponse(response)

        except Exception as e:
            # print(str(e))
            print(traceback.format_exc())
            return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt  # Отключает CSRF для тестов (можно передавать CSRF-токен в `POST`)
def update_employee_parameter(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)

    employee_id = request.POST.get("id")
    param_name = request.POST.get("param_name")
    param_value = request.POST.get("param_value")

    try:
        contacts_prop_obj = Contacts_Prop.objects.get(property_name=param_name)
        # param, created = Employees_Parameters.objects.get_or_create(
        #     employee_id=employee_id,
        #     contacts_prop=contacts_prop_obj,
        #     # contacts_prop__property_name=param_name,
        #     defaults={
        #         # "contacts_prop__property_name": param_name,
        #         "contacts_prop": contacts_prop_obj,
        #         "value": param_value
        #     }
        # )
        #
        # if not created:
        #     param.value = param_value
        #     param.save()

        employee = Employees.objects.get(id=employee_id)
        # employee.last_modified_time = datetime.now().astimezone()
        employee.last_modified_name = request.user.username
        employee.save()


        # Конеченное место для сохранения и отправления в Exchange, но я уже устал и надо "быстро и срочно"
        employees_service = EmployeesService()
        employees_service.set_contact(employee_obj=employee)
        employees_service.set_contact_parameters(contacts_prop_obj, param_value)
        employees_service.do_update_or_create_contact_parameters(modified_by=request.user.username)
        changed_parameters = employees_service.get_all_changed_parameters_obj()

        # отправка в Exchange
        ExchangeApiService.update_exc_contact_by_id_with_data(contact_exc_id=employee.contact_id, data={param_name: param_value})

        # print("changed_parameters", changed_parameters)
        if changed_parameters and len(changed_parameters) > 0:
            from synchronization.services.SyncInstantService import SyncInstantService
            SyncInstantService.handle_changed_properties_exchange(employee_obj=employee, changed_properties_exchange=changed_parameters)

        created = False
        return JsonResponse({"status": "success", "message": "Параметр обновлен!" if not created else "Параметр создан!"})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})

class EmployeesFilterFieldsView(View):
    def get(self, request, *args, **kwargs):
        # Получаем список доступных полей
        fields = [""] + list(Contacts_Prop.objects.filter(property_type="SystemTime", visibility=True, param_mirror=False).values_list("property_name", flat=True))
        return JsonResponse({"fields": fields})