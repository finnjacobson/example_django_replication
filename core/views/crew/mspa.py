from django.urls import reverse
from django.views import View
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from company.models import Employees, FireCrew
from exchange.models import Contacts_Prop


class CrewMSPAView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        crew_id = request.GET.get("crew")

        if not crew_id:
            return HttpResponse("Missing crew_id", status=400)

        crew = (
            FireCrew.objects
            .only("id", "name")
            .filter(id=crew_id)
            .first()
        )

        if not crew:
            return HttpResponse("Crew not found", status=404)

        employees = Employees.objects.filter(fire_crew_id=crew.id)

        cards = []
        for e in employees:
            if not e.get_param_value("MSPA document", Contacts_Prop.TypeChoices.DOCUMENT):
                continue
            employee_url = reverse(
                f"admin:{e._meta.app_label}_{e._meta.model_name}_change",
                args=[e.pk],
            )
            cards.append({
                "admin_url": employee_url,
                "name": e.get_file_as,
                "email": e.get_email,
                "phone": e.get_phone,
                "file_url": e.get_param_value("MSPA document", Contacts_Prop.TypeChoices.DOCUMENT),
            })

        return render(
            request,
            "mspa/mspa.html",
            {"crew": crew, "cards": cards},
        )

