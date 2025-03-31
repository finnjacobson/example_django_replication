import traceback
from urllib.parse import urlencode

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models.functions import Cast
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Prefetch, OuterRef, Subquery, Q, Case, When, DateField, CharField, FloatField

from company.models import *
from company.services.EmployeesService import EmployeesService
from company.utils.filters_emp import apply_employee_filters_all_str, apply_employee_filters_all_date
from exchange.models import Contacts_Prop
from exchange.services.ExchangeApiService import ExchangeApiService

relations_params = [
    "First Last name",
    "FireCrew",
    "MSPA issue",
    "MSPA exp",
    "MSPA number",
    "Driver's License Exp",
    "Dispatch Call Status",
    "Dispatch Date",
    "Dispatch Category",
    "Dispatch ETA",
    "Manifest",
    "Drug Test Date",
    "Drug Test Result",
    "Nomex In Date",
    "Nomex In Pants",
    "Nomex In Shirt",
    "Nomex Out Date",
    "Nomex Out Pants",
    "Nomex Out Shirt",
    "Employee Packet Name",
    "Employee Packet Sent",
    "Employee Packet Signed",
    "IQC Pack Test",
    "IQC Position",
    "IQC Date",
    "Availability status",
    "Availability location",
    "Availability travel_time",
    "Current Assigned Date",
    "Rate Of Pay Base",
    "Rate Of Pay Bonus",
    "Rate Of Pay Office",
    "Student Test Score",
    "Student Class",
    "Student Course",
    "Updated",
    "Created",
    "Last modified name",
    "Modified time in exc",
    "Created in exc",
]


def get_str_filters(field_str, filter_str, filter_operators):
    str_filters = []
    for field, value, operator in zip(field_str, filter_str, filter_operators):
        if all([field, operator]):
            str_filters.append({"field": field, "value": value, "operator": operator})
    return str_filters

def get_date_filters(field_date, filter_from, filter_to):
    date_filters = []
    for field, from_val, to_val in zip(field_date, filter_from, filter_to):
        if field and (from_val or to_val):
            date_filters.append({"field": field, "from": from_val or None, "to": to_val or None})
    return date_filters

