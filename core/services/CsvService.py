import csv
from datetime import datetime
from io import TextIOWrapper
from typing import Union
from django.core.files.uploadedfile import UploadedFile
from django.db import connection
from django.utils.timezone import make_aware

from company.models import Fire, Crew, FireRun, Employees, Employees_Parameters, DayOnFire
from core.models import Import_Row
from core.models.ImportRow import Status
import logging


class CsvService:
    def __init__(self):
        self.file = None
        self.rows_processed = 0
        self.rows_skipped = 0
        self.errors = []

    def set_file(self, uploaded_file: Union[UploadedFile, TextIOWrapper]):
        self.file = uploaded_file

    # def import_data2(self):
    #     decoded = self._get_decoded_file()
    #     reader = csv.DictReader(decoded)
    #     with connection.cursor() as cursor:
    #         cursor.execute(f"TRUNCATE TABLE {Import_Row._meta.db_table};")
    #
    #     for row_num, row in enumerate(reader, start=1):
    #         Import_Row.objects.create(
    #             raw_data=row,
    #             status=Status.PENDING.name
    #         )
    #
    #     return {
    #         "status": "ok",
    #     }

    def import_data(self):
        decoded = self._get_decoded_file()
        reader = csv.DictReader(decoded)

        # рабочая штука. Просто закометрирую чистку таблиц про импорте.!
        with connection.cursor() as cursor:
            cursor.execute(f"TRUNCATE TABLE {Import_Row._meta.db_table};")
        #     cursor.execute(f"DELETE FROM {FireRun._meta.db_table};")
        #     cursor.execute(f"DELETE FROM {Crew._meta.db_table};")
        #     cursor.execute(f"DELETE FROM {Fire._meta.db_table};")
        # exit()

        rows = []
        for row in reader:
            rows.append(Import_Row(
                raw_data=row,
                status=Status.PENDING.name
            ))

        Import_Row.objects.bulk_create(rows, batch_size=1000)

        return {
            "status": "ok",
        }

    def handle_data(self):
        rows = Import_Row.objects.filter(status=Status.PENDING.name)
        for row in rows:
            print("row", row.raw_data)
            try:
                fire_instance, _ = self._process_Fire(row.raw_data)  # 🔥Fire
                crew_instance, _ = self._process_Crew(row.raw_data, fire_instance=fire_instance)  # 👥Crew
                fire_run_instance = self._process_FireRun(row.raw_data, crew_instance=crew_instance)  # 🚒FireRun
                hotline_in_remarks_row = (row.raw_data.get("Hotline in Remarks? (Y/N)") or "").strip().upper()
                if hotline_in_remarks_row == "Y":
                    hotline_in_remarks_bool = True
                elif hotline_in_remarks_row == "N":
                    hotline_in_remarks_bool = False
                else:
                    hotline_in_remarks_bool = None
                # 📅DayOnFire
                # 📝Evaluation
                row.status = Status.OK.name
                row.save(update_fields=["status"])
                # self.rows_processed += 1
            except Exception as e:
                row.error = str(f"Row {row.id + 1}: {str(e)}")
                row.status = Status.FAILED.name
                row.save(update_fields=["error", "status"])
                # self.rows_skipped += 1
                # self.errors.append(f"Row {row.id}: {str(e)}")

        # return {
        #     "processed": self.rows_processed,
        #     "skipped": self.rows_skipped,
        #     "errors": self.errors,
        # }

    @staticmethod
    def get_status():
        return {
            "ok": Import_Row.objects.filter(status=Status.OK.name).count(),
            "failed": Import_Row.objects.filter(status=Status.FAILED.name).count(),
            "pending": Import_Row.objects.filter(status=Status.PENDING.name).count(),
        }

    @staticmethod
    def get_errors():
        return list(Import_Row.objects.filter(status=Status.FAILED.name).values_list("error", flat=True))

    def _get_decoded_file(self) -> TextIOWrapper:
        if isinstance(self.file, UploadedFile):
            return TextIOWrapper(self.file.file, encoding="utf-8-sig")
        return self.file

    # 🔥Fire
    def _process_Fire(self, row: dict):
        fire_number = (row.get("Fire Number") or "").strip()
        incident_type = (row.get("Incident Type") or "").strip()
        incident_name = (row.get("Incident Name") or "").strip()
        agency = (row.get("Agency") or "").strip()
        state = (row.get("State") or "").strip()

        return Fire.objects.get_or_create(
            fire_number=fire_number,
            incident_type=incident_type,
            incident_name=incident_name,
            agency=agency,
            state=state,
            # reliability_leaving=None
        )

    # 👥Crew
    def _process_Crew(self, row: dict, fire_instance: Fire):
        crew_name = (row.get("Crew Boss") or "").strip()
        c_number = (row.get("Crew Number") or "").strip()
        contract = (row.get("Contract Number") or "").strip()

        firefighter_name = crew_name
        # В функцию не выношу, просто это раскопирую везде -=
        employee_qs = get_employee_by_file_as(firefighter_name)
        count = employee_qs.count()

        if count == 0 or count > 1:
            last_first = firefighter_name.split(",", 1)
            last_name = last_first[0].strip()
            if " " in last_name:
                firefighter_name_modified = firefighter_name.replace(last_name, last_name.replace(" ", "'"))
                employee_qs = get_employee_by_file_as(firefighter_name_modified)
                count = employee_qs.count()
                if count == 1:
                    logger = logging.getLogger("my_import_csv")
                    emp_first = employee_qs.first().first_name
                    emp_last = employee_qs.first().last_name
                    emp_middle = employee_qs.first().middle_name
                    logger.debug(
                        f"crew_boss:\n"
                        f"{firefighter_name} => {emp_last}, {emp_first} {emp_middle}\n"
                    )

        employee = None
        if count == 1:
            employee = employee_qs.first()
        # elif count == 0:
            # raise Exception(f"No crew_boss found for: {firefighter_name}") # Решили, что это не обязательно поле теперь!
        # elif count > 1:
            # raise Exception(f"Multiple crew_boss found for: {firefighter_name}") # Решили, что это не обязательно поле теперь!

        # В функцию не выношу, просто это раскопирую везде =-

        crew = Crew.objects.get_or_create(
            fire=fire_instance,
            c_number=c_number,
            crew_name=crew_name,
            crew_boss=employee,
            contract=contract,
            # defaults={
            #     "crew_name": crew_name,
            #     "contract": contract,
            # }
        )
        return crew

    # 🚒FireRun
    def _process_FireRun(self, row: dict, crew_instance: Crew):
        firefighter_name = (row.get("Firefighter Name") or "").strip()

        # В функцию не выношу, просто это раскопирую везде -=
        employee_qs = get_employee_by_file_as(firefighter_name)
        count = employee_qs.count()

        if count == 0 or count > 1:
            last_first = firefighter_name.split(",", 1)
            last_name = last_first[0].strip()
            if " " in last_name:
                firefighter_name_modified = firefighter_name.replace(last_name, last_name.replace(" ", "'"))
                employee_qs = get_employee_by_file_as(firefighter_name_modified)
                count = employee_qs.count()
                if count == 1:
                    logger = logging.getLogger("my_import_csv")
                    emp_first = employee_qs.first().first_name
                    emp_last = employee_qs.first().last_name
                    emp_middle = employee_qs.first().middle_name
                    logger.debug(
                        f"firefighter_name:\n"
                        f"{firefighter_name} => {emp_last}, {emp_first} {emp_middle}\n"
                    )

        if count == 0:
            raise Exception(f"No employee found for: {firefighter_name}")
        elif count > 1:
            raise Exception(f"Multiple employees found for: {firefighter_name}")

        employee = employee_qs.first()
        # В функцию не выношу, просто это раскопирую везде =-

        crwb_potential = ""  # not used
        rating = (row.get("Rating") or "").strip()
        ranking = (row.get("Ranking") or "").strip()
        professionalism_rating = ""  # not used
        attitude_rating = ""  # not used
        sawyer_rating = ""  # not used
        month_year = (row.get("Month/Year") or "").strip()
        hotline_shifts = (row.get("Hotline Shifts") or "").strip()
        start_date = (row.get("Start Date") or "").strip() #TODO из строки в дату "8/29/2023"
        job_code = (row.get("Job Code") or "").strip()
        operational_periods = (row.get("Operational Periods") or "").strip()
        total_shift_tickets = (row.get("Total Shift Tickets") or "").strip()
        activity_code = (row.get("Activity Code (WF)") or "").strip()
        fuel_type = (row.get("Fuel Type 1-4") or "").strip()
        fire_size = (row.get("Fire Size A, B, C, D, E, F, G") or "").strip()
        eval_hotline = (row.get("Eval Hotline? (B/LC/HL/NA)") or "").strip()
        hotline_in_remarks = (row.get("Hotline in Remarks? (Y/N)") or "").strip()


        operational_periods = int(operational_periods.strip()) if operational_periods and operational_periods.strip().isdigit() else 0
        total_shift_tickets = int(total_shift_tickets.strip()) if total_shift_tickets and total_shift_tickets.strip().isdigit() else 0

        parsed_datetime = datetime.strptime(start_date, "%m/%d/%Y")
        start_date = make_aware(parsed_datetime)

        return FireRun.objects.get_or_create(
            employee=employee,
            firefighter_name=firefighter_name,
            crew=crew_instance,
            CRWB_potential=crwb_potential,
            rating=rating,
            ranking=ranking,
            professionalism_rating=professionalism_rating,
            attitude_rating=attitude_rating,
            sawyer_rating=sawyer_rating,
            month_year=month_year,
            start_date=start_date,
            hotline_shifts=hotline_shifts,
            job_title=job_code,
            activity_code=activity_code,
            fuel_type=fuel_type,
            fire_size=fire_size,
            eval_hotline=eval_hotline,
            hotline_in_remarks=hotline_in_remarks,
            operational_periods=operational_periods,
            total_shift_tickets=total_shift_tickets,
        )

    # 📅DayOnFire
    def _process_DayOnFire(self, row: dict, fire_run: FireRun):
        return DayOnFire.objects.get_or_create(
            # fire_run = fire_run
            # crew_time_report =
            # job_title =
            # clockin1 =
            # clockout1 =
            # clockin2 =
            # clockout2 =
            # hours_per_day =
            # document =
            # job_title =
            # total_shift_tickets =
            # operational_periods =
        )

