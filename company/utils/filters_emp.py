from datetime import date, timedelta
from django.db.models import Q

def apply_all_filters_with_or(employees_qs, or_filter_groups):
    print("or_filter_groups", or_filter_groups)
    if not or_filter_groups:
        return employees_qs

    or_query = Q()

    for group in or_filter_groups:
        qs = employees_qs
        for filter_dict in group:
            field = filter_dict.get("field")
            operator = filter_dict.get("operator")
            value = filter_dict.get("value")
            from_val = filter_dict.get("value_from")
            to_val = filter_dict.get("value_to")
            use_latest = filter_dict.get("latest") == "1"

            if use_latest:
                annotated_fields_map = {
                    "identification_documents_entries__expiration_date": "dl_exp",
                    "mspa_entries__expiration_date": "mspa_exp",
                    "mspa_entries__issue_date": "mspa_issue",
                    "dispatching_status_entries__date": "dispatch_date",
                    "dispatching_status_entries__ETA": "dispatch_eta",
                    "drug_test_entries__date": "drug_test_date",
                    "nomex_checkin_entries__date": "nomex_in_date",
                    "nomex_checkout_entries__date": "nomex_out_date",
                    "employment_packet_entries__date_sent": "packet_sent",
                    "employment_packet_entries__date_signed": "packet_signed",
                    "IQC_card_entries__date": "iqc_date",
                    "current_assigned_entries__date": "assigned_date",
                    "company_manifest_entries__date": "manifest_date",
                    "student_entries__training_class__date": "student_class_date",
                }
                if field not in annotated_fields_map:
                    continue
                field = annotated_fields_map[field]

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
                    qs = (qs.exclude(Q(**filter_expr))
                          # .exclude(Q(**{f"{field}__isnull": True}))
                          # .exclude(Q(**{f"{field}": ""}))
                          )
                else:
                    qs = qs.filter(**filter_expr)

        and_query = Q(id__in=qs.values("id"))
        or_query |= and_query

    final_qs = employees_qs.filter(or_query).distinct()
    print("OR final count", final_qs.count())
    print("Query", final_qs.query)
    return final_qs

