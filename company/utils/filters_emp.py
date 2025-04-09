from django.utils.timezone import make_aware
from datetime import datetime, date, timedelta
from django.db.models import Q, Subquery, OuterRef
from company.models import *
from decimal import Decimal

from company.models import Employees_Parameters, IdentificationDocumentsType
from exchange.models import Contacts_Prop


def apply_all_filters_with_or(employees_qs, or_filter_groups):
    if not or_filter_groups:
        return employees_qs

    print("or_filter_groups", or_filter_groups)

    or_query = Q()

    for group in or_filter_groups:
        and_query = Q()

        for filter_dict in group:
            field = filter_dict.get("field_any")
            if not field:
                continue

            # --- Строковые фильтры ---
            if "filter_str" in filter_dict:
                value = filter_dict.get("filter_str")
                operator = filter_dict.get("filter_operator")
                filtered = apply_employee_filters_all_str(employees_qs, field, value, operator)
                and_query &= Q(id__in=filtered.values_list("id", flat=True))

            # --- Относительные даты ---
            elif filter_dict.get("date_operator") in ["more", "less"]:
                operator = filter_dict.get("date_operator")
                days = filter_dict.get("relative_days")
                filtered = apply_employee_filters_all_relative(employees_qs, field, operator, days)
                and_query &= Q(id__in=filtered.values_list("id", flat=True))

            # --- Пусто / не пусто ---
            elif filter_dict.get("date_operator") in ["is empty", "is not empty"]:
                operator = filter_dict.get("date_operator")
                filtered = apply_employee_filters_all_date(employees_qs, field, None, None, operator)
                and_query &= Q(id__in=filtered.values_list("id", flat=True))

            # --- Диапазон дат ---
            elif "filter_from" in filter_dict or "filter_to" in filter_dict:
                from_val = filter_dict.get("filter_from")
                to_val = filter_dict.get("filter_to")
                filtered = apply_employee_filters_all_date(employees_qs, field, from_val, to_val)
                and_query &= Q(id__in=filtered.values_list("id", flat=True))

        or_query |= and_query

    return employees_qs.filter(or_query).distinct()


def apply_operator_logic(qs, field_path, value, operator):
    value = value or ""
    print("dddddd", field_path, value, operator)
    # пустой icontains не имеет смысла — пропускаем
    if operator == "icontains" and value == "":
        return qs

    # not_icontains с пустым значением — вернуть только тех, у кого не пусто и не null
    if operator == "not_icontains" and value == "":
        return qs.filter(~Q(**{f"{field_path}": ""}) & ~Q(**{f"{field_path}__isnull": True}))

    if operator in ["is empty", "is not empty"]:
        # field_path тут не годится, нужно просто имя поля из Contacts_Prop
        prop_name = field_path if "__" not in field_path else field_path.split("__")[0]
        existing_ids = Employees_Parameters.objects.filter(
            contacts_prop__property_name=prop_name
        ).values_list("employee_id", flat=True)

        if operator == "is empty":
            print("QS count:", qs.count())
            print("Filtered count:", qs.filter(Q(**{f"{field_path}": ""}) | Q(**{f"{field_path}__isnull": True})).count())
            print("SQL:", qs.filter(Q(**{f"{field_path}": ""}) | Q(**{f"{field_path}__isnull": True})).query)
            return qs.exclude(id__in=existing_ids)
        else:
            return qs.filter(id__in=existing_ids)

    # equals с пустым значением — включаем пустые и null
    if value == "":
        if operator == "not_icontains":
            return qs.exclude(Q(**{f"{field_path}__icontains": ""}) | Q(**{f"{field_path}__isnull": True}))
        elif operator in ["equals", "equals (case-insensitive)"]:
            return qs.filter(Q(**{f"{field_path}": ""}) | Q(**{f"{field_path}__isnull": True}))
        else:
            return qs  # все остальные — ничего не фильтруем

    # множественные значения
    # if operator == "equals one of (comma-separated)":
    #     values = [v.strip() for v in value.split(",") if v.strip()]
    #     if not values:
    #         return qs.none()
    #     q = Q()
    #     for val in values:
    #         q |= Q(**{f"{field_path}__iexact": val})
    #     return qs.filter(q)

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


def apply_employee_filters_all_date(employees_qs, field, from_val, to_val, operator=None):
    employees_qs = apply_employee_filters_date(employees_qs, field, from_val, to_val, operator)
    employees_qs = apply_employee_related_filters_date(employees_qs, field, from_val, to_val, operator)
    return employees_qs

