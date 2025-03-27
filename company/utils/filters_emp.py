from django.utils.timezone import make_aware
from datetime import datetime

from company.models import Employees_Parameters
from exchange.models import Contacts_Prop


# def apply_employee_filters(employees_qs, filter_field_date, filter_field_str, filter_from, filter_to, filter_str):
#     employees_qs = apply_employee_filters_str(employees_qs=employees_qs, filter_field=filter_field_str, filter_str=filter_str)
#     employees_qs = apply_employee_related_filters_str(employees_qs=employees_qs, filter_field=filter_field_str, filter_str=filter_str)
#     employees_qs = apply_employee_filters_date(employees_qs=employees_qs, filter_field=filter_field_date, filter_from=filter_from, filter_to=filter_to)
#     employees_qs = apply_employee_related_filters_date(employees_qs=employees_qs, filter_field=filter_field_date, filter_from=filter_from, filter_to=filter_to)
#     return employees_qs

def apply_employee_filters_all_str(employees_qs, field, value, operator):
    employees_qs = apply_employee_filters_str(employees_qs=employees_qs, field=field, value=value, operator=operator)
    employees_qs = apply_employee_related_filters_str(employees_qs=employees_qs, field=field, value=value, operator=operator)
    return employees_qs

def apply_employee_filters_all_date(employees_qs, field, from_val, to_val):
    employees_qs = apply_employee_filters_date(employees_qs=employees_qs, field=field, from_val=from_val, to_val=to_val)
    employees_qs = apply_employee_related_filters_date(employees_qs=employees_qs, field=field, from_val=from_val, to_val=to_val)
    return employees_qs


def apply_employee_filters_date(employees_qs, field, from_val, to_val):
    if not field:
        return employees_qs
    if not from_val and not to_val:
        return employees_qs

    # Прямая фильтрация по полям Employees
    if field in [
        "Updated",
        "Created",
        "Modified time in exc",
        "Created in exc",
        "updated_at", "datetime_created", "last_modified_time"
    ]:
        if field == "Updated":
            field = "updated_at"
        elif field == "Created":
            field = "created_at"
        elif field == "Modified time in exc":
            field = "last_modified_time"
        elif field == "Created in exc":
            field = "datetime_created"

        filters = {}
        if from_val:
            from_val_date = datetime.strptime(from_val, "%m/%d/%Y").date()
            filters[f"{field}__gte"] = from_val_date
        if to_val:
            to_val_date = datetime.strptime(to_val, "%m/%d/%Y").date()
            filters[f"{field}__lte"] = to_val_date

        if filters:
            employees_qs = employees_qs.filter(**filters)
            # return employees_qs

    # Проверка параметра в employees_parameters_entries по value_date
    is_datetime_field = Contacts_Prop.objects.filter(
        property_name=field,
        property_type="SystemTime"
    ).exists()

    if is_datetime_field:
        employees_qs = employees_qs.filter(employees_parameters_entries__contacts_prop__property_name=field)

        from_val_date = make_aware(datetime.strptime(from_val, "%m/%d/%Y")) if from_val else None
        to_val_date = make_aware(datetime.strptime(to_val, "%m/%d/%Y")) if to_val else None

        filters = {
            "contacts_prop__property_name": field,
            "value_date__isnull": False
        }
        if from_val_date:
            filters["value_date__gte"] = from_val_date
        if to_val_date:
            filters["value_date__lte"] = to_val_date

        filtered_ids = Employees_Parameters.objects.filter(**filters).values_list("employee_id", flat=True).distinct()
        employees_qs = employees_qs.filter(id__in=filtered_ids)

    return employees_qs


def apply_employee_filters_str(employees_qs, field, value, operator):
    if not field:
        return employees_qs

    def apply_operator(qs, field_path):
        if operator == "not_icontains":
            return qs.exclude(**{f"{field_path}__icontains": value})
        elif operator == "equals":
            return qs.filter(**{f"{field_path}": value})
        elif operator == "equals (case-insensitive)":
            return qs.filter(**{f"{field_path}__iexact": value})
        else:
            return qs.filter(**{f"{field_path}__{operator}": value})

    if field == "Last modified name":
        employees_qs = apply_operator(employees_qs, "last_modified_name")

    elif field == "FireCrew":
        employees_qs = apply_operator(employees_qs, "fire_crew__name")

    else:
        is_str_field = Contacts_Prop.objects.filter(
            property_name=field,
            property_type="String"
        ).exists()

        if is_str_field:
            employees_qs = employees_qs.filter(
                employees_parameters_entries__contacts_prop__property_name=field
            )

            filtered_ids = Employees_Parameters.objects.filter(
                contacts_prop__property_name=field
            )

            if operator == "not_icontains":
                filtered_ids = filtered_ids.exclude(value__icontains=value)
            elif operator == "equals":
                filtered_ids = filtered_ids.filter(value=value)
            elif operator == "equals (case-insensitive)":
                filtered_ids = filtered_ids.filter(value__iexact=value)
            else:
                filtered_ids = filtered_ids.filter(**{f"value__{operator}": value})

            filtered_ids = filtered_ids.values_list("employee_id", flat=True).distinct()
            employees_qs = employees_qs.filter(id__in=filtered_ids)

    return employees_qs


