import copy
import datetime
import logging
import traceback
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, Optional

from django.contrib.auth.models import User
from django.db import transaction, IntegrityError

from company.models.EmployeesParameters import Employees_Parameters
from core.models import Employee_Last_Updates
from core.models.EmployeeLastUpdates import ApiType
from core.models.FieldsSettings import Fields_Settings, Type
from core.services.SanitazerService import SanitazerService
from exchange.models import Contacts_Prop
from company.models.Employees import *
from django.utils.timezone import now


class EmployeesService:
    # field_mappings = {
    #     "varchar": ("issue_date", "mspa_defaults"),
    #     "MSPA Expiration Date": ("expiration_date", "mspa_defaults"),
    #     "MSPA Number": ("MSPA_number", "mspa_defaults"),
    #     "varchar": ("link_to_document", "mspa_defaults"),
    #
    #     "url": ("link_to_document", "crew_time_report_defaults")
    # }

    dictionary_list = [
        {
            MSPA: {
                # "??": "issue_date",
                # "MSPA Expiration Date": "expiration_date",
                "MSPA Expiration Date": "expiration_date",
                "MSPA Number": "MSPA_number",
                # "??": "link_to_document",
            }
        },
        {
            IdentificationDocuments: {
                # "??": "type",
                "Driver's License Issue Date": "issue_date",
                "Driver's License Expiration Date": "expiration_date",
                "Driver's License State, Number": "number",
                # "??": "link_to_document",
                "Driver's License Endorsements": "endorsement",
                "Driver's License Restrictions": "restriction",
            },
            "extra": {"type": IdentificationDocumentsType.DL.name}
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
            "extra": {"type": IdentificationDocumentsType.MEDICAL_CARD.name}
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
            "extra": {"type": IdentificationDocumentsType.PASSPORT.name}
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
            "extra": {"type": IdentificationDocumentsType.SSN.name}
        },
        {
            DispatchingStatus: {
                "Dispatch Status Update Date": "date",
                "Dispatch Status Update Time": "time",
                # "??": "notes",
                # "??": "negative_interaction",
                # "??": "dispatch_status",
                "Dispatch Call Status": "dispatch_status",
                "Dispatch Category": "dispatch_category",
                # "??": "ETA",
                "ETA, Late, Dispatch": "ETA",
                # "location": "location",
            }
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2015": "date"
            },
            "extra": {"year": "2015"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2016": "date"
            },
            "extra": {"year": "2016"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2017": "date"
            },
            "extra": {"year": "2017"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2018": "date"
            },
            "extra": {"year": "2018"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2019": "date"
            },
            "extra": {"year": "2019"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2020": "date"
            },
            "extra": {"year": "2020"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2021": "date"
            },
            "extra": {"year": "2021"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2022": "date"
            },
            "extra": {"year": "2022"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2023": "date"
            },
            "extra": {"year": "2023"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2024": "date"
            },
            "extra": {"year": "2024"}
        },
        {
            CompanyManifest: {
                # "??": "year"
                "Manifest Date, 2025": "date"
            },
            "extra": {"year": "2025"}
        },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2018, PreSeason": "result"
        #     },
        #     "extra": {"date": "2018"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2019, PreSeason": "result"
        #     },
        #     "extra": {"date": "2019"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2020, PreSeason": "result"
        #     },
        #     "extra": {"date": "2020"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2021, PreSeason": "result"
        #     },
        #     "extra": {"date": "2021"}
        # },
        # {
        #     DrugTest: {
        #         # "??": "date",
        #         "Drug Test, 2022, PreSeason": "result"
        #     },
        #     "extra": {"date": "2022"}
        # },
        {
            DrugTest: {
                # "??": "date",
                "Drug Test, 2023, Preseason": "result"
            },
            "extra": {"date": "2023-01-01"}
        },
        {
            DrugTest: {
                # "??": "date",
                "Drug Test, 2024, Preseason": "result"
            },
            "extra": {"date": "2024-01-01"}
        },
        {
            DrugTest: {
                # "??": "date",
                "Drug Test, 2025, Preseason": "result"
            },
            "extra": {"date": "2025-01-01"}
        },
        # {
        #     NomexCheckOut: {
        #         "??": "date",
        #         "??": "pants_serial_number",
        #         "??": "shirt_serial_number",
        #     }
        # },
        # {
        #     NomexCheckIn: {
        #         "??": "date",
        #         "??": "pants_serial_number",
        #         "??": "shirt_serial_number",
        #     }
        # },
        {  # TO-DO
            EmploymentPacket: {
                "2024 Employee Packet": "packet_name",
                "Pack Test Date": "date_sent",
                # "??": "date_signed",
                # "??": "link_to_document",
            },
            "extra": {"date_sent": "2024-01-01"}
        },
        {
            EmploymentPacket: {
                "2025 Employee Packet": "packet_name",
                "Pack Test Date": "date_sent",
                # "??": "date_signed",
                # "??": "link_to_document",
            },
            "extra": {"date_sent": "2025-01-01"}
        },
        {
            IQCCard: {
                #         "??": "position",
                "IQC Provider": "pack_test",
                # "2024 IQC": "date",
            }
        },
        {
            IQCCard: {
                #         "??": "position",
                # "IQC Provider": "pack_test",
                "2024 IQC": "date",
            }
        },
        {
            IQCCard: {
                #         "??": "position",
                # "IQC Provider": "pack_test",
                "2025 IQC": "date",
            }
        },
        {
            IQCCard: {
                #         "??": "position",
                # "IQC Provider": "pack_test",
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
            "extra": {"availability_status": AvailabilityStatus.AVAILABLE.name}
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Refresher 2024": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Refresher 2025": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "RT-130 Webinar 2020": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "RT-130 Webinar 2021": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "RT-130 Webinar 2022": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "RT-130 Webinar 2023": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "RT-130 Webinar 2024": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "RT-130 Webinar 2025": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S130": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S130 Online Component": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S-131": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S190": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S-190 Webinar": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S-212": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S-230": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "S-290": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "L180": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "L-180 Webinar": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "ICS100": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "IS-200.b": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "I700": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "M-410": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test 2020": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test 2021": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test 2022": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test 2023": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test 2024": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test 2025": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Pack Test Date": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Student: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "Driver Training": "date",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        {
            Notes: {
                # "??": "course",
                # "??": "test_score",
                # "??": "instructor",
                "text_body": "body",
                # "??": "online_component",
                # "??": "location",
                # "??": "document",
            },
        },
        # we don't use it
        #     CurrentAssigned: {
        #         "date": "date"
        #     }
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay": "base_rate",  # TODO не работают Currency из Exchange
        #         # "Bonus Rate, 2021": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2018"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2019": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2019"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2020": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2020"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2021": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2021"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2022": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2022"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2023": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2023"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2024": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2024"}
        # },
        # {
        #     RateOfPay: {
        #         "Rate of Pay, 2025": "base_rate",
        #         # "??": "bonus_rate",
        #         # "??": "office_rate",
        #     },
        #     "extra": {"year": "2025"}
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

    def set_contact(self, employee_obj):
        self.employee_obj = employee_obj
        return self.employee_obj

    def update_or_create_contact(
            self,
            contact_id,
            email,
            last_modified_time,
            last_modified_name,
            datetime_created,
            status_code=Employees.StatusCode.NEW,
            # contact_parameters=None
    ):
        max_attempts = 4
        attempt = 0

        while attempt < max_attempts:
            try:
                existing_employee = Employees.objects.filter(contact_id=contact_id, email=email).first()

                if existing_employee:
                    self.employee_obj = existing_employee
                    self.employee_obj.last_modified_time = last_modified_time
                    self.employee_obj.last_modified_name = last_modified_name
                    self.employee_obj.datetime_created = datetime_created
                    self.employee_obj.status_code = status_code
                    self.employee_obj.test = 0
                    self.employee_obj.save()
                    created = False
                else:
                    self.employee_obj, created = Employees.objects.get_or_create(
                        contact_id=contact_id,
                        email=email,
                        defaults={
                            "last_modified_time": last_modified_time,
                            "last_modified_name": last_modified_name,
                            "datetime_created": datetime_created,
                            "status_code": status_code,
                            "test": 0,
                        }
                    )
                break

            except IntegrityError as e:
                if "Duplicate entry" in str(e):
                    attempt += 1
                    email = f"{email}_duplicate_{attempt}"
                else:
                    raise
        else:
            raise Exception("Failed to create or update employee after multiple attempts.")

        return self.employee_obj, created

    def update_or_create_contact_OLD(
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

    def do_update_or_create_contact_parameters(self, modified_by=None):
        self.do_update_or_create_contact_parameters_fields(parameters_fields=self.get_contact_parameters(), modified_by=modified_by)
        return
        # parameters_fields, relations_fields = self.extract_relations_and_parameters_fields()
        # self.do_update_or_create_contact_parameters_fields(parameters_fields=parameters_fields)
        # self.do_update_or_create_contact_relations_fields(relations_fields=relations_fields)

    def do_update_or_create_contact_parameters_fields(self, parameters_fields: Dict[Contacts_Prop, Any], modified_by: Optional[str] = None):
        new_params_prop_to_val = {}
        existing_params_prop_to_val = {}
        to_delete_params_prop_to_val = {}
        new_params_obj = []
        existing_params_obj = []
        to_delete_params_obj = []
        incoming_values = {}

        contacts_prop_ids = [prop.id for prop in parameters_fields.keys()]

        existing_objs = Employees_Parameters.objects.filter(
            contacts_prop_id__in=contacts_prop_ids,
            employee=self.employee_obj
        ).select_related("contacts_prop")

        # Оптимизированный словарь, ключ — ID
        existing_objs_dict = {obj.contacts_prop_id: obj for obj in existing_objs}

        update_time = now()

        for contacts_prop_i, value in parameters_fields.items():
            if contacts_prop_i:
                obj = existing_objs_dict.get(contacts_prop_i.id)
                if obj:
                    incoming_values[contacts_prop_i.property_name] = value
                    if value in [None, "", []]:
                        to_delete_params_obj.append(obj)
                        to_delete_params_prop_to_val[contacts_prop_i] = None
                    elif obj.value != value:
                        obj.value = value
                        obj.modified_by = modified_by
                        obj.updated_at = update_time
                        existing_params_obj.append(obj)
                        existing_params_prop_to_val[contacts_prop_i] = value
                elif value not in [None, "", []]:
                    new_obj = Employees_Parameters(
                        contacts_prop=contacts_prop_i,
                        employee=self.employee_obj,
                        value=value,
                        modified_by=modified_by,
                        updated_at=update_time
                    )
                    if contacts_prop_i.property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME and value:
                        try:
                            new_obj.value_date = datetime.datetime.strptime(value, contacts_prop_i.datetime_format)
                        except (ValueError, TypeError):
                            new_obj.value_date = None

                    new_params_obj.append(new_obj)
                    new_params_prop_to_val[contacts_prop_i] = value

        with transaction.atomic():
            if new_params_obj:
                Employees_Parameters.objects.bulk_create(new_params_obj)
            if existing_params_obj:
                Employees_Parameters.objects.bulk_update(existing_params_obj, ["value", "value_date", "updated_at", "modified_by"])
            if to_delete_params_obj:
                Employees_Parameters.objects.filter(id__in=[obj.id for obj in to_delete_params_obj]).delete()

        # === Синхронизация после bulk ===
        # params_objs = Employees_Parameters.objects.filter(employee=self.employee_obj) # To force update all parameters in Employees
        params_objs = new_params_obj + existing_params_obj
        self.sync_bulk_parameters(params_objs)

        # Итоговые изменения сохраняются как раньше
        self._new_params = new_params_prop_to_val
        self._updated_params = existing_params_prop_to_val
        self._delete_params = to_delete_params_prop_to_val

        self.generate_entities_from_contact_params(employee=self.employee_obj)

    # === Метод для синхронизации value_date и phone после bulk ===
    def sync_bulk_parameters(self, instances):
        employees_to_update = {}

        for instance in instances:
            if instance.contacts_prop.property_name == "MobilePhone":
                employees_to_update.setdefault(instance.employee.id, {})["phone"] = instance.value
            if instance.contacts_prop.property_name == "Email":
                employees_to_update.setdefault(instance.employee.id, {})["email"] = instance.value
            elif instance.contacts_prop.property_name == "given_name":
                employees_to_update.setdefault(instance.employee.id, {})["first_name"] = instance.value
            elif instance.contacts_prop.property_name == "middle_name":
                employees_to_update.setdefault(instance.employee.id, {})["middle_name"] = instance.value
            elif instance.contacts_prop.property_name == "surname":
                employees_to_update.setdefault(instance.employee.id, {})["last_name"] = instance.value
            elif instance.contacts_prop.property_name == "job_title":
                employees_to_update.setdefault(instance.employee.id, {})["job_title"] = instance.value

            if instance.contacts_prop.property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME and instance.value:
                try:
                    instance.value_date = datetime.datetime.strptime(instance.value, instance.contacts_prop.datetime_format)
                except (ValueError, TypeError):
                    instance.value_date = None

        if employees_to_update:
            with transaction.atomic():
                update_objs = []
                fields_to_update = set()
                seen_emails = {}

                for eid, fields in employees_to_update.items():
                    email = fields.get("email")

                    # Удаляем пустой email
                    if email in [None, ""]:
                        fields.pop("email", None)
                    else:
                        # Проверяем, не дублируется ли email между разными id
                        if email in seen_emails and seen_emails[email] != eid:
                            logger = logging.getLogger("my_log")
                            logger.error(
                                "\n= ERROR = Duplicate email detected =\n"
                                f"Duplicate email detected: {email} for employees {seen_emails[email]} and {eid}"
                            )
                            fields.pop("email", None)
                        else:
                            seen_emails[email] = eid

                    update_objs.append(Employees(id=eid, **fields))
                    fields_to_update.update(fields.keys())

                if update_objs and fields_to_update:
                    Employees.objects.bulk_update(update_objs, list(fields_to_update))

        # Только объекты с ID
        instances_with_id = [obj for obj in instances if obj.id]

        if instances_with_id:
            Employees_Parameters.objects.bulk_update(instances_with_id, ["value_date"])

    # @staticmethod
    # def get_defaults_from_incoming_values(keys_map: dict, incoming_values: dict) -> dict:
    #     defaults = {}
    #     for friendly_key, model_field in keys_map.items():
    #         if friendly_key in incoming_values:
    #             value = incoming_values[friendly_key]
    #             defaults[model_field] = value
    #         else:
    #             defaults[
    #                 model_field] = None  # или вообще тут значения брать из таблицы Employees_Parameters Или другое значение по умолчанию, если необходимо
    #
    #     return defaults

    # def do_update_or_create_contact_relations_fields(self, relations_fields: Dict[Contacts_Prop, Any]):
    #     # This is an old idea and method in its infancy
    #     mspa_defaults = {}
    #     identification_documents_defaults = {}
    #
    #     for contacts_prop_i, value in relations_fields.items():
    #         field_name, defaults_key = self.field_mappings[contacts_prop_i.property_name]
    #         self._updated_params[contacts_prop_i] = value
    #         if defaults_key == "mspa_defaults":
    #             mspa_defaults[field_name] = value
    #         elif defaults_key == "identification_documents_defaults":
    #             identification_documents_defaults[field_name] = value
    #
    #     if mspa_defaults:
    #         MSPA.objects.update_or_create(
    #             contact=self.employee_obj,
    #             # is_primary=True,
    #             defaults=mspa_defaults
    #         )
    #
    #     if identification_documents_defaults:
    #         IdentificationDocuments.objects.update_or_create(
    #             contact=self.employee_obj,
    #             # is_primary=True,
    #             defaults=identification_documents_defaults
    #         )

    # рабочий метод, но скою за ненадобностю
    # def extract_relations_and_parameters_fields(self) -> Tuple[Dict[Contacts_Prop, Any], Dict[Contacts_Prop, Any]]:
    #     contact_parameters = self.get_contact_parameters()
    #     relations_fields = {}
    #     parameters_fields = {}
    #     for contacts_prop_i, value in contact_parameters.items():
    #         if contacts_prop_i.property_name in self.field_mappings:
    #             relations_fields[contacts_prop_i] = value
    #         else:
    #             parameters_fields[contacts_prop_i] = value
    #     return parameters_fields, relations_fields

    # рабочий метод, но скрою за ненадобностю
    # def _set_prop_obj_by_property_name_dict(self, contact_parameters):
    #     parameters_keys_list = list(contact_parameters.keys())
    #     contacts_prop_obj = Contacts_Prop.objects.filter(visibility=True, property_name__in=parameters_keys_list)
    #     self._prop_obj_by_property_name_dict = {obj.property_name: obj for obj in contacts_prop_obj}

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

    def generate_entities_from_contact_params(self, employee: Employees):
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
                    # print("model_class", model_class)
                    # print("keys_list", keys_list)
                    # if isinstance(model_field, list):
                    employees_parameters = Employees_Parameters.objects.filter(
                        employee=employee,
                        contacts_prop__property_name__in=keys_list
                    ).select_related('contacts_prop')

                    defaults = {}
                    lookup = {'employee': employee}

                    for parameter in employees_parameters:
                        model_field = keys_map[parameter.contacts_prop.property_name]
                        value = parameter.value
                        value = SanitazerService.normalize_from_str_by_property_type(
                            value=value,
                            property_type=parameter.contacts_prop.property_type,
                            output_format=parameter.contacts_prop.datetime_format
                        )

                        # это можно удалить после импорта.
                        if model_class.__name__ == RateOfPay.__name__ and model_class.__module__ == RateOfPay.__module__:
                            if model_field in ["base_rate", "office_rate", "bonus_rate"]:
                                try:
                                    value = Decimal(value.replace("$", "")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                                except Exception:
                                    print("================ERROR================")
                                    print("Decimal id NOT Decimal __ --------------------========")
                                    print("User_email __ --------------------========", employee.email)
                                    print("model_field: ", model_field)
                                    print("value", value)
                                    value = Decimal(543.21).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                                    logger = logging.getLogger("my_log")
                                    logger.error(
                                        "\n================ ERROR ================\n"
                                        f"User_email    : {employee.email}\n"
                                        f"model_field   : {model_field}\n"
                                        f"value         : {value}\n"
                                        f"type          : {type(value)}\n"
                                    )

                        if model_class.__name__ == DispatchingStatus.__name__ and model_class.__module__ == DispatchingStatus.__module__:
                            if model_field == "dispatch_status":
                                try:
                                    value = DispatchingStatus.get_dispatch_status_key(value)
                                except Exception:
                                    print("================ERROR================")
                                    print("User_email __ --------------------========", employee.email)
                                    print("model_field: ", model_field)
                                    print("value", value)
                                    print("type", type(value))
                                    value = None
                                    logger = logging.getLogger("my_log")
                                    logger.error(
                                        "\n================ ERROR ================\n"
                                        f"User_email    : {employee.email}\n"
                                        f"model_field   : {model_field}\n"
                                        f"value         : {value}\n"
                                        f"type          : {type(value)}\n"
                                    )

                        if model_class.__name__ == MSPA.__name__ and model_class.__module__ == MSPA.__module__:
                            if model_field == "expiration_date":
                                try:
                                    value = SanitazerService.datetime_str_to_datetime(value)
                                except Exception:
                                    print("================ERROR================")
                                    print("User_email __ --------------------========", employee.email)
                                    print("model_field: ", model_field)
                                    print("value", value)
                                    print("type", type(value))
                                    value = None
                                    logger = logging.getLogger("my_log")
                                    logger.error(
                                        "\n================ ERROR ================\n"
                                        f"User_email    : {employee.email}\n"
                                        f"model_field   : {model_field}\n"
                                        f"value         : {value}\n"
                                        f"type          : {type(value)}\n"
                                    )

                        if model_class.__name__ == IdentificationDocuments.__name__ and model_class.__module__ == IdentificationDocuments.__module__:
                            if model_field == "expiration_date":
                                try:
                                    if not isinstance(value, datetime.date):
                                        value = SanitazerService.datetime_str_to_datetime(value)
                                except Exception:
                                    print("================ERROR================")
                                    print("User_email __ --------------------========", employee.email)
                                    print("model_field: ", model_field)
                                    print("value", value)
                                    print("type", type(value))
                                    value = None
                                    logger = logging.getLogger("my_log")
                                    logger.error(
                                        "\n================ ERROR ================\n"
                                        f"User_email    : {employee.email}\n"
                                        f"model_field   : {model_field}\n"
                                        f"value         : {value}\n"
                                        f"type          : {type(value)}\n"
                                    )

                        if model_class.__name__ == Student.__name__ and model_class.__module__ == Student.__module__:
                            if parameter.contacts_prop.property_name in [
                                "Refresher 2024",
                                "Refresher 2025",
                            ]:
                                training_type = TrainingType.objects.get(name="RT-130")

                            if parameter.contacts_prop.property_name in [
                                "RT-130 Webinar 2020",
                                "RT-130 Webinar 2021",
                                "RT-130 Webinar 2022",
                                "RT-130 Webinar 2023",
                                "RT-130 Webinar 2024",
                                "RT-130 Webinar 2025",
                            ]:
                                training_type = TrainingType.objects.get(name="RT-130 Webinar")

                            if parameter.contacts_prop.property_name in [
                                "S130",
                            ]:
                                training_type = TrainingType.objects.get(name="S-130")

                            if parameter.contacts_prop.property_name in [
                                "S130 Online Component",
                            ]:
                                training_type = TrainingType.objects.get(name="S-130 Online Component")

                            if parameter.contacts_prop.property_name in [
                                "S-131",
                            ]:
                                training_type = TrainingType.objects.get(name="S-131")

                            if parameter.contacts_prop.property_name in [
                                "S190",
                            ]:
                                training_type = TrainingType.objects.get(name="S-190")

                            if parameter.contacts_prop.property_name in [
                                "S-190 Webinar",
                            ]:
                                training_type = TrainingType.objects.get(name="S-190 Webinar")

                            if parameter.contacts_prop.property_name in [
                                "S-212",
                            ]:
                                training_type = TrainingType.objects.get(name="S-212")

                            if parameter.contacts_prop.property_name in [
                                "S-230",
                            ]:
                                training_type = TrainingType.objects.get(name="S-230")

                            if parameter.contacts_prop.property_name in [
                                "S-290",
                            ]:
                                training_type = TrainingType.objects.get(name="S-290")

                            if parameter.contacts_prop.property_name in [
                                "L180",
                            ]:
                                training_type = TrainingType.objects.get(name="L-180")

                            if parameter.contacts_prop.property_name in [
                                "L-180 Webinar",
                            ]:
                                training_type = TrainingType.objects.get(name="L-180 Webinar")

                            if parameter.contacts_prop.property_name in [
                                "ICS100",
                            ]:
                                training_type = TrainingType.objects.get(name="IS-100")

                            if parameter.contacts_prop.property_name in [
                                "IS-200.b",
                            ]:
                                training_type = TrainingType.objects.get(name="IS-200")

                            if parameter.contacts_prop.property_name in [
                                "I700",
                            ]:
                                value = SanitazerService.datetime_str_to_datetime(value)
                                training_type = TrainingType.objects.get(name="IS-700")

                            if parameter.contacts_prop.property_name in [
                                "M-410",
                            ]:
                                training_type = TrainingType.objects.get(name="M-410")

                            if parameter.contacts_prop.property_name in [
                                "Pack Test 2020",
                                "Pack Test 2021",
                                "Pack Test 2022",
                                "Pack Test 2023",
                                "Pack Test 2024",
                                "Pack Test 2025",
                            ]:
                                if isinstance(value, datetime.date):
                                    value = value.strftime("%Y-%m-%d")
                                elif isinstance(value, str):
                                    value = value.split(" ")[0]
                                training_type = TrainingType.objects.get(name="Pack Test")

                            if parameter.contacts_prop.property_name in [
                                "Pack Test Date",
                            ]:
                                value = value.strftime("%Y-%m-%d")
                                training_type = TrainingType.objects.get(name="Pack Test")

                            if parameter.contacts_prop.property_name in [
                                "Driver Training",
                            ]:
                                training_type = TrainingType.objects.get(name="Driver Training")

                            if training_type:
                                course_obj, created = Course.objects.get_or_create(
                                    training_type=training_type,
                                    defaults={"training_type": training_type}
                                )
                                try:
                                    training_class_obj, created = TrainingClass.objects.get_or_create(
                                        course=course_obj,
                                        date=value,
                                        defaults={"course": course_obj, "date": value}
                                    )
                                    model_field = "training_class"
                                    value = training_class_obj
                                except Exception:
                                    print("___")
                                    print("EEERRRRRRRRRRRRRROOOOOOORRRRRRRRRRRRR")
                                    print("property_name", parameter.contacts_prop.property_name)
                                    print("value", value)
                                    print("type(val)", type(value))
                                    logger = logging.getLogger("my_log")
                                    logger.error(
                                        "\n================ ERROR ================\n"
                                        f"property_name    : {parameter.contacts_prop.property_name}\n"
                                        f"value         : {value}\n"
                                        f"type          : {type(value)}\n"
                                    )
                                    continue

                        defaults[model_field] = value
                        lookup[model_field] = value

                    if defaults:
                        if extra:
                            # print("extra", extra)
                            for key, value in extra.items():
                                defaults[key] = value
                                lookup[key] = value
                        try:
                            obj, created = model_class.objects.get_or_create(**lookup, defaults=defaults)
                            if created:
                                obj.modified_by = employee.last_modified_name
                                obj.save(update_fields=["modified_by"])
                            # model_class.objects.update_or_create(
                            #     **lookup,
                            #     defaults=defaults
                            # )
                        except Exception as e:
                            print("EEERRRRRRRRRRRRRROOOOOOORRRRRRRRRRRRR")
                            print("model_class", model_class)
                            print("lookup", lookup)
                            print("defaults", defaults)
                            error_message = str(e)
                            logger = logging.getLogger("my_log")
                            logger.error(
                                "\n================ ERROR ================\n"
                                f"model_class    : {model_class}\n"
                                f"lookup         : {lookup}\n"
                                f"defaults          : {defaults}\n"
                                f"error_message          : {str(e)}\n"
                                f"traceback      : {traceback.format_exc()}\n"
                            )

    @staticmethod
    def save_or_update_employee_last_updates(
            contact_id: str,
            type_api: ApiType,
            date_updated=None,
            date_updated_str: str = None
    ):
        with transaction.atomic():
            obj, created = Employee_Last_Updates.objects.update_or_create(
                type=type_api.name,
                defaults={
                    "contact_id": contact_id,
                    "date_updated": date_updated,
                    "date_updated_str": str(date_updated_str),
                    "updated_at": now(),
                }
            )
        return obj

    @staticmethod
    def get_employee_last_updates(type_api: ApiType):
        return Employee_Last_Updates.objects.get(type=type_api.name)

    @staticmethod
    def get_all_fields_for_employee_table():
        contacts_prop_columns_list = list(Contacts_Prop.objects.filter(visibility=True, param_mirror=False).values_list("property_name", flat=True))

        from company.constants import RELATIONS_PARAMS
        columns = contacts_prop_columns_list + RELATIONS_PARAMS
        return sorted(columns, key=str.lower)

    @staticmethod
    def get_fields_for_employee_table(user=None, type_param=None):
        user = User.objects.get(id=1)
        if type_param not in Type.__members__:
            raise
        columns = Fields_Settings.objects.filter(user=user, type=type_param).values_list("fields", flat=True).first()
        if columns:
            return columns

        return EmployeesService.get_all_fields_for_employee_table()

    @staticmethod
    def get_employee_filter_fields():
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
        return {
            "fields_date": sorted(fields_date, key=str.lower),
            "fields_str": sorted(fields_str, key=str.lower),
        }
