from django.utils.timezone import make_aware
from datetime import datetime

from company.models import Employees_Parameters
from exchange.models import Contacts_Prop


def apply_employee_filters(employees_qs, filter_field_date, filter_field_str, filter_from, filter_to, filter_str):
    employees_qs = apply_employee_filters_date(employees_qs=employees_qs, filter_field=filter_field_date, filter_from=filter_from, filter_to=filter_to)
    employees_qs = apply_employee_filters_str(employees_qs=employees_qs, filter_field=filter_field_str, filter_str=filter_str)
    employees_qs = apply_employee_related_filters_date(employees_qs=employees_qs, filter_field=filter_field_date, filter_from=filter_from, filter_to=filter_to)
    employees_qs = apply_employee_related_filters_str(employees_qs=employees_qs, filter_field=filter_field_str, filter_str=filter_str)
    return employees_qs


def apply_employee_filters_date(employees_qs, filter_field, filter_from, filter_to):
    if not filter_field:
        return employees_qs
    if not filter_from and not filter_to:
        return employees_qs

    # Прямая фильтрация по полям Employees
    if filter_field in [
        "Updated",
        "Created",
        "Modified time in exc",
        "Created in exc",
        "updated_at", "datetime_created", "last_modified_time"
    ]:
        if filter_field == "Updated":
            filter_field = "updated_at"
        elif filter_field == "Created":
            filter_field = "created_at"
        elif filter_field == "Modified time in exc":
            filter_field = "last_modified_time"
        elif filter_field == "Created in exc":
            filter_field = "datetime_created"

        filters = {}
        if filter_from:
            filter_from_date = datetime.strptime(filter_from, "%m/%d/%Y").date()
            filters[f"{filter_field}__gte"] = filter_from_date
        if filter_to:
            filter_to_date = datetime.strptime(filter_to, "%m/%d/%Y").date()
            filters[f"{filter_field}__lte"] = filter_to_date

        if filters:
            employees_qs = employees_qs.filter(**filters)
            # return employees_qs

    # Проверка параметра в employees_parameters_entries по value_date
    is_datetime_field = Contacts_Prop.objects.filter(
        property_name=filter_field,
        property_type="SystemTime"
    ).exists()

    if is_datetime_field:
        employees_qs = employees_qs.filter(employees_parameters_entries__contacts_prop__property_name=filter_field)

        filter_from_date = make_aware(datetime.strptime(filter_from, "%m/%d/%Y")) if filter_from else None
        filter_to_date = make_aware(datetime.strptime(filter_to, "%m/%d/%Y")) if filter_to else None

        filters = {
            "contacts_prop__property_name": filter_field,
            "value_date__isnull": False
        }
        if filter_from_date:
            filters["value_date__gte"] = filter_from_date
        if filter_to_date:
            filters["value_date__lte"] = filter_to_date

        filtered_ids = Employees_Parameters.objects.filter(**filters).values_list("employee_id", flat=True).distinct()
        employees_qs = employees_qs.filter(id__in=filtered_ids)

    return employees_qs


def apply_employee_filters_str(employees_qs, filter_field, filter_str):
    if not filter_field or not filter_str:
        return employees_qs

    # Прямая фильтрация по полям Employees
    if filter_field in [
        "Last modified name",
    ]:
        if filter_field == "Last modified name":
            filter_field = "last_modified_name"

        filters = {}
        if filter_str:
            filters[f"{filter_field}"] = filter_str

        if filters:
            employees_qs = employees_qs.filter(**filters)
            # return employees_qs

    if filter_field == "FireCrew":
        filters = {}
        if filter_str:
            filters[f"fire_crew__name"] = filter_str

        if filters:
            employees_qs = employees_qs.filter(**filters)
            # return employees_qs

    # Проверка параметра в employees_parameters_entries по value_date
    is_str_field = Contacts_Prop.objects.filter(
        property_name=filter_field,
        property_type="String"
    ).exists()

    if is_str_field:
        employees_qs = employees_qs.filter(employees_parameters_entries__contacts_prop__property_name=filter_field)

        filters = {
            "contacts_prop__property_name": filter_field,
            "value": filter_str
        }

        filtered_ids = Employees_Parameters.objects.filter(**filters).values_list("employee_id", flat=True).distinct()
        employees_qs = employees_qs.filter(id__in=filtered_ids)

    return employees_qs


