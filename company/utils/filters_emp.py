from django.utils.timezone import make_aware
from datetime import datetime, date, timedelta
from django.db.models import Q

from company.models import Employees_Parameters
from exchange.models import Contacts_Prop


def apply_operator_logic(qs, field_path, value, operator):
    # пустой icontains не имеет смысла — пропускаем
    if operator == "icontains" and value == "":
        return qs

    # not_icontains с пустым значением — вернуть только тех, у кого не пусто и не null
    if operator == "not_icontains" and value == "":
        return qs.filter(~Q(**{f"{field_path}": ""}) & ~Q(**{f"{field_path}__isnull": True}))

    # equals с пустым значением — включаем пустые и null
    if value == "":
        if operator == "not_icontains":
            return qs.exclude(Q(**{f"{field_path}__icontains": ""}) | Q(**{f"{field_path}__isnull": True}))
        elif operator in ["equals", "equals (case-insensitive)"]:
            return qs.filter(Q(**{f"{field_path}": ""}) | Q(**{f"{field_path}__isnull": True}))
        else:
            return qs  # все остальные — ничего не фильтруем

    # множественные значения
    if operator == "equals one of (comma-separated)":
        values = [v.strip() for v in value.split(",") if v.strip()]
        if not values:
            return qs.none()
        q = Q()
        for val in values:
            q |= Q(**{f"{field_path}__iexact": val})
        return qs.filter(q)

    # обычные значения
    if operator == "not_icontains":
        return qs.exclude(**{f"{field_path}__icontains": value})
    elif operator == "equals":
        # не используем. SQL делает выборку без чувствительности к регистру
        return qs.filter(**{f"{field_path}__exact": value})
    elif operator == "equals (case-insensitive)":
        return qs.filter(**{f"{field_path}__iexact": value})
    else:
        return qs.filter(**{f"{field_path}__{operator}": value})


def apply_employee_filters_all_str(employees_qs, field, value, operator):
    employees_qs = apply_employee_filters_str(employees_qs=employees_qs, field=field, value=value, operator=operator)
    employees_qs = apply_employee_related_filters_str(employees_qs=employees_qs, field=field, value=value, operator=operator)
    return employees_qs


def apply_employee_filters_all_date(employees_qs, field, from_val, to_val):
    employees_qs = apply_employee_filters_date(employees_qs=employees_qs, field=field, from_val=from_val, to_val=to_val)
    employees_qs = apply_employee_related_filters_date(employees_qs=employees_qs, field=field, from_val=from_val, to_val=to_val)
    return employees_qs

def apply_employee_filters_all_relative(employees_qs, field, operator, days):
    if not field or not operator or days is None:
        return employees_qs

    days = int(days)
    today = date.today()
    from_val = None
    to_val = None

    if operator == "more":
        from_val = (today - timedelta(days=days)).isoformat()
    elif operator == "less":
        to_val = (today - timedelta(days=days)).isoformat()
    else:
        return employees_qs

    return apply_employee_filters_all_date(employees_qs, field, from_val, to_val)


