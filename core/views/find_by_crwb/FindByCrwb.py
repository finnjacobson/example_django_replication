from django.db.models import Count, Sum, Case, When, IntegerField, Q
from django.db.models.functions import Coalesce
from django.shortcuts import render, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.contrib.admin.utils import quote
from django.urls import reverse
from django.views import View

from company.models import Employees


@method_decorator(staff_member_required, name="dispatch")
class FindByCrwbView(View):
    template_name = "admin/find_by_crwb/find_by_crwb.html"

    def get(self, request, *args, **kwargs):
        title = "Find by CRWB"

        boss_id = 23742
        if not boss_id:
            return render(
                request, self.template_name,
                {"title": title, "error": "Pass ?boss=<employee_id> for crew boss."},
                status=400,
            )

        crew_boss = get_object_or_404(Employees, id=boss_id)

        boss_filter = Q(fire_run_entries__crew__crew_boss=crew_boss)

        fires_annot = Count(
            "fire_run_entries__crew__fire",
            distinct=True,
            filter=boss_filter,
        )


        # В FireRun.operational_periods (IntegerField)
        # Там хранится уже общее число периодов за весь ран. Это проще: берём Sum("fire_run_entries__operational_periods").
        periods_annot_firerun = Coalesce(
            Sum("fire_run_entries__operational_periods", filter=boss_filter),
            0,
        )


        # В DayOnFire.operational_periods (BooleanField)
        # Тут каждый день на пожаре хранится флаг operational_periods=True/False. Если считать по дням, то это фактически COUNT дней, где стоит галочка.
        periods_annot_dof = Coalesce(
            Sum(
                Case(
                    When(
                        Q(
                            fire_run_entries__crew__crew_boss=crew_boss,
                            fire_run_entries__day_on_fire_entries__operational_periods=True,
                        ),
                        then=1,
                    ),
                    default=0,
                    output_field=IntegerField(),
                )
            ),
            0,
        )

        qs = (
            Employees.objects
            .filter(boss_filter)
            .exclude(pk=crew_boss.pk)
            .annotate(fires=fires_annot, periods_annot_dof=periods_annot_dof, periods_annot_firerun=periods_annot_firerun)
            .order_by("-fires", "-periods_annot_firerun")
        )

        def admin_change_url_by_id(emp_id: int) -> str:
            return reverse("admin:company_employees_change", args=[quote(emp_id)])

        rows = [
            {
                "id": emp.id,
                "file_as": emp.get_file_as,
                "fires": emp.fires,
                "periods_firerun": emp.periods_annot_firerun,
                "periods_dof": emp.periods_annot_dof,
                "admin_url": admin_change_url_by_id(emp.id),
            }
            for emp in qs
        ]

        context = {
            "title": title,
            "crew_boss": crew_boss,
            "rows": rows,
        }
        return render(request, self.template_name, context)
