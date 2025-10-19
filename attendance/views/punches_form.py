from django import forms
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect

from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from attendance.models import Punch_Event
from attendance.models.PunchEvent import EventType


class PunchForm(forms.Form):
    note = forms.CharField(max_length=200, required=False)
    # добавь поля, которые реально нужны

@staff_member_required
def punches_form_view(request):
    # if request.method == "POST":
    #     form = PunchForm(request.POST)
    #     if form.is_valid():
    #         # обработать form.cleaned_data (сохранить в модель и т.п.)
    #         return redirect("pwa_punches_form")  # или на success page
    # else:
    #     form = PunchForm()



    # employee = _get_employee_for_user(user)
    # if not employee:
    #     messages.error(request, "Employee не найден для текущего юзера. Проверь связь user→Employees.")
    #     return render(request, "timeclock/punches_form.html", {"employee": None})

    user = request.user

    # последний эвент для этого юзера
    last_event = Punch_Event.objects.filter(user=user).order_by("-timestamp").first()

    if request.method == "POST":
        event_type = request.POST.get("event_type")
        valid = {k for k, _ in EventType.choices}
        if event_type not in valid:
            messages.error(request, "Invalid event type")
            return redirect(request.path)

        now = timezone.now()

        # атомарно блокируем последнюю запись, чтобы избежать гонок
        try:
            with transaction.atomic():
                # попытка заблокировать строку для предотвращения race condition
                last_locked = (
                    Punch_Event.objects.select_for_update()
                    .filter(user=user)
                    .order_by("-timestamp")
                    .first()
                )

                # если последний статус такой же — не сохраняем
                if last_locked and last_locked.event_type == event_type:
                    messages.info(request, "User already in this status — запись не добавлена.")
                    return redirect(request.path)

                # создаём запись
                Punch_Event.objects.create(
                    user=user,
                    event_type=event_type,
                    timestamp=now,
                    source="admin"
                )
        except Exception:
            # на случай БД без поддержки select_for_update или другой ошибки, fallback
            last_fallback = Punch_Event.objects.filter(user=user).order_by("-timestamp").first()
            if last_fallback and last_fallback.event_type == event_type:
                messages.info(request, "User already in this status — запись не добавлена.")
                return redirect(request.path)

            Punch_Event.objects.create(
                user=user,
                event_type=event_type,
                timestamp=now,
                source="admin"
            )

        messages.success(request, "Recorded")
        return redirect(request.path)

    # GET
    return render(
        request,
        "attendance/punches/punches_form.html",
        {"user": user, "last_event": last_event, "EventType": EventType},
    )