def get_relations_rows(employee, field=None):
    relations_rows = {}
    params = [field] if field else relations_params

    for param in params:

        if param == "FireCrew":
            relations_rows[param] = employee.fire_crew.name if employee.fire_crew else None

        if param == "MSPA issue":
            relation_entry = employee.mspa[0] if employee.mspa else None
            relations_rows[param] = relation_entry.issue_date if relation_entry else ""

        if param == "MSPA exp":
            relation_entry = employee.mspa[0] if employee.mspa else None
            relations_rows[param] = relation_entry.expiration_date if relation_entry else ""

        if param == "MSPA number":
            relation_entry = employee.mspa[0] if employee.mspa else None
            relations_rows[param] = relation_entry.MSPA_number if relation_entry else ""

        if param == "Driver's License Exp":
            relation_entry = employee.identification_documents[0] if employee.identification_documents else None
            relations_rows[param] = relation_entry.expiration_date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.expiration_date else ""

        if param == "Dispatch Call Status":
            relation_entry = employee.dispatching_status[0] if employee.dispatching_status else None
            label, color = DispatchStatus.get_label_and_color(relation_entry.dispatch_status) if relation_entry and relation_entry.dispatch_status else (
            None, None)
            relations_rows[param] = label

        if param == "Dispatch Date":
            relation_entry = employee.dispatching_status[0] if employee.dispatching_status else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Dispatch Category":
            relation_entry = employee.dispatching_status[0] if employee.dispatching_status else None
            relations_rows[param] = relation_entry.dispatch_category if relation_entry and relation_entry.dispatch_category else ""

        if param == "Dispatch ETA":
            relation_entry = employee.dispatching_status[0] if employee.dispatching_status else None
            relations_rows[param] = relation_entry.ETA.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.ETA else ""

        if param == "Manifest":
            relation_entry = employee.manifest_entries[0] if employee.manifest_entries else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Drug Test Date":
            relation_entry = employee.drug_test[0] if employee.drug_test else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Drug Test Result":
            relation_entry = employee.drug_test[0] if employee.drug_test else None
            relations_rows[param] = relation_entry.result if relation_entry and relation_entry.result else ""

        if param == "Nomex In Date":
            relation_entry = employee.nomex_checkin[0] if employee.nomex_checkin else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Nomex In Pants":
            relation_entry = employee.nomex_checkin[0] if employee.nomex_checkin else None
            relations_rows[param] = relation_entry.pants_serial_number if relation_entry and relation_entry.pants_serial_number else ""

        if param == "Nomex In Shirt":
            relation_entry = employee.nomex_checkin[0] if employee.nomex_checkin else None
            relations_rows[param] = relation_entry.shirt_serial_number if relation_entry and relation_entry.shirt_serial_number else ""

        if param == "Nomex Out Date":
            relation_entry = employee.nomex_checkout[0] if employee.nomex_checkout else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Nomex Out Pants":
            relation_entry = employee.nomex_checkout[0] if employee.nomex_checkout else None
            relations_rows[param] = relation_entry.pants_serial_number if relation_entry and relation_entry.pants_serial_number else ""

        if param == "Nomex Out Shirt":
            relation_entry = employee.nomex_checkout[0] if employee.nomex_checkout else None
            relations_rows[param] = relation_entry.shirt_serial_number if relation_entry and relation_entry.shirt_serial_number else ""

        if param == "Employee Packet Name":
            relation_entry = employee.employment_packet[0] if employee.employment_packet else None
            relations_rows[param] = relation_entry.packet_name if relation_entry and relation_entry.packet_name else ""

        if param == "Employee Packet Sent":
            relation_entry = employee.employment_packet[0] if employee.employment_packet else None
            relations_rows[param] = relation_entry.date_sent.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date_sent else ""

        if param == "Employee Packet Signed":
            relation_entry = employee.employment_packet[0] if employee.employment_packet else None
            relations_rows[param] = relation_entry.date_signed.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date_signed else ""

        if param == "IQC Pack Test":
            relation_entry = employee.IQC_card[0] if employee.IQC_card else None
            relations_rows[param] = relation_entry.pack_test if relation_entry and relation_entry.pack_test else ""

        if param == "IQC Position":
            relation_entry = employee.IQC_card[0] if employee.IQC_card else None
            relations_rows[param] = relation_entry.position if relation_entry and relation_entry.position else ""

        if param == "IQC Date":
            relation_entry = employee.IQC_card[0] if employee.IQC_card else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Availability status":
            relation_entry = employee.availability[0] if employee.availability else None
            relations_rows[param] = AvailabilityStatus.get_status_value(
                relation_entry.availability_status) if relation_entry and relation_entry.availability_status else ""

        if param == "Availability location":
            relation_entry = employee.availability[0] if employee.availability else None
            relations_rows[param] = relation_entry.location if relation_entry and relation_entry.location else ""

        if param == "Availability travel_time":
            relation_entry = employee.availability[0] if employee.availability else None
            relations_rows[param] = relation_entry.travel_time if relation_entry and relation_entry.travel_time else ""

        if param == "Current Assigned Date":
            relation_entry = employee.current_assigned[0] if employee.current_assigned else None
            relations_rows[param] = relation_entry.date.strftime("%m/%d/%Y %H:%M") if relation_entry and relation_entry.date else ""

        if param == "Rate Of Pay Base":
            relation_entry = employee.rate_of_pay[0] if employee.rate_of_pay else None
            relations_rows[param] = relation_entry.base_rate if relation_entry and relation_entry.base_rate else ""

        if param == "Rate Of Pay Bonus":
            relation_entry = employee.rate_of_pay[0] if employee.rate_of_pay else None
            relations_rows[param] = relation_entry.bonus_rate if relation_entry and relation_entry.bonus_rate else ""

        if param == "Rate Of Pay Office":
            relation_entry = employee.rate_of_pay[0] if employee.rate_of_pay else None
            relations_rows[param] = relation_entry.office_rate if relation_entry and relation_entry.office_rate else ""

        if param == "Student Test Score":
            relation_entry = employee.student[0] if employee.student else None
            relations_rows[param] = relation_entry.test_score if relation_entry and relation_entry.test_score else ""

        if param == "Student Class":
            relation_entry = employee.student[0] if employee.student else None
            relations_rows[param] = relation_entry.training_class.date.strftime("%m/%d/%Y") if relation_entry and relation_entry.training_class.date else ""

        if param == "Student Course":
            relation_entry = employee.student[0] if employee.student else None
            relations_rows[
                param] = relation_entry.training_class.course.training_type.name if relation_entry and relation_entry.training_class.course.training_type.name else ""

        if param == "Last modified name":
            relations_rows[param] = employee.last_modified_name

        if param == "First Last name":
            relations_rows[param] = employee.first_last_name

        if param == "Modified time in exc":
            relations_rows[param] = employee.last_modified_time.strftime("%m/%d/%Y %H:%M")

        if param == "Created in exc":
            relations_rows[param] = employee.datetime_created.strftime("%m/%d/%Y %H:%M")

        if param == "Created":
            relations_rows[param] = employee.created_at.strftime("%m/%d/%Y %H:%M")

        if param == "Updated":
            relations_rows[param] = employee.updated_at.strftime("%m/%d/%Y %H:%M")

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
            queryset=IdentificationDocuments.objects.filter(type=IdentificationDocumentsType.DL).order_by("-updated_at"),
            to_attr="identification_documents"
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
        "MSPA issue": ("mspa_issue", Subquery(MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("issue_date")[:1],
                                              output_field=DateField())),
        "MSPA exp": ("mspa_exp", Subquery(MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("expiration_date")[:1],
                                          output_field=DateField())),
        "MSPA number": ("mspa_number", Subquery(MSPA.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("MSPA_number")[:1],
                                                output_field=CharField())),

        "Driver's License Exp": ("dl_exp", Subquery(
            IdentificationDocuments.objects.filter(employee=OuterRef("pk")).order_by("-updated_at").values("expiration_date")[:1],
            output_field=DateField())),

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
        return employees_qs.order_by("id" if order_dir == "desc" else "-id")

    if order_column_name == "FireCrew":
        return employees_qs.order_by("fire_crew__name") if order_dir == "desc" else "-fire_crew__name"

    if order_column_name == "Created":
        return employees_qs.order_by("created_at" if order_dir == "desc" else "-created_at")

    if order_column_name == "Last modified name":
        return employees_qs.order_by("last_modified_name" if order_dir == "desc" else "-last_modified_name")

    if order_column_name == "Modified time in exc":
        return employees_qs.order_by("last_modified_time" if order_dir == "desc" else "-last_modified_time")

    if order_column_name == "Created in exc":
        return employees_qs.order_by("datetime_created" if order_dir == "desc" else "-datetime_created")

    if order_column_name == "Updated":
        return employees_qs.order_by("updated_at" if order_dir == "desc" else "-updated_at")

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
        url = reverse("employees_table_data")
        url_columns = reverse("employees_table_columns")
        url_for_fields = reverse("employees_table_filter_fields")

        title = "Employees"

        if query_string:
            url = f"{url}?{query_string}"
            url_columns = f"{url_columns}?{query_string}"

        return render(
            request,
            "admin/employees_table/employees_table_all_page.html",
            {
                "url": url,
                "url_columns": url_columns,
                "url_for_fields": url_for_fields,
                "title": title
            }
        )

