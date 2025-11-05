from datetime import date, timedelta
from collections import defaultdict
from django.db.models import Q, F, FloatField, OuterRef, Subquery, ForeignKey, OneToOneField, ManyToOneRel, Exists, Count
from company.models import Employees, Employees_Parameters, Student
from django.db.models.functions import Cast

def annotate_with_filtered_latest_subquery(qs, filters, related_prefix, root_model):
    """
    Annotate queryset with latest related values matching filters.
    Defensive: if cannot resolve relation, returns qs unchanged.
    """
    try:
        parts = related_prefix.split("__")
        # first part is relation name on root_model or reverse accessor
        first = parts[0]

        # Try to get field on root_model
        try:
            rel_field = root_model._meta.get_field(first)
            related_model = rel_field.related_model
            # find reverse field on related_model that points to root_model
            reverse_field = None
            for f in related_model._meta.get_fields():
                if getattr(getattr(f, "related_model", None), "__name__", None) == root_model.__name__:
                    if isinstance(f, (ForeignKey, OneToOneField)):
                        reverse_field = f.name
                        break
                    elif isinstance(f, ManyToOneRel):
                        reverse_field = f.get_accessor_name()
                        break
            if not reverse_field:
                # fallback to common names
                reverse_field = first
        except Exception:
            # fallback: try to find related model by scanning all models that have FK -> root_model
            related_model = None
            reverse_field = None
            for f in root_model._meta.get_fields():
                if isinstance(f, ManyToOneRel):
                    related_model = f.related_model
                    reverse_field = f.get_accessor_name()
                    break
            if related_model is None:
                return qs  # cannot resolve

        # build filter Q from filters (similar to original)
        subquery_filter = Q()
        for f in filters:
            field = f.get("field")
            operator = f.get("operator")
            value = f.get("value")
            from_val = f.get("value_from")
            to_val = f.get("value_to")
            # target is field name relative to related model
            target = field.split("__")[-1]

            if operator == "range":
                if from_val:
                    subquery_filter &= Q(**{f"{target}__gte": from_val})
                if to_val:
                    subquery_filter &= Q(**{f"{target}__lte": to_val})
            elif operator in ["more_then_days", "less_then_days"]:
                delta = int(value or 0)
                cmp_date = date.today() + timedelta(days=delta)
                op = "gte" if operator == "more_then_days" else "lte"
                subquery_filter &= Q(**{f"{target}__{op}": cmp_date})
            elif operator in ["more", "less"]:
                op = "gte" if operator == "more" else "lte"
                subquery_filter &= Q(**{f"{target}__{op}": value})
            elif operator == "is empty":
                subquery_filter &= Q(**{f"{target}__isnull": True}) | Q(**{f"{target}": ""})
            elif operator == "is not empty":
                subquery_filter &= Q(**{f"{target}__isnull": False}) & ~Q(**{f"{target}": ""})
            else:
                lookup = {
                    "icontains": "icontains",
                    "not_icontains": "icontains",
                    "equals": "exact",
                    "equals (case-insensitive)": "iexact"
                }.get(operator)
                if lookup:
                    expr = Q(**{f"{target}__{lookup}": value})
                    subquery_filter &= ~expr if operator == "not_icontains" else expr

        # now create annotations for each requested field
        annotations = {}
        for f in filters:
            full_field = f["field"]
            target_field = full_field.replace(f"{related_prefix}__", "") if full_field.startswith(f"{related_prefix}__") else full_field.split("__")[-1]
            ann_name = full_field
            try:
                sub_q = related_model.objects.filter(**{reverse_field: OuterRef("pk")}).filter(subquery_filter).order_by("-updated_at")
                annotations[ann_name] = Subquery(sub_q.values(target_field)[:1])
            except Exception:
                # if something fails for this target, skip it
                continue

        if annotations:
            return qs.annotate(**annotations)
        return qs
    except Exception:
        return qs


