import traceback
from datetime import datetime
from urllib.parse import urlencode

from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.html import format_html
from django.utils.timezone import make_aware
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
                main_columns = ["-"]
            response = {
                "data": main_columns + EmployeesService.get_available_params_for_employee(user = request.user, get_list=True) + ["updated_at"],
                "not_editable_fields": ["id", "-", "updated_at"],
            }
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class EmployeesTableData(View):
    def dispatch(self, request, *args, **kwargs):
        obj_id = request.GET.get("obj_id", None)
        try:
            draw = int(request.POST.get("draw", 1))
            start = int(request.POST.get("start", 0))  # Сдвиг для пагинации
            length = int(request.POST.get("length", 10))  # Кол-во записей на странице
            # search_value = request.POST.get("search[value]", "").strip()
            order_column_index = int(request.POST.get("order[0][column]", 0))
            order_dir = request.POST.get("order[0][dir]", None)
            filter_field = request.GET.get("filter_field", None)
            filter_from = request.GET.get("filter_from", None)
            filter_to = request.GET.get("filter_to", None)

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
                    all_columns = ["id"] + all_params + ["updated_at"]
                    order_column_name = all_columns[order_column_index]
                    print("order_column_index", order_column_index)
                    print("order_column_name", order_column_name)
                    print("order_dir", order_dir)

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

                    # Какашка, только для поля updated_at для ордеринга
                    if order_column_name == "updated_at":
                        if order_dir == "desc":
                            employees_qs = employees_qs.order_by("updated_at")
                        else:
                            employees_qs = employees_qs.order_by("-updated_at")
                elif order_column_index is not None and order_dir is not None and order_column_index == 0:
                    print("order_by", "id")
                    print("order_dir", order_dir)
                    employees_qs = Employees.objects.prefetch_related(
                        Prefetch(
                            "employees_parameters_entries",
                            queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                            to_attr="parameters"
                        )
                    )
                    if order_dir == "desc":
                        employees_qs = employees_qs.order_by("-updated_at")
                        # employees_qs = employees_qs.order_by("-id")
                    else:
                        employees_qs = employees_qs.order_by("-updated_at")
                        # employees_qs = employees_qs.order_by("id")
                else:
                    print("order_by", "-updated_at")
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
                    all_columns = ["id"] + all_params + ["updated_at"]  # Поля из DataTables

                    for col_index, filter_value in column_filters.items():
                        if col_index < len(all_columns):  # Проверка, что индекс в пределах списка
                            column_name = all_columns[col_index]
                            print("search_by", column_name)

                            if column_name in ["id", "updated_at"]:
                                if column_name == "updated_at":
                                    pass
                                    # try:
                                    #     filter_date = datetime.strptime(filter_value, "%m/%d/%Y")
                                    #     search_filters &= Q(updated_at__date=filter_date.date())
                                    # except ValueError:
                                    #     pass  # Игнорируем ошибку парсинга
                                else:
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

                # Custom filters
                # Фильтрация по указанному полю (только для дат)
                if filter_field and (filter_from or filter_to):
                    if filter_field in ["updated_at", "datetime_created", "last_modified_time"]:
                        # Фильтрация по полям дат в Employees
                        if filter_from:
                            try:
                                filter_from_date = datetime.strptime(filter_from, "%m/%d/%Y").date()
                                employees_qs = employees_qs.filter(**{f"{filter_field}__gte": filter_from_date})
                            except ValueError:
                                pass  # Игнорируем ошибку парсинга

                        if filter_to:
                            try:
                                filter_to_date = datetime.strptime(filter_to, "%m/%d/%Y").date()
                                employees_qs = employees_qs.filter(**{f"{filter_field}__lte": filter_to_date})
                            except ValueError:
                                pass

                    elif filter_field == "manifested_in":
                        year_range = []
                        if filter_from and filter_to:
                            year_range = list(map(str, range(int(filter_from), int(filter_to) + 1)))
                        elif filter_from:
                            year_range = [filter_from]
                        elif filter_to:
                            year_range = [filter_to]

                        if year_range:
                            search_filters = Q(company_manifest_entries__year__in=year_range)
                            employees_qs = employees_qs.filter(search_filters).distinct()
                    else:
                        # Проверяем, является ли поле SystemTime
                        is_datetime_field = Contacts_Prop.objects.filter(
                            property_name=filter_field,
                            property_type="SystemTime"
                        ).exists()

                        if is_datetime_field:
                            employees_qs = employees_qs.filter(employees_parameters_entries__contacts_prop__property_name=filter_field)

                            # Подготавливаем даты, если они есть
                            filter_from_date = make_aware(datetime.strptime(filter_from, "%m/%d/%Y")) if filter_from else None
                            filter_to_date = make_aware(datetime.strptime(filter_to, "%m/%d/%Y")) if filter_to else None

                            # Фильтруем записи внутри Employees_Parameters
                            filters = {
                                "contacts_prop__property_name": filter_field,
                                "value_date__isnull": False  # Исключаем пустые даты
                            }
                            if filter_from_date:
                                filters["value_date__gte"] = filter_from_date
                            if filter_to_date:
                                filters["value_date__lte"] = filter_to_date

                            filtered_employees_ids = Employees_Parameters.objects.filter(**filters).values_list("employee_id", flat=True).distinct()

                            # Теперь фильтруем Employees только по тем, кто прошел фильтр
                            employees_qs = employees_qs.filter(id__in=filtered_employees_ids)


                total_records = Employees.objects.count()
                filtered_records = employees_qs.count()
                employees_qs = employees_qs[start:start + length]

            data = []
            for employee in employees_qs:
                url_edit = reverse("admin:%s_%s_change" % (Employees._meta.app_label, Employees._meta.model_name), args=[employee.id])
                full_name = " ".join(filter(None, [employee.first_name, employee.middle_name, employee.last_name]))
                link_edit = format_html("<a href='{}'>{}</a>", url_edit, full_name)
                row = {
                    "id": employee.id,
                    "-": link_edit,
                    "updated_at": employee.updated_at.strftime("%m/%d/%Y %H:%M"),
                }

                if obj_id:
                    del row["-"]
                param_dict = {p.contacts_prop.property_name: p.value for p in employee.parameters}
                for param in all_params:
                    row[param] = param_dict.get(param, "")

                data.append(row)

            response = {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": filtered_records,
                "data": data,
                "not_editable_fields": ["id", "-", "updated_at"]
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
        fields = (
                [""]
                +
                list(Contacts_Prop.objects.filter(property_type="SystemTime", visibility=True, param_mirror=False).values_list("property_name", flat=True))
                +
                [
                    # "updated_at",
                    # "datetime_created",
                    "manifested_in",
                ]

        )
        return JsonResponse({"fields": fields})
