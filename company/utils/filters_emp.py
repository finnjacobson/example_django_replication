from datetime import date, timedelta
from django.db.models import Q

from django.db.models import OuterRef, Subquery, ForeignKey, OneToOneField, ManyToOneRel
from company.models import Employees

def annotate_qs_with_latest_related_fields(qs, used_fields, rel_fields, root_model):
    rel_paths = {f["path"] for f in rel_fields}
    annotations = {}

    for path in used_fields:
        if path not in rel_paths:
            continue

        *relation_parts, target_field = path.split("__")
        if not relation_parts:
            continue

        try:
            model = root_model
            for part in relation_parts:
                model = model._meta.get_field(part).related_model
        except Exception:
            continue

        reverse_field = None
        for f in model._meta.get_fields():
            if isinstance(f, (ForeignKey, OneToOneField)) and f.related_model == root_model:
                reverse_field = f.name
                break
            elif isinstance(f, ManyToOneRel) and f.related_model == root_model:
                reverse_field = f.get_accessor_name()
                break

        if not reverse_field:
            continue

        annotations[path] = Subquery(
            model.objects
            .filter(**{reverse_field: OuterRef("pk")})
            .order_by("-updated_at")
            .values(target_field)[:1]
        )

    return qs.annotate(**annotations)



def apply_all_filters_with_or(employees_qs, or_filter_groups):
    print("or_filter_groups", or_filter_groups)
    if not or_filter_groups:
        return employees_qs

    used_fields = {f["field"] for group in or_filter_groups for f in group if "field" in f}
    from company.views.EmployeesParametersAjaxView import get_all_filterable_fields_info
    main_fields, rel_fields, aaaaaa = get_all_filterable_fields_info(Employees, max_depth=100)
    employees_qs = annotate_qs_with_latest_related_fields(employees_qs, used_fields, rel_fields, Employees)

    or_query = Q()

    for group in or_filter_groups:
        qs = employees_qs
        for f in group:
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

                if not lookup:
                    continue

                filter_expr = {f"{field}__{lookup}": value}
                if operator == "not_icontains":
                    qs = qs.exclude(Q(**filter_expr))
                else:
                    qs = qs.filter(**filter_expr)

        or_query |= Q(id__in=qs.values("id"))

    final_qs = employees_qs.filter(or_query).distinct()
    print("OR final count", final_qs.count())
    print("Query", final_qs.query)
    return final_qs
