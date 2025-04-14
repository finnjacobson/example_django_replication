from collections import defaultdict
from django.db.models import Subquery, OuterRef, F
from company.models import TrainingClass, IdentificationDocuments
from company.models import Employees


def get_all_aliases_grouped():
    from company.views.EmployeesParametersAjaxView import get_all_filterable_fields_info
    fields = get_all_filterable_fields_info(Employees, max_depth=100)
    grouped = defaultdict(list)
    for field in fields:
        prefix = field["path"].split("__")[0]
        grouped[prefix].append(field)
    return grouped


def get_annotation(alias_name):
    if alias_name.startswith("employees__"):
        field_path = alias_name.replace("employees__", "", 1)
        return {alias_name: F(field_path)}

    # Training course dynamic fields, e.g. student_entries__training_class__course__training_type__name__S-130
    if alias_name.startswith("student_entries__training_class__course__training_type__name__"):
        training_type = alias_name.rsplit("__", 1)[-1]
        return {
            alias_name: Subquery(
                TrainingClass.objects.filter(
                    course__training_type__name=training_type,
                    student_entries__employee=OuterRef("pk")
                ).order_by("-updated_at").values("date")[:1]
            )
        }

    # Document dynamic fields, e.g. identification_documents_entries__type__DL
    if alias_name.startswith("identification_documents_entries__type__"):
        doc_type = alias_name.rsplit("__", 1)[-1]
        return {
            alias_name: Subquery(
                IdentificationDocuments.objects.filter(
                    employee=OuterRef("pk"),
                    type=doc_type
                ).order_by("-updated_at").values("expiration_date")[:1]
            )
        }

    return {}
