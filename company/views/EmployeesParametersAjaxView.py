import re
import traceback
from collections import defaultdict
from urllib.parse import urlencode

from django.contrib.admin.views.decorators import staff_member_required
from django.core.cache import cache
from django.db.models.functions import Cast
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Prefetch, OuterRef, Subquery, Q, Case, When, FloatField, CharField, TextField, DateField, DateTimeField, IntegerField, \
    BooleanField, DecimalField

from company.models import *
from company.services.EmployeesService import EmployeesService
from company.utils.filters_emp import apply_all_filters_with_or
from core.models.FieldsSettings import Type
from exchange.models import Contacts_Prop
from exchange.services.ExchangeApiService import ExchangeApiService
from company.constants import RELATIONS_PARAMS

from django.db.models import ForeignKey, OneToOneField, ManyToOneRel


def get_value_suggestions():
    cache_key = "value_suggestions"
    value_suggestions = cache.get(cache_key)

    if value_suggestions is None:
        value_suggestions = {
            "dispatching_status_entries__dispatch_status": [status.name for status in DispatchStatus],
            "emergency_contact_entries__type": [status.name for status in EmergencyContactType],
            "interaction_entries__type_of_interaction": [status.name for status in InteractionType],
            "task_book_entries__type_of_taskbook": [status.name for status in TaskBookType],
            "availability_entries__availability_status": [status.name for status in AvailabilityStatus],
            "employees__type": [status.name for status in EmployeeType],
            "identification_documents_entries__type": [status.name for status in IdentificationDocumentsType],
            "student_entries__training_class__course__training_type__name": list(TrainingType.objects.values_list("name", flat=True)),
        }
        cache.set(cache_key, value_suggestions, timeout=60 * 60 * 2)  # 2h
    return value_suggestions

def get_cached_grouped_fields():
    cache_key = "grouped_fields_employees"
    grouped = cache.get(cache_key)

    if grouped is None:
        fields = get_all_filterable_fields_info(Employees, max_depth=100)
        # grouped = dict(sorted(group_rel_fields_by_prefix(fields).items()))
        grouped_raw = group_rel_fields_by_prefix(fields)
        grouped = {
            key: sorted(value_list, key=lambda x: x["full"])
            for key, value_list in sorted(grouped_raw.items())
        }
        cache.set(cache_key, grouped, timeout=60 * 60 * 2)  # 2h

    return grouped


def group_rel_fields_by_prefix(rel_fields):
    grouped = defaultdict(list)

    for item in rel_fields:
        path = item["path"]

        parts = path.split("__")
        if len(parts) < 2:
            continue
        prefix = parts[0]
        suffix = "__".join(parts[1:])
        grouped[prefix].append({
            "prefix": prefix,
            "field": suffix,
            "type": item["type"],
            "full": path,
            "name": item["name"],
            "model": item["model"],
            "app": item["app"],
        })

    return dict(grouped)


def get_all_filterable_fields_info(root_model, max_depth=2):
    cache_key = "all_filterable_fields_info"
    fields = cache.get(cache_key)

    if fields is None:
        excluded_substrings = [
            # "employees_parameters_entries",
            "custom_fields",
            "request_to_exchange",
            "request_to_privser",
            "sync_employees",
            "sync_logs_employees",
            "request_from_privser",
            "firecrew_history_entries",
            "entries_as_instructor",
            "emergency_contact_entries_as_relationship",
            "__modified_by",
            "__id",
        ]

        fields = []

        def get_field_type(field):
            if isinstance(field, (CharField, TextField)):
                return "str"
            elif isinstance(field, DateField) and not isinstance(field, DateTimeField):
                return "date"
            elif isinstance(field, DateTimeField):
                return "date"
            elif isinstance(field, IntegerField):
                return "str"
            elif isinstance(field, BooleanField):
                return "str"
            elif isinstance(field, DecimalField):
                return "str"
            return None

        def walk(model, path="", depth=0, visited=None):
            if visited is None:
                visited = set()
            if depth > max_depth or model in visited:
                return
            visited.add(model)
            for field in model._meta.get_fields():
                field_type = get_field_type(field)
                # Прямые фильтруемые поля
                if field_type:
                    full_path = f"{path}__{field.name}" if path else field.name
                    if any(exclude in full_path for exclude in excluded_substrings):
                        continue
                    if depth == 0:
                        fields.append({
                            "path": f"employees__{full_path}",
                            "type": field_type,
                            "name": model._meta.verbose_name,
                            # "one_to_many": False,
                            # "depth": depth
                            "model": model.__name__,
                            "app": model._meta.app_label,
                        })
                    else:
                        fields.append({
                            "path": full_path,
                            "type": field_type,
                            "name": model._meta.verbose_name,
                            # "one_to_many": False,
                            # "depth": depth
                            "model": model.__name__,
                            "app": model._meta.app_label,
                        })

                # Прямые связи (ForeignKey, OneToOne)
                elif isinstance(field, (ForeignKey, OneToOneField)):
                    related_model = field.related_model
                    new_path = f"{path}__{field.name}" if path else field.name
                    walk(related_model, new_path, depth + 1, visited.copy())

                # Обратные связи (ManyToOneRel)
                elif isinstance(field, ManyToOneRel):
                    related_model = field.related_model
                    related_name = field.get_accessor_name()
                    new_path = f"{path}__{related_name}" if path else related_name
                    walk(related_model, new_path, depth + 1, visited.copy())

        walk(root_model)
        cache.set(cache_key, fields, timeout=60 * 60 * 1)  # 1h
    return fields


