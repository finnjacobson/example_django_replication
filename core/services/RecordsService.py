from django.db.models import Sum, Case, When, Q, Value, IntegerField

from company.models import Employees, FireRun
from exchange.models import Contacts_Prop
from synchronization.services.SyncDeliveryService import SyncDeliveryService


class RecordsService:

    @staticmethod
    def set_operational_periods_for_all_employees(employee_id: int = None, employee: Employees = None):
        # CHANGED: allow optional single-employee recalculation
        if employee_id is None and employee is not None:
            employee_id = employee.id

        job_title_mapping = {
            "ENGBT": {
                "fire_days": "Rec(fd) ENGB(T) Fire Days",
                "hotline_fires": "Rec(fd) ENGB(T) Hotline Fires"
            },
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
                property_name__in={name for mapping in job_title_mapping.values() for name in mapping.values()}
            )
        }

        operational_periods = RecordsService.get_operational_periods_for_all_employees(
            employee_id=employee_id  # CHANGED: pass filter if provided
        )

        for op in operational_periods:
            job_title = op.get("job_title")
            mapping = job_title_mapping.get(job_title)
            if not mapping:
                continue

            emp_id = op.get("employee_id")
            employee_instance = Employees.objects.filter(id=emp_id).first()

            if not employee_instance:
                continue

            fire_days_prop = props_cache.get(mapping["fire_days"])
            hotline_prop = props_cache.get(mapping["hotline_fires"])

            if fire_days_prop:
                SyncDeliveryService.do_sync_parameters(
                    employee_instance,
                    fire_days_prop,
                    value=op.get("total_operational_periods"),
                    modified_by="RecordsService",
                    privser=True,
                    exchange=False,
                )
                # Employees_Parameters.objects.update_or_create(
                #     contacts_prop=fire_days_prop,
                #     employee_id=emp_id,
                #     defaults={"value": op.get("total_operational_periods")}
                # )

            if hotline_prop:
                SyncDeliveryService.do_sync_parameters(
                    employee_instance,
                    hotline_prop,
                    value=op.get("total_hotline_fires"),
                    modified_by="RecordsService",
                    privser=True,
                    exchange=False,
                )
                # Employees_Parameters.objects.update_or_create(
                #     contacts_prop=hotline_prop,
                #     employee_id=emp_id,
                #     defaults={"value": op.get("total_hotline_fires")}
                # )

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
    def get_operational_periods_for_all_employees(employee_id: int = None, employee: Employees = None):
        # CHANGED: optional filter by employee
        if employee_id is None and employee is not None:
            employee_id = employee.id

        base_qs = FireRun.objects.filter(
            employee_id__isnull=False,
            start_date__isnull=False,
            operational_periods__isnull=False
        )
        if employee_id is not None:
            base_qs = base_qs.filter(employee_id=employee_id)

        return list(
            base_qs
            .values("employee_id", "job_title")
            .annotate(
                total_operational_periods=Sum("operational_periods"),
                total_hotline_fires=Sum(
                    Case(
                        When(
                            Q(hotline_in_remarks=True) | Q(eval_hotline="HL"),
                            then=Value(1)
                        ),
                        default=Value(0),
                        output_field=IntegerField()
                    )
                )
            )
        )