def filter_employees_by_exact_parameters(qs, filters):
    conditions = Q()

    for group in filters:
        prop_name = None
        value_filters = []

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
            else:
                value_filters.append(f)

        if not prop_name:
            continue

        sub_q = Employees_Parameters.objects.filter(
            employee_id=OuterRef("pk"),
            contacts_prop__property_name=prop_name
        )

        value_q = Q()
        is_empty_logic = False

        casts = {}
        for f in value_filters:
            full_field = f.get("field")
            field_name = full_field.split("__")[-1]

            operator = f.get("operator", "icontains")
            val = f.get("value")
            from_val = f.get("value_from")
            to_val = f.get("value_to")

            if operator == "is empty":
                is_empty_logic = True
                non_empty_expr = Q(**{f"{field_name}__isnull": False})
                if field_name not in ["value_date", "value_number"]:
                    non_empty_expr &= ~Q(**{f"{field_name}": ""})
                value_q |= non_empty_expr

            elif operator == "is not empty":
                non_empty_expr = Q(**{f"{field_name}__isnull": False})
                if field_name not in ["value_date", "value_number"]:
                    non_empty_expr &= ~Q(**{f"{field_name}": ""})
                value_q &= non_empty_expr

            elif operator == "range":
                expr = Q()
                if from_val:
                    expr &= Q(**{f"{field_name}__gte": from_val})
                if to_val:
                    expr &= Q(**{f"{field_name}__lte": to_val})
                value_q &= expr

            elif operator in ["more_then_days", "less_then_days"]:
                delta = int(val or 0)
                cmp_date = date.today() + timedelta(days=delta)
                op = "gte" if operator == "more_then_days" else "lte"
                expr = Q(**{f"{field_name}__{op}": cmp_date})
                value_q &= expr

            elif operator in ["more", "less"]:
                try:
                    num_val = float(val)
                except (TypeError, ValueError):
                    continue
                ann_name = f"_num_{field_name}"
                op = "gte" if operator == "more" else "lte"
                value_q &= Q(**{f"{ann_name}__{op}": num_val})
                casts[field_name] = ann_name

            else:
                lookup = {
                    "icontains": "icontains",
                    "not_icontains": "icontains",
                    "equals": "exact",
                    "equals (case-insensitive)": "iexact"
                }.get(operator)
                if not lookup:
                    continue
                expr = Q(**{f"{field_name}__{lookup}": val})
                if operator == "not_icontains":
                    expr = ~expr
                value_q &= expr

        # apply casts annotations if needed
        if casts:
            annotate_kwargs = {
                ann: Cast(F(field_name), FloatField())
                for field_name, ann in casts.items()
            }
            sub_q = sub_q.annotate(**annotate_kwargs)

        if is_empty_logic:
            conditions |= ~Exists(sub_q.filter(value_q))
        elif value_q:
            conditions |= Exists(sub_q.filter(value_q))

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
        elif operator in ["more_then_days", "less_then_days"]:
            delta = int(value or 0)
            cmp_date = date.today() + timedelta(days=delta)
            op = "gte" if operator == "more_then_days" else "lte"
            condition &= Q(**{f"{field}__{op}": cmp_date})
        elif operator in ["more", "less"]:
            op = "gte" if operator == "more" else "lte"
            condition &= Q(**{f"{field}__{op}": value})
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

# только для student_entries__training_class
def filter_employees_by_student_filters(qs, filters):
    """
    Support both positive and negative student filters.
    - Positive (e.g. operator == "equals") => keep employees that HAVE a matching Student (Exists).
    - Negative (operator == "not_equals" / "not_equals (case-insensitive)") => keep employees that DO NOT have any matching Student (~Exists).
    """
    subquery = Student.objects.filter(employee=OuterRef("pk")).select_related(
        "training_class__course__training_type"
    )
    filters_for_subquery = Q()
    negation = False

    for f in filters:
        field = f.get("field")
        operator = f.get("operator")
        value = f.get("value")
        from_val = f.get("value_from")
        to_val = f.get("value_to")

        if not field or not operator or not field.startswith("student_entries__"):
            continue

        # target relative to Student model (e.g. "training_class__course__training_type__name")
        target = field.replace("student_entries__", "")

        # handle explicit "not equals" as top-level negation
        if operator in ("not_equals", "not_equals (case-insensitive)"):
            negation = True
            lookup = "iexact" if "case-insensitive" in operator else "exact"
            filters_for_subquery &= Q(**{f"{target}__{lookup}": value})
            continue

        if operator == "range":
            if from_val:
                filters_for_subquery &= Q(**{f"{target}__gte": from_val})
            if to_val:
                filters_for_subquery &= Q(**{f"{target}__lte": to_val})
        elif operator in ["more_then_days", "less_then_days"]:
            delta = int(value or 0)
            cmp_date = date.today() + timedelta(days=delta)
            op = "gte" if operator == "more_then_days" else "lte"
            filters_for_subquery &= Q(**{f"{target}__{op}": cmp_date})
        elif operator in ["more", "less"]:
            op = "gte" if operator == "more" else "lte"
            filters_for_subquery &= Q(**{f"{target}__{op}": value})
        elif operator == "is empty":
            # было так:
            # filters_for_subquery &= ~Q(**{f"{target}__isnull": False}) & ~Q(**{f"{target}": ""})
            filters_for_subquery &= Q(**{f"{target}__isnull": True}) | Q(**{f"{target}": ""})
            # Это еще один вариант от чата ГПТ
            # if isinstance(Student._meta.get_field(target), (CharField, TextField, FileField)):
            #     filters_for_subquery &= Q(**{f"{target}__isnull": True}) | Q(**{f"{target}": ""})
            # else:
            #     filters_for_subquery &= Q(**{f"{target}__isnull": True})
        elif operator == "is not empty":
            filters_for_subquery &= Q(**{f"{target}__isnull": False}) & ~Q(**{f"{target}": ""})
        else:
            lookup = {
                "icontains": "icontains",
                "not_icontains": "icontains",
                "equals": "exact",
                "equals (case-insensitive)": "iexact"
            }.get(operator)
            if not lookup:
                continue
            expr = Q(**{f"{target}__{lookup}": value})
            # keep existing behavior for not_icontains (invert inside the subquery)
            filters_for_subquery &= ~expr if operator == "not_icontains" else expr

    if filters_for_subquery:
        # print("filters_for_subquery:", filters_for_subquery)
        subq = subquery.filter(filters_for_subquery)
        return qs.filter(~Exists(subq)) if negation else qs.filter(Exists(subq))

    return qs