def parse_or_filter_groups(request_items):
    grouped = {}
    for key, value in request_items:
        match = re.match(r"^f__(\d+)_(\d+)__(.+)$", key)
        if not match:
            continue
        g_index, r_index, field_key = match.groups()
        grouped.setdefault(int(g_index), {}).setdefault(int(r_index), {})[field_key] = value

    result = []
    for group_rows in grouped.values():
        group = []
        for row_data in group_rows.values():
            field = row_data.get("field")
            operator = row_data.get("operator")
            value = row_data.get("value", "")
            value_from = row_data.get("value_from", "")
            value_to = row_data.get("value_to", "")

            group.append({
                "field": field,
                "operator": operator,
                "value": value,
                "value_from": value_from,
                "value_to": value_to,
            })
        result.append(group)
    return result


def get_relations_rows(employee, field=None):
    from zoneinfo import ZoneInfo
    tz_la = ZoneInfo("America/Los_Angeles")
    relations_rows = {}
    # params = [field] if field else RELATIONS_PARAMS
    if isinstance(field, list):
        params = field
    elif field:
        params = [field]
    else:
        params = RELATIONS_PARAMS

    for param in params:
        if param == "FireCrew":
            relations_rows[param] = employee.fire_crew.name if employee.fire_crew else ""

        if param == "MSPA issue":
            entry = employee.mspa[0] if employee.mspa else None
            relations_rows[param] = entry.issue_date.strftime("%m/%d/%Y") if entry and entry.issue_date else ""

        if param == "MSPA exp":
            entry = employee.mspa[0] if employee.mspa else None
            relations_rows[param] = entry.expiration_date.strftime("%m/%d/%Y") if entry and entry.expiration_date else ""

        if param == "MSPA number":
            entry = employee.mspa[0] if employee.mspa else None
            relations_rows[param] = entry.MSPA_number if entry else ""

        if param == "Driver's License Exp":
            entry = employee.identification_documents_dl[0] if employee.identification_documents_dl else None
            relations_rows[param] = entry.expiration_date.strftime("%m/%d/%Y") if entry and entry.expiration_date else ""

        if param == "Dispatch Call Status":
            entry = employee.dispatching_status[0] if employee.dispatching_status else None
            label, _ = DispatchStatus.get_label_and_color(entry.dispatch_status) if entry and entry.dispatch_status else (None, None)
            relations_rows[param] = label or ""

        if param == "Dispatch Date":
            entry = employee.dispatching_status[0] if employee.dispatching_status else None
            relations_rows[param] = entry.date.astimezone(tz_la).strftime("%m/%d/%Y %H:%M") if entry and entry.date else ""

        if param == "Dispatch Category":
            entry = employee.dispatching_status[0] if employee.dispatching_status else None
            relations_rows[param] = entry.dispatch_category if entry and entry.dispatch_category else ""

        if param == "Dispatch ETA":
            entry = employee.dispatching_status[0] if employee.dispatching_status else None
            relations_rows[param] = entry.ETA.astimezone(tz_la).strftime("%m/%d/%Y %H:%M") if entry and entry.ETA else ""

        if param == "Manifest":
            entry = employee.manifest_entries[0] if employee.manifest_entries else None
            relations_rows[param] = entry.date.strftime("%m/%d/%Y") if entry and entry.date else ""

        if param == "Drug Test Date":
            entry = employee.drug_test[0] if employee.drug_test else None
            relations_rows[param] = entry.date.strftime("%m/%d/%Y") if entry and entry.date else ""

        if param == "Drug Test Result":
            entry = employee.drug_test[0] if employee.drug_test else None
            relations_rows[param] = entry.result if entry and entry.result else ""

        if param == "Nomex In Date":
            entry = employee.nomex_checkin[0] if employee.nomex_checkin else None
            relations_rows[param] = entry.date.strftime("%m/%d/%Y") if entry and entry.date else ""

        if param == "Nomex In Pants":
            entry = employee.nomex_checkin[0] if employee.nomex_checkin else None
            relations_rows[param] = entry.pants_serial_number if entry and entry.pants_serial_number else ""

        if param == "Nomex In Shirt":
            entry = employee.nomex_checkin[0] if employee.nomex_checkin else None
            relations_rows[param] = entry.shirt_serial_number if entry and entry.shirt_serial_number else ""

        if param == "Nomex Out Date":
            entry = employee.nomex_checkout[0] if employee.nomex_checkout else None
            relations_rows[param] = entry.date.strftime("%m/%d/%Y") if entry and entry.date else ""

        if param == "Nomex Out Pants":
            entry = employee.nomex_checkout[0] if employee.nomex_checkout else None
            relations_rows[param] = entry.pants_serial_number if entry and entry.pants_serial_number else ""

        if param == "Nomex Out Shirt":
            entry = employee.nomex_checkout[0] if employee.nomex_checkout else None
            relations_rows[param] = entry.shirt_serial_number if entry and entry.shirt_serial_number else ""

        if param == "Employee Packet Name":
            entry = employee.employment_packet[0] if employee.employment_packet else None
            relations_rows[param] = entry.packet_name if entry and entry.packet_name else ""

        if param == "Employee Packet Sent":
            entry = employee.employment_packet[0] if employee.employment_packet else None
            relations_rows[param] = entry.date_sent.strftime("%m/%d/%Y") if entry and entry.date_sent else ""

        if param == "Employee Packet Signed":
            entry = employee.employment_packet[0] if employee.employment_packet else None
            relations_rows[param] = entry.date_signed.strftime("%m/%d/%Y") if entry and entry.date_signed else ""

        if param == "IQC Pack Test":
            entry = employee.IQC_card[0] if employee.IQC_card else None
            relations_rows[param] = entry.pack_test if entry and entry.pack_test else ""

        if param == "IQC Position":
            entry = employee.IQC_card[0] if employee.IQC_card else None
            relations_rows[param] = entry.position if entry and entry.position else ""

        if param == "IQC Date":
            entry = employee.IQC_card[0] if employee.IQC_card else None
            relations_rows[param] = entry.date.strftime("%m/%d/%Y") if entry and entry.date else ""

        if param == "Availability status":
            entry = employee.availability[0] if employee.availability else None
            relations_rows[param] = AvailabilityStatus.get_status_value(entry.availability_status) if entry and entry.availability_status else ""

        if param == "Availability location":
            entry = employee.availability[0] if employee.availability else None
            relations_rows[param] = entry.location if entry and entry.location else ""

        if param == "Availability travel_time":
            entry = employee.availability[0] if employee.availability else None
            relations_rows[param] = entry.travel_time if entry and entry.travel_time else ""

        if param == "Current Assigned Date":
            entry = employee.current_assigned[0] if employee.current_assigned else None
            relations_rows[param] = entry.date.strftime("%m/%d/%Y") if entry and entry.date else ""

        if param == "Rate Of Pay Base":
            entry = employee.rate_of_pay[0] if employee.rate_of_pay else None
            relations_rows[param] = entry.base_rate if entry and entry.base_rate else ""

        if param == "Rate Of Pay Bonus":
            entry = employee.rate_of_pay[0] if employee.rate_of_pay else None
            relations_rows[param] = entry.bonus_rate if entry and entry.bonus_rate else ""

        if param == "Rate Of Pay Office":
            entry = employee.rate_of_pay[0] if employee.rate_of_pay else None
            relations_rows[param] = entry.office_rate if entry and entry.office_rate else ""

        if param == "Student Test Score":
            entry = employee.student[0] if employee.student else None
            relations_rows[param] = entry.test_score if entry and entry.test_score else ""

        if param == "Student Class":
            entry = employee.student[0] if employee.student else None
            relations_rows[param] = entry.training_class.date.strftime("%m/%d/%Y") if entry and entry.training_class and entry.training_class.date else ""

        if param == "Student Course":
            entry = employee.student[0] if employee.student else None
            relations_rows[
                param] = entry.training_class.course.training_type.name if entry and entry.training_class and entry.training_class.course and entry.training_class.course.training_type else ""

        if param == "Last modified name":
            relations_rows[param] = employee.last_modified_name

        if param == "First Last name":
            relations_rows[param] = employee.first_last_name

        if param == "Modified time in exc":
            relations_rows[param] = employee.last_modified_time.astimezone(tz_la).strftime("%m/%d/%Y %H:%M") if employee.last_modified_time else ""

        if param == "Created in exc":
            relations_rows[param] = employee.datetime_created.astimezone(tz_la).strftime("%m/%d/%Y %H:%M") if employee.datetime_created else ""

        if param == "Created":
            relations_rows[param] = employee.created_at.astimezone(tz_la).strftime("%m/%d/%Y %H:%M") if employee.created_at else ""

        if param == "Updated":
            relations_rows[param] = employee.updated_at.astimezone(tz_la).strftime("%m/%d/%Y %H:%M") if employee.updated_at else ""

    return relations_rows