def apply_employee_filters_date(employees_qs, field, from_val, to_val):
    if not field:
        return employees_qs

    if field in ["Updated", "Created", "Modified time in exc", "Created in exc", "updated_at", "datetime_created", "last_modified_time"]:
        if field == "Updated":
            field = "updated_at"
        elif field == "Created":
            field = "created_at"
        elif field == "Modified time in exc":
            field = "last_modified_time"
        elif field == "Created in exc":
            field = "datetime_created"

        if not from_val and not to_val:
            return employees_qs.filter(**{f"{field}__isnull": True})

        filters = {}
        if from_val:
            from_val_date = datetime.strptime(from_val, "%Y-%m-%d").date()
            filters[f"{field}__gte"] = from_val_date
        if to_val:
            to_val_date = datetime.strptime(to_val, "%Y-%m-%d").date()
            filters[f"{field}__lte"] = to_val_date

        if filters:
            employees_qs = employees_qs.filter(**filters)

    is_datetime_field = Contacts_Prop.objects.filter(property_name=field, property_type="SystemTime").exists()
    if is_datetime_field:
        if not from_val and not to_val:
            filtered_ids = Employees_Parameters.objects.filter(
                contacts_prop__property_name=field,
                value_date__isnull=True
            ).values_list("employee_id", flat=True).distinct()
            return employees_qs.filter(id__in=filtered_ids)

        from_val_date = make_aware(datetime.strptime(from_val, "%Y-%m-%d")) if from_val else None
        to_val_date = make_aware(datetime.strptime(to_val, "%Y-%m-%d")) if to_val else None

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

    def apply_op(qs, field_path):
        return apply_operator_logic(qs, field_path, value, operator)

    if field == "Last modified name":
        employees_qs = apply_op(employees_qs, "last_modified_name")

    elif field == "FireCrew":
        employees_qs = apply_op(employees_qs, "fire_crew__name")

    elif field == "Availability status":
        employees_qs = apply_op(employees_qs, "availability_entries__availability_status")

    elif field == "Availability location":
        employees_qs = apply_op(employees_qs, "availability_entries__location")

    else:
        is_str_field = Contacts_Prop.objects.filter(property_name=field, property_type="String").exists()
        if is_str_field:
            filtered_ids = Employees_Parameters.objects.filter(contacts_prop__property_name=field)
            filtered_ids = apply_operator_logic(filtered_ids, "value", value, operator)
            filtered_ids = filtered_ids.values_list("employee_id", flat=True).distinct()

            if operator == "equals" and value == "":
                employees_qs = employees_qs.exclude(
                    employees_parameters_entries__contacts_prop__property_name=field
                ).union(
                    employees_qs.filter(id__in=filtered_ids)
                )
            else:
                employees_qs = employees_qs.filter(id__in=filtered_ids)

    return employees_qs


def apply_employee_related_filters_date(employees_qs, field, from_val, to_val):
    from decimal import Decimal
    from django.db.models import Q
    filters = Q()

    def dt(val):
        return datetime.strptime(val, "%Y-%m-%d").date()

    mapping = {
        "Manifest": "company_manifest_entries__date",
        "MSPA issue": "mspa_entries__issue_date",
        "MSPA exp": "mspa_entries__expiration_date",
        "Driver's License Exp": "identification_documents_entries__expiration_date",
        "Dispatch Date": "dispatching_status_entries__date",
        "Dispatch ETA": "dispatching_status_entries__ETA",
        "Drug Test Date": "drug_test_entries__date",
        "Nomex In Date": "nomex_checkin_entries__date",
        "Nomex Out Date": "nomex_checkout_entries__date",
        "Employee Packet Sent": "employment_packet_entries__date_sent",
        "Employee Packet Signed": "employment_packet_entries__date_signed",
        "IQC Date": "IQC_card_entries__date",
        "Current Assigned Date": "current_assigned_entries__date",
        "Student Class": "student_entries__training_class__date"
    }

    if field == "Availability travel_time":
        if not from_val and not to_val:
            filters = Q(availability_entries__travel_time__isnull=True)
        else:
            if from_val:
                filters &= Q(availability_entries__travel_time__gte=Decimal(from_val))
            if to_val:
                filters &= Q(availability_entries__travel_time__lte=Decimal(to_val))

    elif field in mapping:
        path = mapping[field]
        if not from_val and not to_val:
            filters = Q(**{f"{path}__isnull": True})
        else:
            if from_val:
                filters &= Q(**{f"{path}__gte": dt(from_val)})
            if to_val:
                filters &= Q(**{f"{path}__lte": dt(to_val)})

    return employees_qs.filter(filters).distinct() if filters else employees_qs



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
    return apply_operator_logic(employees_qs, lookup_field, value, operator).distinct()