def apply_all_filters_with_or(employees_qs, or_filter_groups, group_logic_map=None):
    if not or_filter_groups:
        return employees_qs

    from company.views.EmployeesParametersAjaxView import get_all_filterable_fields_info
    fields = get_all_filterable_fields_info(Employees, max_depth=5)
    rel_prefixes = {f["path"].rsplit("__", 1)[0] for f in fields}

    or_query = Q()

    for i, group in enumerate(or_filter_groups):
        qs = employees_qs
        employees_filters = []
        parameters_filters = []
        student_filters = []
        other_filters_grouped = defaultdict(list)

        for f in group:
            field = f.get("field")
            if not field:
                continue

            if field.startswith("employees__"):
                employees_filters.append(f)
            elif field.startswith("employees_parameters_entries__"):
                parameters_filters.append(f)
            elif field.startswith("student_entries__"):
                student_filters.append(f)
            else:
                prefix = field.rsplit("__", 1)[0] if "__" in field else field
                other_filters_grouped[prefix].append(f)

        if employees_filters:
            qs = filter_employees_fields(qs, employees_filters)

        if parameters_filters:
            qs = filter_employees_by_exact_parameters(qs, [parameters_filters])

        if student_filters:
            qs = filter_employees_by_student_filters(qs, student_filters)

        for prefix, filters in other_filters_grouped.items():
            # для всего остального
            if prefix in rel_prefixes:
                qs = annotate_with_filtered_latest_subquery(qs, filters, prefix, Employees)

            # --- handle tags prefix specially ---
            if prefix == "tags":
                for f in filters:
                    field = f.get("field")  # e.g. "tags__name" or "tags"
                    operator = f.get("operator")
                    value = f.get("value") or ""
                    value_from = f.get("value_from")
                    value_to = f.get("value_to")

                    # normalize target (we expect tags__name)
                    target = "tags__name" if "tags__" not in (field or "") else field

                    if operator in ["icontains", "equals", "equals (case-insensitive)"]:
                        if operator == "equals (case-insensitive)":
                            qs = qs.filter(**{f"{target}__iexact": value})
                        elif operator == "equals":
                            # support comma-separated list -> IN
                            vals = [v.strip() for v in value.split(",") if v.strip()]
                            if len(vals) > 1:
                                qs = qs.filter(tags__name__in=vals)
                            else:
                                qs = qs.filter(**{f"{target}": value})
                        else:  # icontains
                            qs = qs.filter(**{f"{target}__icontains": value})

                        qs = qs.distinct()

                    elif operator == "not_icontains":
                        qs = qs.exclude(**{f"{target}__icontains": value}).distinct()

                    elif operator == "is empty":
                        # employees without any tags
                        qs = qs.annotate(_tag_count=Count("tags")).filter(_tag_count=0)

                    elif operator == "is not empty":
                        qs = qs.annotate(_tag_count=Count("tags")).filter(_tag_count__gt=0)

                    # range / numeric operators don't make sense for tags - ignore them
                # finished tags handling -> skip main per-field loop for this prefix
                continue
            # --- end tags handling ---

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
                elif operator in ["more_then_days", "less_then_days"]:
                    delta = int(value or 0)
                    cmp_date = date.today() + timedelta(days=delta)
                    op = "gte" if operator == "more_then_days" else "lte"
                    qs = qs.filter(**{f"{field}__{op}": cmp_date})
                elif operator in ["more", "less"]:
                    op = "gte" if operator == "more" else "lte"
                    qs = qs.filter(**{f"{field}__{op}": value})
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

        logic = group_logic_map.get(i, "or")
        if logic == "and":
            or_query &= Q(id__in=qs.values("id")) if or_query else Q(id__in=qs.values("id"))
        else:
            or_query |= Q(id__in=qs.values("id"))

    employees_qs = employees_qs.filter(or_query).distinct()
    # print("employees_qs.count", employees_qs.count())
    # print("employees_qs", employees_qs.query)
    return employees_qs