def get_employees_all_prefetch_related():
    return Employees.objects.prefetch_related(
        Prefetch(
            "employees_parameters_entries",
            queryset=Employees_Parameters.objects.select_related("contacts_prop"),
            to_attr="parameters"
        ),
        Prefetch(
            "mspa_entries",
            queryset=MSPA.objects.order_by("-updated_at"),
            to_attr="mspa"
        ),
        Prefetch(
            "identification_documents_entries",
            queryset=IdentificationDocuments.objects.filter(type=IdentificationDocumentsType.DL.name).order_by("-updated_at"),
            to_attr="identification_documents_dl"
        ),
        Prefetch(
            "dispatching_status_entries",
            queryset=DispatchingStatus.objects.order_by("-updated_at"),
            to_attr="dispatching_status"
        ),
        Prefetch(
            "company_manifest_entries",
            queryset=CompanyManifest.objects.order_by("-updated_at"),
            to_attr="manifest_entries"
        ),
        Prefetch(
            "drug_test_entries",
            queryset=DrugTest.objects.order_by("-updated_at"),
            to_attr="drug_test"
        ),
        Prefetch(
            "nomex_checkout_entries",
            queryset=NomexCheckOut.objects.order_by("-updated_at"),
            to_attr="nomex_checkout"
        ),
        Prefetch(
            "nomex_checkin_entries",
            queryset=NomexCheckIn.objects.order_by("-updated_at"),
            to_attr="nomex_checkin"
        ),
        Prefetch(
            "employment_packet_entries",
            queryset=EmploymentPacket.objects.order_by("-updated_at"),
            to_attr="employment_packet"
        ),
        Prefetch(
            "IQC_card_entries",
            queryset=IQCCard.objects.order_by("-updated_at"),
            to_attr="IQC_card"
        ),
        # Prefetch(
        #     "interaction_entries",
        #     queryset=Interaction.objects.order_by("-updated_at"),
        #     to_attr="interaction"
        # ),
        # Prefetch(
        #     "task_book_entries",
        #     queryset=TaskBook.objects.order_by("-updated_at"),
        #     to_attr="task_book"
        # ),
        Prefetch(
            "availability_entries",
            queryset=Availability.objects.order_by("-updated_at"),
            to_attr="availability"
        ),
        Prefetch(
            "current_assigned_entries",
            queryset=CurrentAssigned.objects.order_by("-updated_at"),
            to_attr="current_assigned"
        ),
        Prefetch(
            "rate_of_pay_entries",
            queryset=RateOfPay.objects.order_by("-updated_at"),
            to_attr="rate_of_pay"
        ),
        # Prefetch(
        #     "fire_run_entries",
        #     queryset=FireRun.objects.order_by("-updated_at"),
        #     to_attr="fire_run"
        # ),
        Prefetch(
            "student_entries",
            queryset=Student.objects.order_by("-updated_at"),
            to_attr="student"
        ),
    )


