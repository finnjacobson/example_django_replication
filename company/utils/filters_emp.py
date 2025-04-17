from datetime import date, timedelta
from collections import defaultdict
from django.db.models import Q, OuterRef, Subquery, ForeignKey, OneToOneField, ManyToOneRel, Exists
from company.models import Employees, Employees_Parameters, Student


def annotate_with_filtered_latest_subquery(qs, filters, related_prefix, root_model):
    """
    Annotates the given queryset `qs` with values from a related model,
    based on the provided `filters` applied to the related records.

    The relation is resolved dynamically using the `related_prefix` path from `root_model`.

    If multiple related records match the filters, the annotation will use only
    the **latest** one (based on `updated_at` descending order).

    For each filter in `filters`, an annotation is added with the latest matching
    value from the related model field.
    """
    *relation_parts, _ = related_prefix.split("__")
    model = root_model
    for part in relation_parts:
        model = model._meta.get_field(part).related_model

    related_model = model._meta.get_field(related_prefix.split("__")[-1]).related_model

    reverse_field = None
    for f in related_model._meta.get_fields():
        if isinstance(f, (ForeignKey, OneToOneField)) and f.related_model == root_model:
            reverse_field = f.name
            break
        elif isinstance(f, ManyToOneRel) and f.related_model == root_model:
            reverse_field = f.get_accessor_name()
            break
    if not reverse_field:
        return qs

    subquery_filter = Q()
    annotations = {}
    for f in filters:
        field = f.get("field")
        operator = f.get("operator")
        value = f.get("value")
        from_val = f.get("value_from")
        to_val = f.get("value_to")
        target = field.split("__")[-1]

        if operator == "range":
            if from_val:
                subquery_filter &= Q(**{f"{target}__gte": from_val})
            if to_val:
                subquery_filter &= Q(**{f"{target}__lte": to_val})
        elif operator in ["more", "less"]:
            delta = int(value or 0)
            cmp_date = date.today() + timedelta(days=delta)
            op = "gte" if operator == "more" else "lte"
            subquery_filter &= Q(**{f"{target}__" + op: cmp_date})
        elif operator == "is empty":
            subquery_filter &= Q(**{f"{target}__isnull": True}) | Q(**{f"{target}": ""})
        elif operator == "is not empty":
            subquery_filter &= ~Q(**{f"{target}__isnull": True}) & ~Q(**{f"{target}": ""})
        else:
            lookup = {
                "icontains": "icontains",
                "not_icontains": "icontains",
                "equals": "exact",
                "equals (case-insensitive)": "iexact"
            }.get(operator)
            if not lookup:
                continue
            subquery_filter &= Q(**{f"{target}__{lookup}": value})

    for f in filters:
        full_field = f["field"]
        target = full_field.replace(f"{related_prefix}__", "")
        annotation_name = full_field
        queryset = related_model.objects.filter(**{reverse_field: OuterRef("pk")}).filter(subquery_filter).order_by("-updated_at")
        if "__" in target:
            queryset = queryset.select_related("__".join(target.split("__")[:-1]))
        annotations[annotation_name] = Subquery(queryset.values(target)[:1])
    return qs.annotate(**annotations)


def filter_employees_by_exact_parameters(qs, filters):
    conditions = Q()

    for group in filters:
        prop_name = None
        val = None
        operator = "icontains"  # fallback

        for f in group:
            field = f["field"]
            if not field.startswith("employees_parameters_entries__"):
                continue

            parts = field.split("__")
            if len(parts) < 2:
                continue

            param_field = parts[-1]
            if param_field == "property_name":
                prop_name = f["value"]
            elif param_field == "value":
                val = f["value"]
                operator = f.get("operator", "icontains")  # получаем operator именно от value

        if not prop_name or not val:
            continue

        lookup = {
            "icontains": "icontains",
            "not_icontains": "icontains",  # обработка исключения пока не нужна
            "equals": "exact",
            "equals (case-insensitive)": "iexact"
        }.get(operator, "icontains")

        matching_params = Employees_Parameters.objects.filter(
            employee_id=OuterRef("pk"),
            contacts_prop__property_name=prop_name,
            **{f"value__{lookup}": val}
        )

        conditions |= Exists(matching_params)

    return qs.filter(conditions)