def get_employee_by_file_as(file_as: str):
    logger = logging.getLogger("my_import_csv")
    file_as = file_as.strip()

    # 1. Жестко по contacts_prop_id=157
    employee_ids = Employees_Parameters.objects.filter(
        contacts_prop_id=157,
        value__iexact=file_as
    ).values_list("employee_id", flat=True)

    employees = Employees.objects.filter(id__in=employee_ids)
    count = employees.count()

    if count == 1:
        # logger.debug(f"[file_as:prop_id=157] '{file_as}' → {employees.first().id}")
        return employees

    logger.debug(f"[file_as fallback] '{file_as}' → {count} matches, fallback to fuzzy search")
    return find_employee_by_file_as_fuzzy(file_as)


def find_employee_by_file_as_fuzzy(file_as: str):
    logger = logging.getLogger("my_import_csv")
    file_as = file_as.strip()
    if "," not in file_as:
        logger.debug(f"[fuzzy fail] '{file_as}' — no comma, cannot parse")
        return Employees.objects.none()

    last_name, rest = [part.strip() for part in file_as.split(",", 1)]
    rest_parts = rest.split()

    from django.db.models import Q, OuterRef, Subquery

    if len(rest_parts) == 2:
        first_name, middle_name = rest_parts
        variants = [
            {"first": first_name, "middle": middle_name},
            {"first": middle_name, "middle": first_name},
        ]
    elif len(rest_parts) == 1:
        variants = [{"first": rest_parts[0], "middle": None}]
    else:
        logger.debug(f"[fuzzy fail] '{file_as}' — too many parts after comma")
        return Employees.objects.none()

    matched_ids = set()

    for v in variants:
        first_qs = Employees_Parameters.objects.filter(
            employee=OuterRef("pk"),
            contacts_prop__property_name="given_name",
            value__iexact=v["first"]
        )

        last_qs = Employees_Parameters.objects.filter(
            employee=OuterRef("pk"),
            contacts_prop__property_name="surname",
            value__iexact=last_name
        )

        if v["middle"]:
            middle_qs = Employees_Parameters.objects.filter(
                employee=OuterRef("pk"),
                contacts_prop__property_name="middle_name",
                value__iexact=v["middle"]
            )
            middle_q = Q(
                id__in=Employees.objects.annotate(
                    has_middle=Subquery(middle_qs.values("value")[:1])
                ).values_list("id", flat=True)
            )
        else:
            middle_q = Q(
                id__in=Employees.objects.exclude(
                    employees_parameters_entries__contacts_prop__property_name="middle_name"
                )
            )

        query = Employees.objects.annotate(
            has_first=Subquery(first_qs.values("value")[:1]),
            has_last=Subquery(last_qs.values("value")[:1]),
        ).filter(has_first__isnull=False, has_last__isnull=False).filter(middle_q)

        count = query.count()
        if count == 1:
            # logger.debug(f"[fuzzy exact] '{file_as}' → {v['first']} {v.get('middle', '')} {last_name}")
            return query
        elif count > 1:
            logger.debug(f"[fuzzy multi] '{file_as}' → {count} matches for variant: {v}")

        matched_ids.update(query.values_list("id", flat=True))

    if matched_ids:
        logger.debug(f"[fuzzy loose] '{file_as}' → {len(matched_ids)} possible matches (loose)")
        return Employees.objects.filter(id__in=matched_ids)

    logger.debug(f"[fuzzy none] '{file_as}' → no matches")
    return Employees.objects.none()


