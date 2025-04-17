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
            if prefix.startswith("student_entries__training_class"):
                for f in filters:
                    field = f["field"]
                    operator = f.get("operator")
                    value = f.get("value")
                    from_val = f.get("value_from")
                    to_val = f.get("value_to")
                    annotation_name = field
                    target = field.replace("student_entries__", "")

                    subquery = Subquery(
                        Student.objects
                        .filter(employee=OuterRef("pk"))
                        .select_related("training_class")
                        .order_by("-updated_at")
                        .values(target)[:1]
                    )
                    qs = qs.annotate(**{annotation_name: subquery})

                    if operator == "range":
                        if from_val:
                            qs = qs.filter(**{f"{annotation_name}__gte": from_val})
                        if to_val:
                            qs = qs.filter(**{f"{annotation_name}__lte": to_val})
                    elif operator in ["more", "less"]:
                        delta = int(value or 0)
                        cmp_date = date.today() + timedelta(days=delta)
                        op = "gte" if operator == "more" else "lte"
                        qs = qs.filter(**{f"{annotation_name}__{op}": cmp_date})
                    elif operator == "is empty":
                        qs = qs.exclude(**{f"{annotation_name}__isnull": False}).exclude(**{f"{annotation_name}": ""})
                    elif operator == "is not empty":
                        qs = qs.filter(**{f"{annotation_name}__isnull": False}).exclude(**{f"{annotation_name}": ""})
                    else:
                        lookup = {
                            "icontains": "icontains",
                            "not_icontains": "icontains",
                            "equals": "exact",
                            "equals (case-insensitive)": "iexact"
                        }.get(operator)
                        if lookup:
                            expr = {f"{annotation_name}__{lookup}": value}
                            qs = qs.exclude(Q(**expr)) if operator == "not_icontains" else qs.filter(**expr)
                continue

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