def filter_employees_fields(qs, filters):
    condition = Q()

    for f in filters:
        field = f["field"].replace("employees__", "", 1)
        operator = f.get("operator")
        value = f.get("value")
        from_val = f.get("value_from")
        to_val = f.get("value_to")

        if not field or not operator:
            continue

        if operator == "range":
            if from_val:
                condition &= Q(**{f"{field}__gte": from_val})
            if to_val:
                condition &= Q(**{f"{field}__lte": to_val})
        elif operator in ["more", "less"]:
            delta = int(value or 0)
            cmp_date = date.today() + timedelta(days=delta)
            op = "gte" if operator == "more" else "lte"
            condition &= Q(**{f"{field}__{op}": cmp_date})
        elif operator == "is empty":
            condition &= Q(**{f"{field}__isnull": True}) | Q(**{f"{field}": ""})
        elif operator == "is not empty":
            condition &= ~Q(**{f"{field}__isnull": True}) & ~Q(**{f"{field}": ""})
        else:
            lookup = {
                "icontains": "icontains",
                "not_icontains": "icontains",
                "equals": "exact",
                "equals (case-insensitive)": "iexact"
            }.get(operator)
            if not lookup:
                continue
            filter_expr = {f"{field}__{lookup}": value}
            if operator == "not_icontains":
                condition &= ~Q(**filter_expr)
            else:
                condition &= Q(**filter_expr)

    return qs.filter(condition)


def apply_all_filters_with_or(employees_qs, or_filter_groups):
    print("or_filter_groups", or_filter_groups)

    if not or_filter_groups:
        return employees_qs

    from company.views.EmployeesParametersAjaxView import get_all_filterable_fields_info
    fields = get_all_filterable_fields_info(Employees, max_depth=5)
    rel_prefixes = {f["path"].rsplit("__", 1)[0] for f in fields}

    or_query = Q()

    for group in or_filter_groups:
        qs = employees_qs
        employees_filters = []
        parameters_filters = []
        other_filters_grouped = defaultdict(list)

        for f in group:
            field = f.get("field")
            if not field:
                continue

            if field.startswith("employees__"):
                employees_filters.append(f)
            elif field.startswith("employees_parameters_entries__"):
                parameters_filters.append(f)
            else:
                prefix = field.rsplit("__", 1)[0] if "__" in field else field
                other_filters_grouped[prefix].append(f)

        if employees_filters:
            qs = filter_employees_fields(qs, employees_filters)

        if parameters_filters:
            qs = filter_employees_by_exact_parameters(qs, [parameters_filters])

        for prefix, filters in other_filters_grouped.items():
            # только для student_entries__training_class
            if any(f["field"].startswith("student_entries__") for f in group):
                subquery = Student.objects.filter(employee=OuterRef("pk")).select_related("training_class__course__training_type")
                filters_for_subquery = Q()

                for f in group:
                    field = f["field"]
                    operator = f.get("operator")
                    value = f.get("value")
                    from_val = f.get("value_from")
                    to_val = f.get("value_to")

                    if not field or not operator:
                        continue

                    if not field.startswith("student_entries__"):
                        continue

                    target = field.replace("student_entries__", "")

                    if operator == "range":
                        if from_val:
                            filters_for_subquery &= Q(**{f"{target}__gte": from_val})
                        if to_val:
                            filters_for_subquery &= Q(**{f"{target}__lte": to_val})
                    elif operator in ["more", "less"]:
                        delta = int(value or 0)
                        cmp_date = date.today() + timedelta(days=delta)
                        op = "gte" if operator == "more" else "lte"
                        filters_for_subquery &= Q(**{f"{target}__{op}": cmp_date})
                    elif operator == "is empty":
                        filters_for_subquery &= ~Q(**{f"{target}__isnull": False}) & ~Q(**{f"{target}": ""})
                    elif operator == "is not empty":
                        filters_for_subquery &= Q(**{f"{target}__isnull": False}) & ~Q(**{f"{target}": ""})
                    else:
                        lookup = {
                            "icontains": "icontains",
                            "not_icontains": "icontains",
                            "equals": "exact",
                            "equals (case-insensitive)": "iexact"
                        }.get(operator)
                        if lookup:
                            expr = Q(**{f"{target}__{lookup}": value})
                            filters_for_subquery &= ~expr if operator == "not_icontains" else expr

                if not filters_for_subquery:
                    continue

                qs = employees_qs.filter(Exists(subquery.filter(filters_for_subquery)))
                or_query |= Q(id__in=qs.values("id"))

            # для всего остального
            if prefix in rel_prefixes:
                qs = annotate_with_filtered_latest_subquery(qs, filters, prefix, Employees)

            for f in filters:
                field = f.get("field")
                operator = f.get("operator")
                value = f.get("value")
                from_val = f.get("value_from")
                to_val = f.get("value_to")

                if not field or not operator:
                    continue

                if operator == "range":
                    if from_val:
                        qs = qs.filter(**{f"{field}__gte": from_val})
                    if to_val:
                        qs = qs.filter(**{f"{field}__lte": to_val})
                elif operator in ["more", "less"]:
                    delta = int(value or 0)
                    cmp_date = date.today() + timedelta(days=delta)
                    op = "gte" if operator == "more" else "lte"
                    qs = qs.filter(**{f"{field}__{op}": cmp_date})
                elif operator == "is empty":
                    qs = qs.exclude(**{f"{field}__isnull": False}).exclude(**{f"{field}": ""})
                elif operator == "is not empty":
                    qs = qs.filter(**{f"{field}__isnull": False}).exclude(**{f"{field}": ""})
                else:
                    lookup = {
                        "icontains": "icontains",
                        "not_icontains": "icontains",
                        "equals": "exact",
                        "equals (case-insensitive)": "iexact"
                    }.get(operator)
                    if lookup:
                        expr = {f"{field}__{lookup}": value}
                        qs = qs.exclude(Q(**expr)) if operator == "not_icontains" else qs.filter(**expr)

        or_query |= Q(id__in=qs.values("id"))

    employees_qs = employees_qs.filter(or_query).distinct()
    # print("employees_qs.count", employees_qs.count())
    # print("employees_qs", employees_qs.query)
    return employees_qs