def get_relation_param_to_annotation():
    relation_param_to_annotation = {
        "FireCrew": None,
        "Created": None,
        "Last modified name": None,
        "Modified time in exc": None,
        "Created in exc": None,
        "Updated": None,
        "first_name": None,
        "First Last name": None,
        "Driver's License Exp": ("dl_exp", Subquery(
            IdentificationDocuments.objects.filter(employee=OuterRef("pk"), type=IdentificationDocumentsType.DL.name).order_by("-updated_at").values(
                "expiration_date")[:1],
            output_field=DateField())),

        "MSPA issue": ("mspa_issue", Subquery(MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("issue_date")[:1],
                                              output_field=DateField())),
        "MSPA exp": ("mspa_exp", Subquery(MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("expiration_date")[:1],
                                          output_field=DateField())),
        "MSPA number": ("mspa_number", Subquery(MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("MSPA_number")[:1],
                                                output_field=CharField())),


        "Dispatch Call Status": ("dispatch_status", Subquery(
            DispatchingStatus.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("dispatch_status")[:1],
            output_field=CharField())),
        "Dispatch Date": ("dispatch_date",
                          Subquery(DispatchingStatus.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                                   output_field=DateField())),
        "Dispatch Category": ("dispatch_category", Subquery(
            DispatchingStatus.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("dispatch_category")[:1],
            output_field=CharField())),
        "Dispatch ETA": ("dispatch_eta",
                         Subquery(DispatchingStatus.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("ETA")[:1],
                                  output_field=DateField())),

        "Manifest": ("manifest_date",
                     Subquery(CompanyManifest.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                              output_field=DateField())),

        "Drug Test Date": ("drug_test_date",
                           Subquery(DrugTest.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                                    output_field=DateField())),
        "Drug Test Result": ("drug_test_result",
                             Subquery(DrugTest.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("result")[:1],
                                      output_field=CharField())),

        "Nomex In Date": ("nomex_in_date",
                          Subquery(NomexCheckIn.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                                   output_field=DateField())),
        "Nomex In Pants": ("nomex_in_pants", Subquery(
            NomexCheckIn.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("pants_serial_number")[:1],
            output_field=CharField())),
        "Nomex In Shirt": ("nomex_in_shirt", Subquery(
            NomexCheckIn.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("shirt_serial_number")[:1],
            output_field=CharField())),

        "Nomex Out Date": ("nomex_out_date",
                           Subquery(NomexCheckOut.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                                    output_field=DateField())),
        "Nomex Out Pants": ("nomex_out_pants", Subquery(
            NomexCheckOut.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("pants_serial_number")[:1],
            output_field=CharField())),
        "Nomex Out Shirt": ("nomex_out_shirt", Subquery(
            NomexCheckOut.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("shirt_serial_number")[:1],
            output_field=CharField())),

        "Employee Packet Name": ("packet_name", Subquery(
            EmploymentPacket.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("packet_name")[:1],
            output_field=CharField())),
        "Employee Packet Sent": ("packet_sent", Subquery(
            EmploymentPacket.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date_sent")[:1],
            output_field=DateField())),
        "Employee Packet Signed": ("packet_signed", Subquery(
            EmploymentPacket.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date_signed")[:1],
            output_field=DateField())),

        "IQC Pack Test": ("iqc_pack_test",
                          Subquery(IQCCard.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("pack_test")[:1],
                                   output_field=CharField())),
        "IQC Position": ("iqc_position",
                         Subquery(IQCCard.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("position")[:1],
                                  output_field=CharField())),
        "IQC Date": ("iqc_date", Subquery(IQCCard.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                                          output_field=DateField())),

        "Availability status": ("availability_status", Subquery(
            Availability.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("availability_status")[:1],
            output_field=CharField())),

        "Availability location": ("availability_location", Subquery(
            Availability.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("location")[:1],
            output_field=CharField())),

        "Availability travel_time": ("availability_travel_time", Subquery(
            Availability.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("travel_time")[:1],
            output_field=FloatField())),

        "Current Assigned Date": ("assigned_date",
                                  Subquery(CurrentAssigned.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("date")[:1],
                                           output_field=DateField())),

        "Rate Of Pay Base": ("rate_base",
                             Subquery(RateOfPay.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("base_rate")[:1],
                                      output_field=FloatField())),
        "Rate Of Pay Bonus": ("rate_bonus",
                              Subquery(RateOfPay.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("bonus_rate")[:1],
                                       output_field=FloatField())),
        "Rate Of Pay Office": ("rate_office",
                               Subquery(RateOfPay.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("office_rate")[:1],
                                        output_field=FloatField())),

        "Student Test Score": ("student_score",
                               Subquery(Student.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("test_score")[:1],
                                        output_field=FloatField())),
        "Student Class": ("student_class_date",
                          Subquery(Student.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("training_class__date")[:1],
                                   output_field=DateField())),
        "Student Course": ("student_course_name", Subquery(
            Student.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("training_class__course__training_type__name")[:1],
            output_field=CharField())),
    }

    return relation_param_to_annotation


