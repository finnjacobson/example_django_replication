from django.db.models import Sum

from company.models import Employees, FireRun, Employees_Parameters
from exchange.models import Contacts_Prop


class RecordsService:

    @staticmethod
    def set_operational_periods_for_all_employees():
        job_code_mapping = {
            "CRWB": {
                "fire_days": "Rec(fd) CRWB Fire Days",
                "hotline_fires": "Rec(fd) CRWB Hotline Fires"
            },
            "CRWBT": {
                "fire_days": "Rec(fd) CRWB(T) Fire Days",
                "hotline_fires": "Rec(fd) CRWB(T) Hotline Fires"
            },
            "FFT1": {
                "fire_days": "Rec(fd) F1 Fire Days",
                "hotline_fires": "Rec(fd) F1 Hotline Fires"
            },
            "FFT1T": {
                "fire_days": "Rec(fd) F1(T) Fire Days",
                "hotline_fires": "Rec(fd) F1(T) Hotline Fires"
            },
            "FFT2": {
                "fire_days": "Rec(fd) F2 Fire Days",
                "hotline_fires": "Rec(fd) F2 Hotline Fires"
            },
        }

        props_cache = {
            p.property_name: p
            for p in Contacts_Prop.objects.filter(
                visibility=True,
                property_name__in={name for mapping in job_code_mapping.values() for name in mapping.values()}
            )
        }
        operational_periods = RecordsService.get_operational_periods_for_all_employees()

        for op in operational_periods:
            job_code = op.get("job_code")
            mapping = job_code_mapping.get(job_code)

            if mapping:
                emp_id = op.get("employee_id")
                fire_days_prop = props_cache.get(mapping["fire_days"])
                hotline_prop = props_cache.get(mapping["hotline_fires"])

                if fire_days_prop:
                    Employees_Parameters.objects.update_or_create(
                        contacts_prop=fire_days_prop,
                        employee_id=emp_id,
                        defaults={"value": op.get("total_operational_periods")}
                    )

                if hotline_prop:
                    Employees_Parameters.objects.update_or_create(
                        contacts_prop=hotline_prop,
                        employee_id=emp_id,
                        defaults={"value": op.get("total_total_shift_tickets")}
                    )

        return operational_periods

    @staticmethod
    def get_operational_periods(employee_id: int = None, employee: Employees = None):
        if employee_id is None:
            if employee is not None:
                employee_id = employee.id
            else:
                return None

        return (
            FireRun.objects
            .filter(
                employee_id=employee_id,
                start_date__isnull=False,
                operational_periods__isnull=False
            )
            .aggregate(total=Sum("operational_periods"))["total"]
        )

    @staticmethod
    def get_operational_periods_for_all_employees():

        #  {'employee_id': 9958, 'job_code': 'CRWB', 'total_operational_periods': 30},
        #  {'employee_id': 9958, 'job_code': 'CRWBT', 'total_operational_periods': 10},
        #  {'employee_id': 9958, 'job_code': 'FFT1', 'total_operational_periods': 15},
        #  {'employee_id': 9958, 'job_code': 'FFT1T', 'total_operational_periods': 15},
        #  {'employee_id': 9958, 'job_code': 'FFT2', 'total_operational_periods': 39}
        # job_code {CRWB,CRWBT,FFT1,FFT1T,FFT2}


        return list(
            FireRun.objects
            .filter(
                employee_id__isnull=False,
                start_date__isnull=False,
                operational_periods__isnull=False
            )
            .values("employee_id", "job_title")
            .annotate(total_operational_periods=Sum("operational_periods"))
            .annotate(total_total_shift_tickets=Sum("total_shift_tickets"))
            # .order_by("employee_id", "job_title")
        )
