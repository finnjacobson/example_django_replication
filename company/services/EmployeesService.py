import copy
from decimal import Decimal
from typing import Dict, Any, Tuple

from django.db import transaction, IntegrityError

from company.models import Employees
from company.models.EmployeesParameters import Employees_Parameters
from exchange.models import Contacts_Prop
from company.models.Employees import MSPA, IdentificationDocuments, DispatchingStatus, CompanyManifest, DrugTest, NomexCheckOut, NomexCheckIn, EmploymentPacket, \
    IQCCard, Interaction, TaskBook, Availability, CurrentAssigned, Course, TrainingClass, Student, RateOfPay, Fire, Crew, FireRun, DayOnFire, CrewTimeReport, \
    TaskBookType, AvailabilityStatus
# from privser.models import Custom_Fields
from django.utils.timezone import now


class EmployeesService:
    field_mappings = {
        "varchar": ("issue_date", "mspa_defaults"),
        "MSPA Expiration Date": ("expiration_date", "mspa_defaults"),
        "MSPA Number": ("MSPA_number", "mspa_defaults"),
        "varchar": ("link_to_document", "mspa_defaults"),

        "Identification Type": ("type", "identification_documents_defaults"),
        "varchar": ("issue_date", "identification_documents_defaults"),
        "Driver's License Expiration Date": ("expiration_date", "identification_documents_defaults"),
        # "Medical Card Expiration Date": ("expiration_date", "identification_documents_defaults"),
        # "Passport Expiration Date": ("expiration_date", "identification_documents_defaults"),
        "Driver's License State, Number": ("number", "identification_documents_defaults"),
        # "Passport Number": ("number", "identification_documents_defaults"),
        # "Social Security Number": ("number", "identification_documents_defaults"),
        "varchar": ("link_to_document", "identification_documents_defaults"),
        "endorsement": ("endorsement", "identification_documents_defaults"),
        "restriction": ("restriction", "identification_documents_defaults"),

        "datetime": ("date", "dispatching_status_defaults"),
        "text": ("notes", "dispatching_status_defaults"),
        "boolean": ("positive_interaction", "dispatching_status_defaults"),
        "varchar": ("dispatch_status", "dispatching_status_defaults"),
        "datetime": ("ETA", "dispatching_status_defaults"),
        "varchar": ("location", "dispatching_status_defaults"),

        "integer": ("year", "company_manifest_defaults"),

        "date": ("date", "drug_test_defaults"),

        "datetime": ("date", "nomex_checkout_defaults"),
        "varchar": ("pants_serial_number", "nomex_checkout_defaults"),
        "varchar": ("shirt_serial_number", "nomex_checkout_defaults"),

        "datetime": ("date", "nomex_checkin_defaults"),
        "varchar": ("pants_serial_number", "nomex_checkin_defaults"),
        "varchar": ("shirt_serial_number", "nomex_checkin_defaults"),

        "varchar": ("packet_name", "employment_packet_defaults"),
        "datetime": ("date_sent", "employment_packet_defaults"),
        "datetime": ("date_signed", "employment_packet_defaults"),
        "url": ("link_to_document", "employment_packet_defaults"),

        "varchar": ("position", "iqc_card_defaults"),
        "varchar": ("pack_test", "iqc_card_defaults"),
        "varchar": ("picture", "iqc_card_defaults"),
        "date": ("date", "iqc_card_defaults"),

        "varchar": ("type_of_interaction", "interaction_defaults"),
        "datetime": ("date", "interaction_defaults"),
        "text": ("notes", "interaction_defaults"),
        "boolean": ("positive_interaction", "interaction_defaults"),

        "varchar": ("type_of_taskbook", "taskbook_defaults"),
        "date": ("initiated_date", "taskbook_defaults"),
        "date": ("completed_date", "taskbook_defaults"),
        "varchar": ("final_evaluator", "taskbook_defaults"),
        "url": ("link_to_document", "taskbook_defaults"),

        "varchar": ("availability_status", "availability_defaults"),
        "datetime": ("date_of_change", "availability_defaults"),
        "date": ("date_of_expected_future_change", "availability_defaults"),
        "text": ("notes", "availability_defaults"),

        "date": ("date", "current_assigned_defaults"),

        "varchar": ("training_class_type", "course_defaults"),
        "boolean": ("inperson_required", "course_defaults"),
        "varchar": ("governing_body", "course_defaults"),

        "integer": ("test_score", "training_class_defaults"),
        "date": ("inperson_component", "training_class_defaults"),
        "date": ("online_component", "training_class_defaults"),
        "varchar": ("location", "training_class_defaults"),

        "integer": ("base_rate", "rate_of_pay_defaults"),
        "integer": ("bonus_rate", "rate_of_pay_defaults"),
        "integer": ("office_rate", "rate_of_pay_defaults"),

        "integer": ("fire_number", "fire_defaults"),
        "varchar": ("incident_name", "fire_defaults"),
        "varchar": ("incident_type", "fire_defaults"),
        "varchar": ("agency", "fire_defaults"),
        "varchar": ("state", "fire_defaults"),
        "varchar": ("month_year", "fire_defaults"),
        "varchar": ("hotline_shifts", "fire_defaults"),

        "integer": ("c_number", "crew_defaults"),
        "varchar": ("contract", "crew_defaults"),
        "integer": ("crew_boss", "crew_defaults"),

        "varchar": ("job_title", "fire_run_defaults"),
        "varchar": ("CRWB_potential", "fire_run_defaults"),
        "varchar": ("rating", "fire_run_defaults"),
        "varchar": ("ranking", "fire_run_defaults"),
        "varchar": ("professionalism_rating", "fire_run_defaults"),
        "varchar": ("attitude_rating", "fire_run_defaults"),
        "varchar": ("sawyer_rating", "fire_run_defaults"),

        "varchar": ("job_title", "day_on_fire_defaults"),
        "date": ("date", "day_on_fire_defaults"),
        "datetime": ("clockin1", "day_on_fire_defaults"),
        "datetime": ("clockout1", "day_on_fire_defaults"),
        "datetime": ("clockin2", "day_on_fire_defaults"),
        "datetime": ("clockout2", "day_on_fire_defaults"),
        "integer": ("hours_per_day", "day_on_fire_defaults"),
        "varchar": ("CTR_picture", "day_on_fire_defaults"),
        "integer": ("reliability_leaving", "day_on_fire_defaults"),

        "url": ("link_to_document", "crew_time_report_defaults")
    }

    dictionary = {
        MSPA: {
            # "??": "issue_date",
            # "MSPA Expiration Date": "expiration_date",
            "MSPA Expiration Date": "expiration_date_temporary",
            "MSPA Number": "MSPA_number",
            # "??": "link_to_document",
        },
        # Driver's License Expiration Date  --  str _temporary
        IdentificationDocuments: {
            "type": "type",
            "issue_date": "issue_date",
            "expiration_date": "expiration_date",
            "number": "number",
            "link_to_document": "link_to_document",
            "endorsement": "endorsement",
            "restriction": "restriction",
        },
        # DispatchingStatus: {
        #     "date": "date",
        #     "notes": "notes",
        #     "positive_interaction": "positive_interaction",
        #     "dispatch_status": "dispatch_status",
        #     "ETA": "ETA",
        #     "location": "location",
        # },
        # CompanyManifest: {
        #     "year": "year"
        # },
        # DrugTest: {
        #     "date": "date"
        # },
        # NomexCheckOut: {
        #     "date": "date",
        #     "pants_serial_number": "pants_serial_number",
        #     "shirt_serial_number": "shirt_serial_number",
        # },
        # NomexCheckIn: {
        #     "date": "date",
        #     "pants_serial_number": "pants_serial_number",
        #     "shirt_serial_number": "shirt_serial_number",
        # },
        # EmploymentPacket: {
        #     "packet_name": "packet_name",
        #     "date_sent": "date_sent",
        #     "date_signed": "date_signed",
        #     "link_to_document": "link_to_document",
        # },
        # IQCCard: {
        #     "position": "position",
        #     "pack_test": "pack_test",
        #     "picture": "picture",
        #     "date": "date",
        # },
        # Interaction: {
        #     "type_of_interaction": "type_of_interaction",
        #     "date": "date",
        #     "notes": "notes",
        #     "positive_interaction": "positive_interaction",
        # },
        # TaskBook: {
        #     "type_of_taskbook": "type_of_taskbook",
        #     "initiated_date": "initiated_date",
        #     "completed_date": "completed_date",
        #     "final_evaluator": "final_evaluator",
        #     "link_to_document": "link_to_document",
        # },
        # Availability: {
        #     "availability_status": "availability_status",
        #     "date_of_change": "date_of_change",
        #     "date_of_expected_future_change": "date_of_expected_future_change",
        #     "notes": "notes",
        # },
        # CurrentAssigned: {
        #     "date": "date"
        # },
        # Course: {
        #     "training_class_type": "training_class_type",
        #     "inperson_required": "inperson_required",
        #     "governing_body": "governing_body",
        # },
        # TrainingClass: {
        #     "instructor": "instructor",
        #     "course": "course",
        #     "test_score": "test_score",
        #     "inperson_component": "inperson_component",
        #     "online_component": "online_component",
        #     "location": "location",
        # },
        # Student: {
        #     "training_class": "training_class"
        # },
        # RateOfPay: {
        #     "base_rate": "base_rate",
        #     "bonus_rate": "bonus_rate",
        #     "office_rate": "office_rate",
        # },
        # Fire: {
        #     "fire_number": "fire_number",
        #     "incident_name": "incident_name",
        #     "incident_type": "incident_type",
        #     "agency": "agency",
        #     "state": "state",
        #     "month_year": "month_year",
        #     "hotline_shifts": "hotline_shifts",
        # },
        # Crew: {
        #     "fire": "fire",
        #     "c_number": "c_number",
        #     "contract": "contract",
        #     "crew_boss": "crew_boss",
        # },
        # FireRun: {
        #     "crew": "crew",
        #     "rate_of_pay": "rate_of_pay",
        #     "job_title": "job_title",
        #     "CRWB_potential": "CRWB_potential",
        #     "rating": "rating",
        #     "ranking": "ranking",
        #     "professionalism_rating": "professionalism_rating",
        #     "attitude_rating": "attitude_rating",
        #     "sawyer_rating": "sawyer_rating",
        # },
        # DayOnFire: {
        #     "fire_run": "fire_run",
        #     "job_title": "job_title",
        #     "date": "date",
        #     "clockin1": "clockin1",
        #     "clockout1": "clockout1",
        #     "clockin2": "clockin2",
        #     "clockout2": "clockout2",
        #     "hours_per_day": "hours_per_day",
        #     "CTR_picture": "CTR_picture",
        #     "reliability_leaving": "reliability_leaving",
        # },
        # CrewTimeReport: {
        #     "fire_run": "fire_run",
        #     "link_to_document": "link_to_document",
        # }
    }

    dictionary_list = [
        {
            MSPA: {
                # "??": "issue_date",#TODO
                # "MSPA Expiration Date": "expiration_date",
                "MSPA Expiration Date": "expiration_date_temporary",
                "MSPA Number": "MSPA_number",
                # "??": "link_to_document",
            }
        },
        {
            IdentificationDocuments: {
                # "??": "type",
                "Driver's License Issue Date": "issue_date",
                "Driver's License Expiration Date": "expiration_date_temporary",
                "Driver's License State, Number": "number",
                # "??": "link_to_document",
                "Driver's License Endorsements": "endorsement",
                "Driver's License Restrictions": "restriction",
            },
            "extra": {"type": "Driver's License"}
        },
        {
            IdentificationDocuments: {
                # "??": "type",
                # "??": "issue_date",
                "Medical Card Expiration Date": "expiration_date",
                # "??": "number",
                # "??": "link_to_document",
                # "??": "endorsement",
                # "??": "restriction",
            },
            "extra": {"type": "Medical Card"}
        },
        {
            IdentificationDocuments: {
                # "??": "type",
                # "??": "issue_date",
                "Passport Expiration Date": "expiration_date",
                "Passport Number": "number",
                # "??": "link_to_document",
                # "??": "endorsement",
                # "??": "restriction",
            },
            "extra": {"type": "Passport"}
        },
        {
            IdentificationDocuments: {
                # "??": "type",
                # "??": "issue_date",
                # "??": "expiration_date",
                "Social Security Number": "number",
                # "??": "link_to_document",
                # "??": "endorsement",
                # "??": "restriction",
            },
            "extra": {"type": "SSN"}
        },
        {
            DispatchingStatus: {
                "Dispatch Status Update Date": "date",
                "Dispatch Status Update Time": "time_temporary",
                # "??": "notes",
                # "??": "negative_interaction",
                # "??": "dispatch_status",
                "Dispatch Call Status": "dispatch_call_status_temporary",
                "Dispatch Category": "dispatch_category_temporary",
                # "??": "ETA",
                "ETA, Late, Dispatch": "ETA_temporary",
                # "location": "location",
            }
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2015": "date_temporary"
            },
            "extra": {"year": "2015"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2016": "date_temporary"
            },
            "extra": {"year": "2016"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2017": "date_temporary"
            },
            "extra": {"year": "2017"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2018": "date_temporary"
            },
            "extra": {"year": "2018"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2019": "date_temporary"
            },
            "extra": {"year": "2019"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2020": "date_temporary"
            },
            "extra": {"year": "2020"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2021": "date_temporary"
            },
            "extra": {"year": "2021"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2022": "date_temporary"
            },
            "extra": {"year": "2022"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2023": "date_temporary"
            },
            "extra": {"year": "2023"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2024": "date_temporary"
            },
            "extra": {"year": "2024"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2025": "date_temporary"
            },
            "extra": {"year": "2025"}
        },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2018, PreSeason": "val_temporary"
        #     },
        #     "extra": {"date": "2018"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2019, PreSeason": "val_temporary"
        #     },
        #     "extra": {"date": "2019"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2020, PreSeason": "val_temporary"
        #     },
        #     "extra": {"date": "2020"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2021, PreSeason": "val_temporary"
        #     },
        #     "extra": {"date": "2021"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2022, PreSeason": "val_temporary"
        #     },
        #     "extra": {"date": "2022"}
        # },
        {
            DrugTest: {
                # "??": "date",
                "Drug Test, 2023, Preseason": "val_temporary"
            },
            "extra": {"date": "2023-01-01"}
        },
        {
            DrugTest: {
                # "??": "date",
                "Drug Test, 2024, Preseason": "val_temporary"
            },
            "extra": {"date": "2024-01-01"}
        },
        {
            DrugTest: {
                # "??": "date",
                "Drug Test, 2025, Preseason": "val_temporary"
            },
            "extra": {"date": "2025-01-01"}
        },
        # {
        #     NomexCheckOut: {#TODO
        #         "??": "date",
        #         "??": "pants_serial_number",
        #         "??": "shirt_serial_number",
        #     }
        # },
        # {
        #     NomexCheckIn: {#TODO
        #         "??": "date",
        #         "??": "pants_serial_number",
        #         "??": "shirt_serial_number",
        #     }
        # },
        {
            EmploymentPacket: {
                "2025 Employee Packet": "packet_name",  # TODO
                "Pack Test Date": "date_sent",
                # "??": "date_signed",#TODO
                # "??": "link_to_document",
            }
        },
        {
            IQCCard: {
                #         "??": "position",
                # "IQC Provider": "pack_test",
                #         "picture": "picture",
                "IQC Issue date": "date",
            }
        },
        {
            Interaction: {
                # "??": "type_of_interaction",
                "Last Communication with DB": "date",
                # "notes": "notes",
                # "??": "negative_interaction",
            },
            "extra": {"negative_interaction": False}
        },
        {
            Interaction: {
                # "??": "type_of_interaction",
                "Last Attempted Communication": "date",
                # "notes": "notes",
                # "??": "negative_interaction",
            },
            "extra": {"negative_interaction": False}
        },
        # {# there are no entries in exchange
        #     TaskBook: {
        #         # "??": "type_of_taskbook",
        #         "TB, CRWB, Initiated": "initiated_date",
        #         "TB, CRWB, Completed": "completed_date",
        #         "TB, CRWB, Updated": "updated_date",
        #         # "??": "final_evaluator",
        #         # "??": "link_to_document",
        #     },
        #     "extra": {"type_of_taskbook": TaskBookType.CRWB}
        # },
        {
            Availability: {
                # "??": "availability_status"
                "Available for Dispatch": "date_of_change",
                # "??": "date_of_expected_future_change",
                # "??": "notes",
            },
            "extra": {"availability_status": AvailabilityStatus.AVAILABLE}
        },
        # we don't use it
        #     CurrentAssigned: {
        #         "date": "date"
        #     }
        # },
        {
            RateOfPay: {
                "Rate of Pay": "base_rate",#TODO уточнить, сюда или в bonus_rate? office_rate?
                # "Bonus Rate, 2021": "bonus_rate", #TODO  !!!!!!!!!!!!!
                # "??": "office_rate", #TODO Chris
            },
            "extra": {"year_temporary": "2018"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2019": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2019"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2020": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2020"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2021": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2021"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2022": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2022"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2023": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2023"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2024": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2024"}
        },
        {
            RateOfPay: {
                "Rate of Pay, 2025": "base_rate",
                # "??": "bonus_rate",
                # "??": "office_rate",
            },
            "extra": {"year_temporary": "2025"}
        },
        # TODO ... .....
        # {
        #     Course: {
        #         "training_class_type": "training_class_type",
        #         "inperson_required": "inperson_required",
        #         "governing_body": "governing_body",
        #     }
        # },
        # {
        #     TrainingClass: {
        #         "instructor": "instructor",
        #         "course": "course",
        #         "test_score": "test_score",
        #         "inperson_component": "inperson_component",
        #         "online_component": "online_component",
        #         "location": "location",
        #     }
        # },
        # {
        #     Student: {
        #         "training_class": "test_score"
        #         "training_class": "training_class"
        #         "training_class": "link_to_document"
        #     }
        # },
        # {
        #     Fire: {
        #         "fire_number": "fire_number",
        #         "incident_name": "incident_name",
        #         "incident_type": "incident_type",
        #         "agency": "agency",
        #         "state": "state",
        #         "month_year": "month_year",
        #         "hotline_shifts": "hotline_shifts",
        #     }
        # },
        # {
        #     FireRun: {
        #         "crew": "crew",
        #         "rate_of_pay": "rate_of_pay",
        #         "job_title": "job_title",
        #         "CRWB_potential": "CRWB_potential",
        #         "rating": "rating",
        #         "ranking": "ranking",
        #         "professionalism_rating": "professionalism_rating",
        #         "attitude_rating": "attitude_rating",
        #         "sawyer_rating": "sawyer_rating",
        #     }
        # },
        # {
        #     DayOnFire: {
        #         "fire_run": "fire_run",
        #         "job_title": "job_title",
        #         "date": "date",
        #         "clockin1": "clockin1",
        #         "clockout1": "clockout1",
        #         "clockin2": "clockin2",
        #         "clockout2": "clockout2",
        #         "hours_per_day": "hours_per_day",
        #         "CTR_picture": "CTR_picture",
        #         "reliability_leaving": "reliability_leaving",
        #     }
        # },
        # {
        #     CrewTimeReport: {
        #         "fire_run": "fire_run",
        #         "link_to_document": "link_to_document",
        #     }
        # },
        # {
        #     Crew: {
        #         # "??": "fire",
        #         # "??": "c_number",
        #         "Crew": "contract",
        #         # "??": "crew_name",
        #     }
        # },
        # {
        #     Crew: {
        #         # "??": "fire",
        #         # "??": "c_number",
        #         "Crew 2025": "contract",
        #         # "??": "crew_name",
        #     }
        # },
    ]

    employee_obj = None
    _new_params, _updated_params, _delete_params = {}, {}, {}
    _prop_obj_by_property_name_dict = {}
    _contact_parameters = {}

    @classmethod
    def get_contact(contact_id, email):
        Employees.objects.get(contact_id=contact_id, email=email)

    def update_or_create_contact(
            self,
            contact_id,
            email,
            last_modified_time,
            last_modified_name,
            status_code=Employees.StatusCode.NEW,
            # contact_parameters=None
    ):
        # if contact_parameters is None:
        #     contact_parameters = {}
        # elif not isinstance(contact_parameters, dict):
        #     raise ValueError("contact_parameters must be a dictionary")

        max_attempts = 4
        attempt = 0
        while attempt < max_attempts:
            try:
                self.employee_obj, created = Employees.objects.update_or_create(
                    contact_id=contact_id,
                    email=email,
                    defaults={
                        "last_modified_time": last_modified_time,
                        "last_modified_name": last_modified_name,
                        "status_code": status_code,
                        "test": 0,
                    }
                )
                break
            except IntegrityError as e:
                if "Duplicate entry" in str(e):
                    attempt += 1
                    email = email + f"_duplicate_{attempt}"
                else:
                    raise
        else:
            raise

        # parameters_fields, relations_fields = self.extract_relations_and_parameters_fields(contact_parameters)
        # self._set_prop_obj_by_property_name_dict(contact_parameters)
        #
        # if relations_fields:
        #     self._update_or_create_contact_relations(relations_fields)
        # if parameters_fields:
        #     self._update_or_create_contact_parameters(parameters_fields)

        return self.employee_obj, created

    def set_contact_parameters(self, contacts_prop: Contacts_Prop, value):
        self._contact_parameters[contacts_prop] = value
        return self

    def get_contact_parameters(self) -> Dict[Contacts_Prop, Any]:
        return self._contact_parameters

    def _update_or_create_contact_relations(self, relations_fields=None):
        return

    # def _update_or_create_contact_parameters_OLD(self, parameters_fields=None):
    #     new_params = []
    #     existing_params = []
    #     to_delete_params = []
    #
    #     prop_objs = [self._prop_obj_by_property_name_dict.get(key) for key in parameters_fields.keys() if key in self._prop_obj_by_property_name_dict]
    #
    #     existing_objs = Contacts_Parameters.objects.filter(
    #         contacts_parameters__in=prop_objs,
    #         contacts=self.employee_obj
    #     ).select_related("contacts_parameters")
    #     existing_objs_dict = {obj.contacts_parameters.id: obj for obj in existing_objs}
    #
    #     for key, value in parameters_fields.items():
    #         prop_obj = self._prop_obj_by_property_name_dict.get(key)
    #         if prop_obj:
    #             obj = existing_objs_dict.get(prop_obj.id)
    #             if obj:
    #                 if value in [None, '', []]:
    #                     to_delete_params.append(obj)
    #                 elif obj.value != value:
    #                     obj.value = value
    #                     existing_params.append(obj)
    #             elif value not in [None, '', []]:
    #                 new_params.append(Contacts_Parameters(
    #                     contacts_parameters=prop_obj,
    #                     contacts=self.employee_obj,
    #                     value=value
    #                 ))
    #
    #     with transaction.atomic():
    #         Contacts_Parameters.objects.bulk_create(new_params)
    #         Contacts_Parameters.objects.bulk_update(existing_params, ["value", "updated_at"])
    #         Contacts_Parameters.objects.filter(id__in=[obj.id for obj in to_delete_params]).delete()
    #
    #     self._new_params = new_params
    #     self._updated_params = existing_params
    #     self._delete_params = to_delete_params

    def do_update_or_create_contact_parameters(self):
        # Повторюсь.Это костыль, чтобы properties попадали и в relations и в обычные properties
        # merged_dict = dict(parameters_fields)
        # merged_dict.update(relations_fields)
        # print("merged_dict", merged_dict)
        self.do_update_or_create_contact_parameters_fields(parameters_fields=self.get_contact_parameters())
        return
        # Так должно работать. Но мы обьеденим два словаря в один, чтобы properties попадали и в relations и в обычные properties
        # parameters_fields, relations_fields = self.extract_relations_and_parameters_fields()
        # self.do_update_or_create_contact_parameters_fields(parameters_fields=parameters_fields)
        # self.do_update_or_create_contact_relations_fields(relations_fields=relations_fields)

    def do_update_or_create_contact_parameters_fields(self, parameters_fields: Dict[Contacts_Prop, Any]):
        new_params_prop_to_val = {}
        existing_params_prop_to_val = {}
        to_delete_params_prop_to_val = {}
        new_params_obj = []
        existing_params_obj = []
        to_delete_params_obj = []
        incoming_values = {}

        contacts_prop_objs = list(parameters_fields.keys())

        existing_objs = Employees_Parameters.objects.filter(
            employees_parameters__in=contacts_prop_objs,
            employee=self.employee_obj
        ).select_related("employees_parameters")
        existing_objs_dict = {obj.employees_parameters: obj for obj in existing_objs}

        for contacts_prop_i, value in parameters_fields.items():
            if contacts_prop_i:
                obj = existing_objs_dict.get(contacts_prop_i)
                if obj:
                    incoming_values[contacts_prop_i.property_name] = value
                    if value in [None, '', []]:
                        to_delete_params_prop_to_val[contacts_prop_i] = None
                        to_delete_params_obj.append(obj)
                    elif obj.value != value:
                        obj.value = value
                        existing_params_prop_to_val[contacts_prop_i] = value
                        existing_params_obj.append(obj)
                elif value not in [None, '', []]:
                    new_params_prop_to_val[contacts_prop_i] = value
                    new_params_obj.append(Employees_Parameters(
                        employees_parameters=contacts_prop_i,
                        employee=self.employee_obj,
                        value=value
                    ))

        update_time = now()
        for obj in existing_params_obj:
            obj.updated_at = update_time

        with transaction.atomic():
            Employees_Parameters.objects.bulk_create(new_params_obj)
            Employees_Parameters.objects.bulk_update(existing_params_obj, ["value", "updated_at"])
            Employees_Parameters.objects.filter(id__in=[obj.id for obj in to_delete_params_obj]).delete()

        self._new_params = new_params_prop_to_val
        self._updated_params = existing_params_prop_to_val
        self._delete_params = to_delete_params_prop_to_val

        # TODO пока не будем использовать. Это старая задумка
        self.temp_handle(employee=self.employee_obj)
        # self.temp_list_handle(incoming_values)

    # def temp_list_handle(self, incoming_values: dict[str, str | None]):
    #     for model_class, keys_map in self.dictionary.items():
    #         defaults = self.get_defaults_from_incoming_values(keys_map, incoming_values)
    #         model_class.objects.update_or_create(
    #             employee=self.employee_obj,
    #             defaults=defaults
    #         )
    #
    # @staticmethod
    # def get_defaults_from_incoming_values(keys_map: dict, incoming_values: dict) -> dict:
    #     defaults = {}
    #     for friendly_key, model_field in keys_map.items():
    #         if friendly_key in incoming_values:
    #             value = incoming_values[friendly_key]
    #             defaults[model_field] = value
    #         else:
    #             defaults[
    #                 model_field] = None  # TODO или вообще тут значения брать из таблицы Employees_Parameters Или другое значение по умолчанию, если необходимо
    #
    #     return defaults

    def do_update_or_create_contact_relations_fields(self, relations_fields: Dict[Contacts_Prop, Any]):
        mspa_defaults = {}
        identification_documents_defaults = {}

        for contacts_prop_i, value in relations_fields.items():
            field_name, defaults_key = self.field_mappings[contacts_prop_i.property_name]
            self._updated_params[contacts_prop_i] = value
            if defaults_key == "mspa_defaults":
                mspa_defaults[field_name] = value
            elif defaults_key == "identification_documents_defaults":
                identification_documents_defaults[field_name] = value

        if mspa_defaults:
            MSPA.objects.update_or_create(
                contact=self.employee_obj,
                # is_primary=True,
                defaults=mspa_defaults
            )

        if identification_documents_defaults:
            IdentificationDocuments.objects.update_or_create(
                contact=self.employee_obj,
                # is_primary=True,
                defaults=identification_documents_defaults
            )

    def extract_relations_and_parameters_fields(self) -> Tuple[Dict[Contacts_Prop, Any], Dict[Contacts_Prop, Any]]:
        contact_parameters = self.get_contact_parameters()
        relations_fields = {}
        parameters_fields = {}
        for contacts_prop_i, value in contact_parameters.items():
            if contacts_prop_i.property_name in self.field_mappings:
                relations_fields[contacts_prop_i] = value
            else:
                parameters_fields[contacts_prop_i] = value
        return parameters_fields, relations_fields

    def _set_prop_obj_by_property_name_dict(self, contact_parameters):
        parameters_keys_list = list(contact_parameters.keys())
        contacts_prop_obj = Contacts_Prop.objects.filter(visibility=True, property_name__in=parameters_keys_list)
        self._prop_obj_by_property_name_dict = {obj.property_name: obj for obj in contacts_prop_obj}

    def get_new_parameters_obj(self):
        return self._new_params

    def get_updated_parameters_obj(self):
        return self._updated_params

    def get_delete_parameters_obj(self):
        return self._delete_params

    def get_all_changed_parameters_obj(self):
        return {**self._new_params, **self._updated_params, **self._delete_params}

    # def get_all_parameters_for_contact(self, contact: Employees):
    #     employee_obj = self.employee_obj
    #     employee_obj = contact
    #
    #     print(employee_obj.email)
    #     parameters = employee_obj.contacts_parameters_entries.all()
    #     for param in parameters:
    #         print(f"Parameter ID: {param.contacts_parameters.property_name}, Value: {param.value}")
    #
    #     mspa = contact.mspa_entries.get(is_primary=True)
    #     custom_fields_obj = Custom_Fields.objects.filter(exchange_property="")
    #
    #
    #     # Извлечение restriction из всех связанных объектов IdentificationDocuments
    #     for idoc in contact.identification_documents_entries.all():
    #         print(f"Restriction: {idoc.restriction}")

    # def temp_handle_OLD(self, employee: Employees):
    #     with transaction.atomic():
    #         for model_class, keys_map in self.dictionary.items():
    #             keys_list = keys_map.keys()
    #             employees_parameters = Employees_Parameters.objects.filter(
    #                 employee=employee,
    #                 employees_parameters__property_name__in=keys_list
    #             ).select_related('employees_parameters')
    #
    #             defaults = {}
    #             lookup = {'employee': employee}
    #
    #             for parameter in employees_parameters:
    #                 model_field = keys_map[parameter.employees_parameters.property_name]
    #                 value = parameter.value
    #                 defaults[model_field] = value
    #                 lookup[model_field] = value
    #
    #             if defaults:
    #                 print("model_class", str(model_class))
    #                 print("defaults", defaults)
    #
    #                 model_class.objects.update_or_create(
    #                     **lookup,
    #                     defaults=defaults
    #                 )

    def temp_handle(self, employee: Employees):
        with transaction.atomic():
            for dictionary in self.dictionary_list:
                dictionary = copy.deepcopy(dictionary)
                extra = dictionary.get("extra", None)
                # print("___")
                # # print("===dictionary", dictionary)
                # # print("===extra=====", extra)
                for model_class, keys_map in dictionary.items():
                    if not isinstance(model_class, type):
                        continue
                    keys_list = keys_map.keys()
                    # print("keys_map", keys_map)
                    # print("keys_list", keys_list)
                    # if isinstance(model_field, list):
                    employees_parameters = Employees_Parameters.objects.filter(
                        employee=employee,
                        employees_parameters__property_name__in=keys_list
                    ).select_related('employees_parameters')

                    defaults = {}
                    lookup = {'employee': employee}

                    for parameter in employees_parameters:
                        model_field = keys_map[parameter.employees_parameters.property_name]
                        value = parameter.value

                        # это можно удалить после импорта.
                        if model_class.__name__ == RateOfPay.__name__ and model_class.__module__ == RateOfPay.__module__:
                            if model_field in ["base_rate", "office_rate", "bonus_rate"]:
                                try:
                                    value = Decimal(value.replace("$", ""))
                                except Exception:
                                    print("================ERROR================")
                                    print("Decimal id NOT Decimal __ --------------------========")
                                    print("User_email __ --------------------========", employee.email)
                                    print("model_field", model_field)
                                    print("value", value)
                                    value = Decimal(543.21)

                        defaults[model_field] = value
                        lookup[model_field] = value

                    if defaults:
                        if extra:
                            # print("extra", extra)
                            for key, value in extra.items():
                                defaults[key] = value
                                lookup[key] = value
                        # print("model_class", str(model_class))
                        # print("lookup", lookup)
                        # print("defaults", defaults)
                        try:
                            model_class.objects.update_or_create(
                                **lookup,
                                defaults=defaults
                            )
                        except Exception as e:
                            print("model_class", model_class)
                            print("defaults", defaults)
                            error_message = str(e)
                            raise Exception(error_message) from None