def get_order_employees_related(employees_qs, order_column_name, order_dir):
    if order_column_name == "id":
        return employees_qs.order_by("-id" if order_dir == "desc" else "id")

    if order_column_name == "First Last name":
        return employees_qs.order_by("-first_name" if order_dir == "desc" else "first_name")

    if order_column_name == "FireCrew":
        return employees_qs.order_by("-fire_crew__name" if order_dir == "desc" else "fire_crew__name")

    if order_column_name == "Created":
        return employees_qs.order_by("-created_at" if order_dir == "desc" else "created_at")

    if order_column_name == "Last modified name":
        return employees_qs.order_by("-last_modified_name" if order_dir == "desc" else "last_modified_name")

    if order_column_name == "Modified time in exc":
        return employees_qs.order_by("-last_modified_time" if order_dir == "desc" else "last_modified_time")

    if order_column_name == "Created in exc":
        return employees_qs.order_by("-datetime_created" if order_dir == "desc" else "datetime_created")

    if order_column_name == "Updated":
        return employees_qs.order_by("-updated_at" if order_dir == "desc" else "updated_at")

    if order_column_name == "MSPA issue":
        return employees_qs.order_by("mspa_issue" if order_dir == "desc" else "-mspa_issue")

    if order_column_name == "MSPA exp":
        return employees_qs.order_by("mspa_exp" if order_dir == "desc" else "-mspa_exp")

    if order_column_name == "MSPA number":
        return employees_qs.order_by("mspa_number" if order_dir == "desc" else "-mspa_number")

    if order_column_name == "Driver's License Exp":
        return employees_qs.order_by("dl_exp" if order_dir == "desc" else "-dl_exp")

    if order_column_name == "Dispatch Call Status":
        return employees_qs.order_by("dispatch_status" if order_dir == "desc" else "-dispatch_status")

    if order_column_name == "Dispatch Date":
        return employees_qs.order_by("dispatch_date" if order_dir == "desc" else "-dispatch_date")

    if order_column_name == "Dispatch Category":
        return employees_qs.order_by("dispatch_category" if order_dir == "desc" else "-dispatch_category")

    if order_column_name == "Dispatch ETA":
        return employees_qs.order_by("dispatch_eta" if order_dir == "desc" else "-dispatch_eta")

    if order_column_name == "Manifest":
        return employees_qs.order_by("manifest_date" if order_dir == "desc" else "-manifest_date")

    if order_column_name == "Drug Test Date":
        return employees_qs.order_by("drug_test_date" if order_dir == "desc" else "-drug_test_date")

    if order_column_name == "Drug Test Result":
        return employees_qs.order_by("drug_test_result" if order_dir == "desc" else "-drug_test_result")

    if order_column_name == "Nomex In Date":
        return employees_qs.order_by("nomex_in_date" if order_dir == "desc" else "-nomex_in_date")

    if order_column_name == "Nomex In Pants":
        return employees_qs.order_by("nomex_in_pants" if order_dir == "desc" else "-nomex_in_pants")

    if order_column_name == "Nomex In Shirt":
        return employees_qs.order_by("nomex_in_shirt" if order_dir == "desc" else "-nomex_in_shirt")

    if order_column_name == "Nomex Out Date":
        return employees_qs.order_by("nomex_out_date" if order_dir == "desc" else "-nomex_out_date")

    if order_column_name == "Nomex Out Pants":
        return employees_qs.order_by("nomex_out_pants" if order_dir == "desc" else "-nomex_out_pants")

    if order_column_name == "Nomex Out Shirt":
        return employees_qs.order_by("nomex_out_shirt" if order_dir == "desc" else "-nomex_out_shirt")

    if order_column_name == "Employee Packet Name":
        return employees_qs.order_by("packet_name" if order_dir == "desc" else "-packet_name")

    if order_column_name == "Employee Packet Sent":
        return employees_qs.order_by("packet_sent" if order_dir == "desc" else "-packet_sent")

    if order_column_name == "Employee Packet Signed":
        return employees_qs.order_by("packet_signed" if order_dir == "desc" else "-packet_signed")

    if order_column_name == "IQC Pack Test":
        return employees_qs.order_by("iqc_pack_test" if order_dir == "desc" else "-iqc_pack_test")

    if order_column_name == "IQC Position":
        return employees_qs.order_by("iqc_position" if order_dir == "desc" else "-iqc_position")

    if order_column_name == "IQC Date":
        return employees_qs.order_by("iqc_date" if order_dir == "desc" else "-iqc_date")

    if order_column_name == "Availability status":
        return employees_qs.order_by("availability_status" if order_dir == "desc" else "-availability_status")

    if order_column_name == "Availability location":
        return employees_qs.order_by("availability_location" if order_dir == "desc" else "-availability_location")

    if order_column_name == "Availability travel_time":
        return employees_qs.order_by("availability_travel_time" if order_dir == "desc" else "-availability_travel_time")

    if order_column_name == "Current Assigned Date":
        return employees_qs.order_by("assigned_date" if order_dir == "desc" else "-assigned_date")

    if order_column_name == "Rate Of Pay Base":
        return employees_qs.order_by("rate_base" if order_dir == "desc" else "-rate_base")

    if order_column_name == "Rate Of Pay Bonus":
        return employees_qs.order_by("rate_bonus" if order_dir == "desc" else "-rate_bonus")

    if order_column_name == "Rate Of Pay Office":
        return employees_qs.order_by("rate_office" if order_dir == "desc" else "-rate_office")

    if order_column_name == "Student Test Score":
        return employees_qs.order_by("student_score" if order_dir == "desc" else "-student_score")

    if order_column_name == "Student Class":
        return employees_qs.order_by("student_class_date" if order_dir == "desc" else "-student_class_date")

    if order_column_name == "Student Course":
        return employees_qs.order_by("student_course_name" if order_dir == "desc" else "-student_course_name")

    return employees_qs.order_by("-sorted_param" if order_dir == "desc" else "sorted_param")