def get_employee_by_file_as_OLD(file_as):
    employee_qs = Employees.objects.filter(
        id__in=Employees_Parameters.objects.filter(
            contacts_prop_id=157,
            value=file_as
        ).values_list("employee_id", flat=True)
    )
    count = employee_qs.count()

    if count == 0 or count > 1:
        employee_qs = get_employee_by_full_name(file_as)
        count = employee_qs.count()

    if count == 0 or count > 1:
        employee_qs = get_employee_by_full_name_1(file_as)
        count = employee_qs.count()

    if count == 0 or count > 1:
        employee_qs = find_employee_by_name(file_as)
        count = employee_qs.count()
        if count == 1:
            get_file_as = employee_qs.first().get_file_as
            logger = logging.getLogger("my_import_csv")
            logger.debug(
                f"{file_as} => {get_file_as}\n"
            )

    return employee_qs


def get_employee_by_full_name(full_name: str):
    last_first = full_name.split(",", 1)
    if len(last_first) != 2:
        return Employees.objects.none()

    from django.db.models import Q

    last_name = last_first[0].strip()
    first_middle = last_first[1].strip().split(" ", 1)
    first_name = first_middle[0]
    middle_name = first_middle[1] if len(first_middle) > 1 else None

    query = Employees.objects.filter(
        last_name__iexact=last_name,
        first_name__iexact=first_name,
    )

    if middle_name:
        query = query.filter(middle_name__iexact=middle_name)
    else:
        # query = query.filter(middle_name__isnull=True)
        query = query.filter(Q(middle_name__isnull=True) | Q(middle_name=""))

    return query


