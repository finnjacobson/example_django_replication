from django.db.models import Count
from django.db.models.functions import ExtractYear, ExtractMonth
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required

from company.models import Student, Course, TrainingClass
from django.http import JsonResponse


@staff_member_required  # Ограничивает доступ только для админов
def metrics_charts(request):
    title = "Mertics and charts"
    # employees = Employees.objects.order_by("-id")[:100]

    return render(request, "admin/charts/layout.html", {
        # "employees": employees,
        "title": title
    })

def metrics_charts_test(request):
    """Шаблон для графика, в который передаются `GET` параметры"""
    title = "Test"

    # Получаем курсы
    courses = Course.objects.values("id", "training_class_type")

    # Доступные года
    years = (
        TrainingClass.objects
        .exclude(date__isnull=True)
        .dates("date", "year")
        .values_list("date__year", flat=True)
    )
    available_years = sorted(set(years))

    # Получаем параметры из GET
    selected_course = request.GET.get("course_id", "")
    selected_year_from = request.GET.get("year_from", "")
    selected_year_to = request.GET.get("year_to", "")
    selected_chart_type = request.GET.get("chart_type", "line")  # По умолчанию "line"

    return render(request, "admin/charts/test_chart.html", {
        "title": title,
        "courses": courses,
        "available_years": available_years,
        "selected_course": selected_course,
        "selected_year_from": selected_year_from,
        "selected_year_to": selected_year_to,
        "selected_chart_type": selected_chart_type,
    })
    # data = (
    #     TrainingClass.objects
    #     .values(year=ExtractYear("date"), month=ExtractMonth("date"))
    #     .annotate(count=Count("id"))
    #     .order_by("year", "month")
    # )
    #
    # # Преобразуем в удобный формат для JS
    # years = sorted(set(entry["year"] for entry in data if entry["year"]))
    # data_by_year = {
    #     year: [0] * 12 for year in years
    # }
    #
    # for entry in data:
    #     year, month, count = entry["year"], entry["month"], entry["count"]
    #     if year in data_by_year:
    #         data_by_year[year][month - 1] = count  # JS использует 0-индексированные массивы
    #
    # print(data_by_year)  # Это отдашь в JS



def chart_data(request):
    """API для получения данных графика с фильтрацией по курсу и диапазону лет"""

    course_id = request.GET.get("course_id")
    year_from = request.GET.get("year_from")
    year_to = request.GET.get("year_to")

    # Базовый запрос
    query = TrainingClass.objects.annotate(
        year=ExtractYear("date"),
        month=ExtractMonth("date")
    ).filter(year__gte=2010, year__lte=2030)  # Годы по умолчанию

    # Фильтр по курсу
    if course_id:
        query = query.filter(course_id=course_id)

    # Фильтр по годам
    if year_from:
        query = query.filter(year__gte=int(year_from))
    if year_to:
        query = query.filter(year__lte=int(year_to))

    # Группируем по году и месяцу
    data = (
        query.values("year", "month")
        .annotate(count=Count("id"))
        .order_by("year", "month")
    )

    # Формируем ответ в формате {2023: [0, 0, 3, ..., 5]}
    years = sorted(set(entry["year"] for entry in data if entry["year"]))
    data_by_year = {year: [0] * 12 for year in years}

    for entry in data:
        year, month, count = entry["year"], entry["month"], entry["count"]
        if year in data_by_year:
            data_by_year[year][month - 1] = count

    return JsonResponse(data_by_year)