@method_decorator(staff_member_required, name="dispatch")
class EmployeesTableView(View):
    def get(self, request, *args, **kwargs):
        query_string = urlencode(list(request.GET.lists()), doseq=True)
        f_name = request.GET.get("f_name", None)
        url = reverse("employees_table_data")
        type_param = Type.EMPLOYEES_AJAX.name
        title = "Employees"

        if f_name:
            title = f"{title}, filter: {f_name}"

        all_params = EmployeesService.get_fields_for_employee_table(user=request.user, type_param=type_param)
        all_columns = ["-"] + all_params
        not_editable_fields = ["id", "-"]
        # not_editable_fields = ["id", "-"] + RELATIONS_PARAMS

        if query_string:
            url = f"{url}?{query_string}"

        return render(
            request,
            "admin/employees_table/employees_table.html",
            {
                "url": url,
                "title": title,
                "columns": all_columns,
                "grouped_fields": get_cached_grouped_fields(),
                "value_suggestions": get_value_suggestions(),
                "not_editable_fields": not_editable_fields,
            }
        )


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class EmployeesTableData(View):
    def dispatch(self, request, *args, **kwargs):
        type_param = request.GET.get("type", None)
        try:
            draw = int(request.POST.get("draw", 1))
            start = int(request.POST.get("start", 0))  # Сдвиг для пагинации
            length = int(request.POST.get("length", 10))  # Кол-во записей на странице
            # search_value = request.POST.get("search[value]", "").strip()
            order_column_index = int(request.POST.get("order[0][column]", 0))
            order_dir = request.POST.get("order[0][dir]", None)

            # ___
            or_filter_groups = parse_or_filter_groups(request.GET.items())

            if not type_param:
                type_param = Type.EMPLOYEES_AJAX.name
            all_params = EmployeesService.get_fields_for_employee_table(user=request.user, type_param=type_param)

            if order_column_index is not None and order_dir is not None:
                all_columns = ["id"] + all_params + RELATIONS_PARAMS
                order_column_name = all_columns[order_column_index]
                print("order_column_index", order_column_index)
                print("order_column_name", order_column_name)
                print("order_dir", order_dir)

                relation_param_to_annotation = get_relation_param_to_annotation()

                employees_qs = get_employees_all_prefetch_related()

                # Для привязки анотаций связанных таблиц, по которым мы хотим сделать ордер
                if order_column_name in relation_param_to_annotation and relation_param_to_annotation[order_column_name]:
                    alias, annotation = relation_param_to_annotation[order_column_name]
                    employees_qs = employees_qs.annotate(**{alias: annotation})

                # Для ордера по полям из таблицы параметров
                if order_column_name not in relation_param_to_annotation:
                    # Получаем тип параметра напрямую
                    param_type_subquery = Contacts_Prop.objects.filter(
                        property_name=order_column_name
                    ).values("property_type")[:1]

                    # Подзапрос для получения значения
                    value_subquery = Employees_Parameters.objects.filter(
                        employee=OuterRef("pk"),
                        contacts_prop__property_name=order_column_name
                    ).values("value")[:1]

                    # Подзапрос для получения даты
                    value_date_subquery = Employees_Parameters.objects.filter(
                        employee=OuterRef("pk"),
                        contacts_prop__property_name=order_column_name
                    ).values("value_date")[:1]

                    # Выбираем, по чему сортировать — по строке или по дате
                    employees_qs = employees_qs.annotate(
                        param_type=Subquery(param_type_subquery),
                        sorted_param=Case(
                            When(param_type="SystemTime", then=Subquery(value_date_subquery)),
                            default=Subquery(value_subquery),
                            output_field=DateField()  # для строк, можно заменить на DateField для дат, если надо
                        )
                    )

                employees_qs = get_order_employees_related(employees_qs, order_column_name, order_dir)

            else:
                print("order_by", "-updated_at")
                employees_qs = get_employees_all_prefetch_related()
                employees_qs = employees_qs.order_by("-updated_at")

            column_filters = {}
            for i in range(len(request.POST)):
                column_name_key = f"columns[{i}][search][value]"
                if column_name_key in request.POST and request.POST[column_name_key].strip():
                    column_filters[i] = request.POST[column_name_key].strip()

            if column_filters:
                print("column_filters", column_filters)
                search_filters = Q()
                all_columns = ["id"] + all_params + RELATIONS_PARAMS  # Все поля таблицы

                relation_map = get_relation_param_to_annotation()

                for col_index, filter_value in column_filters.items():
                    if col_index < len(all_columns):
                        column_name = all_columns[col_index]
                        print("search_by", column_name)

                        if column_name in [
                            "id",
                            "Created",
                            "Last modified name",
                            "Modified time in exc",
                            "Created in exc",
                            "Updated"
                        ]:
                            if column_name == "Updated":
                                employees_qs = employees_qs.annotate(updated_at_str=Cast("updated_at", output_field=CharField()))
                                search_filters &= Q(updated_at_str__icontains=filter_value)
                            elif column_name == "Created":
                                employees_qs = employees_qs.annotate(created_at_str=Cast("created_at", output_field=CharField()))
                                search_filters &= Q(created_at_str__icontains=filter_value)
                            elif column_name == "Last modified name":
                                search_filters &= Q(last_modified_name__icontains=filter_value)
                            elif column_name == "Modified time in exc":
                                employees_qs = employees_qs.annotate(last_modified_time_str=Cast("created_at", output_field=CharField()))
                                search_filters &= Q(last_modified_time_str__icontains=filter_value)
                            elif column_name == "Created in exc":
                                employees_qs = employees_qs.annotate(datetime_created_str=Cast("datetime_created", output_field=CharField()))
                                search_filters &= Q(datetime_created_str__icontains=filter_value)
                            else:
                                search_filters &= Q(**{f"{column_name}__icontains": filter_value})

                        # Поиск по связанным таблицам
                        elif column_name in relation_map:
                            alias, annotation = relation_map[column_name]
                            if alias and annotation:
                                employees_qs = employees_qs.annotate(**{alias: annotation})
                                search_filters &= Q(**{f"{alias}__icontains": filter_value})
                        # Поиск по таблице с параметрами
                        else:
                            search_filters &= Q(
                                employees_parameters_entries__contacts_prop__property_name=column_name,
                                employees_parameters_entries__value__icontains=filter_value
                            )

                employees_qs = employees_qs.filter(search_filters).distinct()

            # Custom filters
            # Фильтрация по указанному полю
            employees_qs = apply_all_filters_with_or(employees_qs, or_filter_groups)

            # print("employees_qs", employees_qs.query)

            total_records = Employees.objects.count()
            filtered_records = employees_qs.count()
            employees_qs = employees_qs[start:start + length]

            data = []
            for employee in employees_qs:
                url_edit = reverse("admin:%s_%s_change" % (Employees._meta.app_label, Employees._meta.model_name), args=[employee.id])
                link_edit = format_html("<a href='{}' target='_blank' rel='noreferrer noopener'>{}</a>", url_edit, employee.name or "-")
                row = {
                    "id": employee.id,
                    "-": link_edit,
                }

                param_dict = {p.contacts_prop.property_name: p.value for p in employee.parameters}
                for param in all_params:
                    row[param] = param_dict.get(param, "")

                # relations_rows = get_relations_rows(employee)
                # row.update(relations_rows)
                relations_rows = get_relations_rows(employee, field=None)
                filtered_relations = {k: v for k, v in relations_rows.items() if k in all_params}
                row.update(filtered_relations)

                data.append(row)

            response = {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": filtered_records,
                "data": data,
                "not_editable_fields": ["id", "-"] + RELATIONS_PARAMS
            }

            return JsonResponse(response)

        except Exception as e:
            # print(str(e))
            print(traceback.format_exc())
            return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt  # Отключает CSRF для тестов (можно передавать CSRF-токен в `POST`)