def get_employee_by_full_name_1(full_name: str):
    last_first = full_name.split(",", 1)
    if len(last_first) != 2:
        return Employees.objects.none()

    last_name = last_first[0].strip()
    first_middle = last_first[1].strip().split(" ", 1)
    first_name = first_middle[0]

    query = Employees.objects.filter(
        last_name__iexact=last_name,
        first_name__icontains=first_name,
    )

    return query


def find_employee_by_name(firefighter_name: str):
    firefighter_name = firefighter_name.strip()

    name_parts = []
    last_name = ""
    rest = []

    if "," in firefighter_name:
        last_first = firefighter_name.split(",", 1)
        last_name = last_first[0].strip()
        rest = last_first[1].strip().split(" ")
    else:
        parts = firefighter_name.strip().split(" ")
        if len(parts) < 2:
            return Employees.objects.none()
        last_name = parts[-1]
        rest = parts[:-1]

    if len(rest) == 2:
        variants = [
            {"first_name": rest[0], "middle_name": rest[1]},  # Имя Отчество
            {"first_name": rest[1], "middle_name": rest[0]},  # Отчество Имя
        ]
    elif len(rest) == 1:
        variants = [{"first_name": rest[0], "middle_name": None}]
    else:
        return Employees.objects.none()

    # 2. Пробуем все комбинации
    for var in variants:
        from django.db.models import Q
        query = Employees.objects.filter(
            last_name__iexact=last_name,
            first_name__iexact=var["first_name"]
        )
        if var["middle_name"]:
            query = query.filter(Q(middle_name__iexact=var["middle_name"]))
        else:
            query = query.filter(Q(middle_name__isnull=True) | Q(middle_name=""))

        if query.count() == 1:
            print(f"[match-combo] '{firefighter_name}' → {var['first_name']} {var.get('middle_name', '')} {last_name}")
            return query

    # 3. Последняя попытка: first_name по contains
    for var in variants:
        query = Employees.objects.filter(
            last_name__iexact=last_name,
            first_name__icontains=var["first_name"]
        )
        if query.count() == 1:
            print(f"[match-loose] '{firefighter_name}' → {var['first_name']}~ {last_name}")
            return query

    return Employees.objects.none()