def apply_employee_related_filters_date(employees_qs, filter_field, filter_from, filter_to):
    filters = {}
    if not filter_field or not (filter_from or filter_to):
        return employees_qs

    if filter_field == "Manifest":
        if filter_from:
            filters["company_manifest_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["company_manifest_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "MSPA issue":
        if filter_from:
            filters["mspa_entries__issue_date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["mspa_entries__issue_date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "MSPA exp":
        if filter_from:
            filters["mspa_entries__expiration_date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["mspa_entries__expiration_date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Driver's License Exp":
        if filter_from:
            filters["identification_documents_entries__expiration_date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["identification_documents_entries__expiration_date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Dispatch Date":
        if filter_from:
            filters["dispatching_status_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["dispatching_status_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Dispatch ETA":
        if filter_from:
            filters["dispatching_status_entries__ETA__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["dispatching_status_entries__ETA__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Manifest":
        if filter_from:
            filters["company_manifest_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["company_manifest_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Drug Test Date":
        if filter_from:
            filters["drug_test_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["drug_test_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Nomex In Date":
        if filter_from:
            filters["nomex_checkin_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["nomex_checkin_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Nomex Out Date":
        if filter_from:
            filters["nomex_checkout_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["nomex_checkout_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Employee Packet Sent":
        if filter_from:
            filters["employment_packet_entries__date_sent__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["employment_packet_entries__date_sent__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Employee Packet Signed":
        if filter_from:
            filters["employment_packet_entries__date_signed__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["employment_packet_entries__date_signed__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "IQC Date":
        if filter_from:
            filters["IQC_card_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["IQC_card_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Current Assigned Date":
        if filter_from:
            filters["current_assigned_entries__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["current_assigned_entries__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()
    elif filter_field == "Student Class":
        if filter_from:
            filters["student_entries__training_class__date__gte"] = datetime.strptime(filter_from, "%m/%d/%Y").date()
        if filter_to:
            filters["student_entries__training_class__date__lte"] = datetime.strptime(filter_to, "%m/%d/%Y").date()

    if filters:
        return employees_qs.filter(**filters).distinct()
    return employees_qs


def apply_employee_related_filters_str(employees_qs, filter_field, filter_str):
    filters = {}
    if not filter_field or not filter_str:
        return employees_qs

    if filter_field == "MSPA number":
        filters["mspa_entries__MSPA_number"] = filter_str
    elif filter_field == "Dispatch Call Status":
        filters["dispatching_status_entries__dispatch_status"] = filter_str
    elif filter_field == "Dispatch Category":
        filters["dispatching_status_entries__dispatch_category"] = filter_str
    elif filter_field == "Nomex In Pants":
        filters["nomex_checkin_entries__pants_serial_number"] = filter_str
    elif filter_field == "Nomex In Shirt":
        filters["nomex_checkin_entries__shirt_serial_number"] = filter_str
    elif filter_field == "Nomex Out Pants":
        filters["nomex_checkout_entries__pants_serial_number"] = filter_str
    elif filter_field == "Nomex Out Shirt":
        filters["nomex_checkout_entries__shirt_serial_number"] = filter_str
    elif filter_field == "Employee Packet Name":
        filters["employment_packet_entries__packet_name"] = filter_str
    elif filter_field == "IQC Pack Test":
        filters["IQC_card_entries__pack_test"] = filter_str
    elif filter_field == "IQC Position":
        filters["IQC_card_entries__position"] = filter_str
    elif filter_field == "Availability":
        filters["availability_entries__availability_status"] = filter_str
    elif filter_field == "Rate Of Pay Base":
        filters["rate_of_pay_entries__base_rate"] = filter_str
    elif filter_field == "Rate Of Pay Bonus":
        filters["rate_of_pay_entries__bonus_rate"] = filter_str
    elif filter_field == "Rate Of Pay Office":
        filters["rate_of_pay_entries__office_rate"] = filter_str
    elif filter_field == "Student Test Score":
        filters["student_entries__test_score"] = filter_str
    elif filter_field == "Student Course":
        filters["student_entries__training_class__course__training_type__name"] = filter_str

    if filters:
        return employees_qs.filter(**filters).distinct()

    return employees_qs