def update_employee_parameter(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)

    employee_id = request.POST.get("id")
    param_name = request.POST.get("param_name")
    param_value = request.POST.get("param_value")

    try:
        contacts_prop_obj = Contacts_Prop.objects.get(property_name=param_name)
        # param, created = Employees_Parameters.objects.get_or_create(
        #     employee_id=employee_id,
        #     contacts_prop=contacts_prop_obj,
        #     # contacts_prop__property_name=param_name,
        #     defaults={
        #         # "contacts_prop__property_name": param_name,
        #         "contacts_prop": contacts_prop_obj,
        #         "value": param_value
        #     }
        # )
        #
        # if not created:
        #     param.value = param_value
        #     param.save()

        employee = Employees.objects.get(id=employee_id)
        # employee.last_modified_time = datetime.now().astimezone()
        employee.last_modified_name = request.user.username
        employee.save()

        # Конеченное место для сохранения и отправления в Exchange, но я уже устал и надо "быстро и срочно"
        employees_service = EmployeesService()
        employees_service.set_contact(employee_obj=employee)
        employees_service.set_contact_parameters(contacts_prop_obj, param_value)
        employees_service.do_update_or_create_contact_parameters(modified_by=request.user.username)
        changed_parameters = employees_service.get_all_changed_parameters_obj()

        # отправка в Exchange
        ExchangeApiService.update_exc_contact_by_id_with_data(contact_exc_id=employee.contact_id, data={param_name: param_value})

        # print("changed_parameters", changed_parameters)
        if changed_parameters and len(changed_parameters) > 0:
            from synchronization.services.SyncInstantService import SyncInstantService
            SyncInstantService.handle_changed_properties_exchange(employee_obj=employee, changed_properties_exchange=changed_parameters)

        created = False
        return JsonResponse({"status": "success", "message": "updated" if not created else "created"})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})
