from django.utils.timezone import make_aware
from datetime import datetime
from django.db.models import Q

from company.models import Employees_Parameters
from exchange.models import Contacts_Prop


def apply_employee_filters(employees_qs, filter_field, filter_from, filter_to):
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

    return employees_qs