# if prefix.startswith("student_entries__"):
#     qs = qs.filter(
#         Exists(
#             Student.objects
#             .filter(employee=OuterRef("pk"))
#             .select_related("training_class__course__training_type")
#             .filter(
#                 training_class__course__training_type__name="RT-130",
#                 training_class__date__gte="2014-04-01",
#                 training_class__date__lte="2023-09-01"
#             )
#         )
#     )
#     continue


# SELECT DISTINCT company_employees.id,
#                 company_employees.email,
#                 company_employees.type,
#                 company_employees.contact_id,
#                 company_employees.last_modified_name,
#                 company_employees.last_modified_time,
#                 company_employees.datetime_created,
#                 company_employees.status_code,
#                 company_employees.test,
#                 company_employees.first_name,
#                 company_employees.middle_name,
#                 company_employees.last_name,
#                 company_employees.job_title,
#                 company_employees.phone,
#                 company_employees.updated_at,
#                 company_employees.created_at,
#                 company_employees.fire_crew_id,
#                 company_employees.is_manifested,
#                 company_employees.document
# FROM company_employees
# WHERE company_employees.id IN (SELECT V0.id
#                                FROM company_employees V0
#                                WHERE (
#                                          EXISTS (SELECT 1
#                                                  FROM company_student U0
#                                                           INNER JOIN company_trainingclass U2 ON U0.training_class_id = U2.id
#                                                           INNER JOIN company_course U3 ON U2.course_id = U3.id
#                                                           INNER JOIN company_trainingtype U4 ON U3.training_type_id = U4.id
#                                                  WHERE U0.employee_id = V0.id
#                                                    AND U4.name = "RT-130"
#                                                    AND U2.date BETWEEN "2014-04-01" AND "2023-09-01")
#                                          ))
# ORDER BY company_employees.updated_at DESC