@method_decorator(staff_member_required, name="dispatch")
class EmployeesTableColumnsView(View):
    def dispatch(self, request, *args, **kwargs):
        obj_id = request.GET.get("obj_id", None)
        try:
            if obj_id:
                main_columns = []
                all_columns = main_columns + EmployeesService.get_fields_for_employee_table(user=request.user)
                all_columns = [col for col in all_columns + relations_params if col not in relations_params]
                response = {
                    "data": all_columns,
                    "not_editable_fields": ["id", "-"],
                }
            else:
                main_columns = ["-"]
                all_columns = main_columns + EmployeesService.get_fields_for_employee_table(user=request.user)
                response = {
                    "data": all_columns,
                    "not_editable_fields": ["id", "-"] + relations_params,
                }
            return JsonResponse(response)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class EmployeesTableData(View):
    def dispatch(self, request, *args, **kwargs):
        obj_id = request.GET.get("obj_id", None)
        try:
            draw = int(request.POST.get("draw", 1))
            start = int(request.POST.get("start", 0))  # Сдвиг для пагинации
            length = int(request.POST.get("length", 10))  # Кол-во записей на странице
            # search_value = request.POST.get("search[value]", "").strip()
            order_column_index = int(request.POST.get("order[0][column]", 0))
            order_dir = request.POST.get("order[0][dir]", None)

            # ___
            field_str = request.GET.getlist("field_str")
            filter_str = request.GET.getlist("filter_str")
            filter_operators = request.GET.getlist("filter_operator")

            field_date = request.GET.getlist("field_date")
            filter_from = request.GET.getlist("filter_from")
            filter_to = request.GET.getlist("filter_to")

            str_filters = get_str_filters(field_str, filter_str, filter_operators)
            date_filters = get_date_filters(field_date, filter_from, filter_to)


            all_params = EmployeesService.get_fields_for_employee_table(user=request.user)

            if obj_id:
                employees_qs = [Employees.objects.prefetch_related(
                    Prefetch(
                        "employees_parameters_entries",
                        queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                        to_attr="parameters"
                    )
                ).get(id=obj_id)]
                total_records = 1
                filtered_records = 1
            else:
                if order_column_index is not None and order_dir is not None:
                    all_columns = ["id"] + all_params + relations_params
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
                    all_columns = ["id"] + all_params + relations_params  # Все поля таблицы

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
                for filter_i in str_filters:
                    employees_qs = apply_employee_filters_all_str(employees_qs, filter_i.get("field"), filter_i.get("value"), filter_i.get("operator"))
                for filter_i in date_filters:
                    employees_qs = apply_employee_filters_all_date(employees_qs, filter_i.get("field"), filter_i.get("from"), filter_i.get("to"))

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

                if obj_id:
                    del row["-"]
                else:
                    relations_rows = get_relations_rows(employee)
                    row.update(relations_rows)

                data.append(row)

            response = {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": filtered_records,
                "data": data,
                "not_editable_fields": ["id", "-"] + relations_params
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

@method_decorator(staff_member_required, name="dispatch")
class EmployeesFilterFieldsView(View):
    def get(self, request, *args, **kwargs):
        # Получаем список доступных полей
        fields_date = (
                list(Contacts_Prop.objects.filter(property_type="SystemTime", visibility=True, param_mirror=False).values_list("property_name", flat=True))
                +
                [
                    "Availability travel_time",
                    "Created",
                    "Created in exc",
                    "Current Assigned Date",
                    "Dispatch Date",
                    "Dispatch ETA",
                    "Driver's License Exp",
                    "Drug Test Date",
                    "Employee Packet Sent",
                    "Employee Packet Signed",
                    "IQC Date",
                    "Manifest",
                    "Modified time in exc",
                    "MSPA exp",
                    "MSPA issue",
                    "Nomex In Date",
                    "Nomex Out Date",
                    "Rate Of Pay Base",
                    "Rate Of Pay Bonus",
                    "Rate Of Pay Office",
                    "Student Class",
                    "Student Test Score",
                    "Updated",
                ]

        )
        fields_str = (
                list(Contacts_Prop.objects.filter(property_type="String", visibility=True, param_mirror=False).values_list("property_name", flat=True))
                +
                [
                    "FireCrew",
                    "Last modified name",
                    "MSPA number",
                    "Dispatch Call Status",
                    "Dispatch Category",
                    "Drug Test Result",
                    "Nomex In Pants",
                    "Nomex In Shirt",
                    "Nomex Out Pants",
                    "Nomex Out Shirt",
                    "Employee Packet Name",
                    "IQC Pack Test",
                    "IQC Position",
                    "Availability location",
                    "Availability status",
                    "Student Course",
                ]

        )
        return JsonResponse({"fields_date": sorted(fields_date, key=str.lower), "fields_str": sorted(fields_str, key=str.lower)})
