from io import BytesIO
from pathlib import Path
from PIL import Image

from django.views import View
from django.http import HttpRequest, HttpResponse
from pypdf import PdfWriter, PdfReader

from company.models import Student, Employees


class StudentsDocsView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        employee_id = request.GET.get("id")

        # docs = Student.objects.filter(employee_id=employee_id).exclude(document="").only("document")
        # pdf_paths = [Path(s.document.path) for s in docs if s.document]


        docs = (
            Student.objects
            .filter(employee_id=employee_id)
            .exclude(document="")
            .exclude(training_class__course__training_type__name__in=["S-190", "L-180"])
            .select_related("training_class__course")
        )

        # Оставляем только самые свежие по дате для каждого курса
        latest_by_course = {}
        for s in docs:
            course_id = s.training_class.course_id
            current = latest_by_course.get(course_id)
            if not current or (s.training_class.date or "") > (current.training_class.date or ""):
                latest_by_course[course_id] = s

        docs = list(latest_by_course.values())

        # Объединяем все PDF/изображения в один PDF
        writer = PdfWriter()

        for s in docs:
            try:
                path = Path(s.document.path)
                if not path.exists():
                    continue

                ext = path.suffix.lower()

                if ext == ".pdf":
                    reader = PdfReader(str(path))
                    for page in reader.pages:
                        writer.add_page(page)

                elif ext in [".png", ".jpg", ".jpeg"]:
                    image = Image.open(path).convert("RGB")
                    image_pdf = BytesIO()
                    image.save(image_pdf, format="PDF")
                    image_pdf.seek(0)

                    img_reader = PdfReader(image_pdf)
                    for page in img_reader.pages:
                        writer.add_page(page)

            except Exception:
                continue

        buffer = BytesIO()
        writer.write(buffer)
        buffer.seek(0)

        file_name = self.get_file_name_for_pdf(employee_id)

        return HttpResponse(
            buffer.getvalue(),
            content_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{file_name}.pdf"'}
        )

    def get_file_name_for_pdf(self, employee_id):
        employee = Employees.objects.get(id=employee_id)
        return f"{employee.last_name}, {employee.first_name}_{employee.job_title}"