def apply_employee_filters_all_relative(employees_qs, field, operator, days):
    if not field or not operator or days is None:
        return employees_qs

    days = int(days)
    today = date.today()
    from_val = None
    to_val = None

    if operator == "more":
        from_val = (today + timedelta(days=days)).isoformat()
    elif operator == "less":
        to_val = (today + timedelta(days=days)).isoformat()
    else:
        return employees_qs

    return apply_employee_filters_all_date(employees_qs, field, from_val, to_val)


def apply_employee_filters_date(employees_qs, field, from_val, to_val, operator=None):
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
            if operator == "is empty":
                return employees_qs.filter(**{f"{field}__isnull": True})
            elif operator == "is not empty":
                return employees_qs.exclude(**{f"{field}__isnull": True})
            else:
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

    else:
        is_datetime_field = Contacts_Prop.objects.filter(property_name=field, property_type="SystemTime").exists()
        if is_datetime_field:
            if operator == "is empty":
                all_ids = employees_qs.values_list("id", flat=True)
                with_param_ids = Employees_Parameters.objects.filter(
                    contacts_prop__property_name=field
                ).exclude(value_date__isnull=True).values_list("employee_id", flat=True)
                without_param_ids = set(all_ids) - set(with_param_ids)
                return employees_qs.filter(id__in=without_param_ids)

            elif operator == "is not empty":
                ids = Employees_Parameters.objects.filter(
                    contacts_prop__property_name=field,
                    value_date__isnull=False
                ).values_list("employee_id", flat=True).distinct()
                return employees_qs.filter(id__in=ids)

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
    return employees_qs


def apply_employee_related_filters_date(employees_qs, field, from_val, to_val, operator=None):
    def dt(val):
        return datetime.strptime(val, "%Y-%m-%d").date()

    annotation_mapping = {
        "Driver's License Exp": Subquery(
            IdentificationDocuments.objects.filter(
                employee=OuterRef("pk"),
                type=IdentificationDocumentsType.DL.name
            ).order_by("-updated_at").values("expiration_date")[:1]
        ),
        "MSPA exp": Subquery(
            MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("expiration_date")[:1]
        ),
        "MSPA issue": Subquery(
            MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("issue_date")[:1]
        ),
        "Dispatch Date": Subquery(
            DispatchingStatus.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Dispatch ETA": Subquery(
            DispatchingStatus.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("ETA")[:1]
        ),
        "Drug Test Date": Subquery(
            DrugTest.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Nomex In Date": Subquery(
            NomexCheckIn.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Nomex Out Date": Subquery(
            NomexCheckOut.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Employee Packet Sent": Subquery(
            EmploymentPacket.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date_sent")[:1]
        ),
        "Employee Packet Signed": Subquery(
            EmploymentPacket.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date_signed")[:1]
        ),
        "IQC Date": Subquery(
            IQCCard.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Current Assigned Date": Subquery(
            CurrentAssigned.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Manifest": Subquery(
            CompanyManifest.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1]
        ),
        "Student Class": Subquery(
            Student.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("training_class__date")[:1]
        ),
    }

    if field == "Availability travel_time":
        filters = Q()
        if operator == "is empty":
            filters = Q(availability_entries__travel_time__isnull=True) | Q(availability_entries__isnull=True)
        elif operator == "is not empty":
            filters = Q(availability_entries__travel_time__isnull=False)
        else:
            if from_val:
                filters &= Q(availability_entries__travel_time__gte=Decimal(from_val))
            if to_val:
                filters &= Q(availability_entries__travel_time__lte=Decimal(to_val))
        return employees_qs.filter(filters).distinct()

    elif field in annotation_mapping:
        annotation_key = f"annotated__{field.replace(' ', '_').replace("'", '').lower()}"
        employees_qs = employees_qs.annotate(**{
            annotation_key: annotation_mapping[field]
        })

        filters = Q()
        if operator == "is empty":
            filters = Q(**{f"{annotation_key}__isnull": True})
        elif operator == "is not empty":
            filters = Q(**{f"{annotation_key}__isnull": False})
        else:
            if from_val:
                filters &= Q(**{f"{annotation_key}__gte": dt(from_val)})
            if to_val:
                filters &= Q(**{f"{annotation_key}__lte": dt(to_val)})
        return employees_qs.filter(filters).distinct()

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
    return apply_operator_logic(employees_qs, lookup_field, value, operator).distinct()