def apply_employee_related_filters_date(employees_qs, field, from_val, to_val):
    filters = {}
    if not field or not (from_val or to_val):
        return employees_qs

    if field == "Manifest":
        if from_val:
            filters["company_manifest_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["company_manifest_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "MSPA issue":
        if from_val:
            filters["mspa_entries__issue_date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["mspa_entries__issue_date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "MSPA exp":
        if from_val:
            filters["mspa_entries__expiration_date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["mspa_entries__expiration_date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Driver's License Exp":
        if from_val:
            filters["identification_documents_entries__expiration_date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["identification_documents_entries__expiration_date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Dispatch Date":
        if from_val:
            filters["dispatching_status_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["dispatching_status_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Dispatch ETA":
        if from_val:
            filters["dispatching_status_entries__ETA__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["dispatching_status_entries__ETA__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Manifest":
        if from_val:
            filters["company_manifest_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["company_manifest_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Drug Test Date":
        if from_val:
            filters["drug_test_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["drug_test_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Nomex In Date":
        if from_val:
            filters["nomex_checkin_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["nomex_checkin_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Nomex Out Date":
        if from_val:
            filters["nomex_checkout_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["nomex_checkout_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Employee Packet Sent":
        if from_val:
            filters["employment_packet_entries__date_sent__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["employment_packet_entries__date_sent__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Employee Packet Signed":
        if from_val:
            filters["employment_packet_entries__date_signed__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["employment_packet_entries__date_signed__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "IQC Date":
        if from_val:
            filters["IQC_card_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["IQC_card_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Current Assigned Date":
        if from_val:
            filters["current_assigned_entries__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["current_assigned_entries__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()
    elif field == "Student Class":
        if from_val:
            filters["student_entries__training_class__date__gte"] = datetime.strptime(from_val, "%m/%d/%Y").date()
        if to_val:
            filters["student_entries__training_class__date__lte"] = datetime.strptime(to_val, "%m/%d/%Y").date()

    if filters:
        return employees_qs.filter(**filters).distinct()
    return employees_qs


def apply_employee_related_filters_str(employees_qs, field, value, operator):
    if not field:
        return employees_qs

    field_map = {
        "MSPA number": "mspa_entries__MSPA_number",
        "Dispatch Call Status": "dispatching_status_entries__dispatch_status",
        "Dispatch Category": "dispatching_status_entries__dispatch_category",
        "Nomex In Pants": "nomex_checkin_entries__pants_serial_number",
        "Nomex In Shirt": "nomex_checkin_entries__shirt_serial_number",
        "Nomex Out Pants": "nomex_checkout_entries__pants_serial_number",
        "Nomex Out Shirt": "nomex_checkout_entries__shirt_serial_number",
        "Employee Packet Name": "employment_packet_entries__packet_name",
        "IQC Pack Test": "IQC_card_entries__pack_test",
        "IQC Position": "IQC_card_entries__position",
        "Availability": "availability_entries__availability_status",
        "Rate Of Pay Base": "rate_of_pay_entries__base_rate",
        "Rate Of Pay Bonus": "rate_of_pay_entries__bonus_rate",
        "Rate Of Pay Office": "rate_of_pay_entries__office_rate",
        "Student Test Score": "student_entries__test_score",
        "Student Course": "student_entries__training_class__course__training_type__name",
    }

    if field not in field_map:
        return employees_qs

    lookup_field = field_map[field]

    if operator == "not_icontains":
        return employees_qs.exclude(**{f"{lookup_field}__icontains": value}).distinct()
    elif operator == "equals":
        return employees_qs.filter(**{f"{lookup_field}": value}).distinct()
    elif operator == "equals (case-insensitive)":
        return employees_qs.filter(**{f"{lookup_field}__iexact": value}).distinct()
    else:
        return employees_qs.filter(**{f"{lookup_field}__{operator}": value}).distinct()


