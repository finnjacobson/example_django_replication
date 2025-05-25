from docx import Document
from pathlib import Path
from django.conf import settings

from io import BytesIO
from django.http import HttpResponse

class DocxService:
    doc_path = Path(settings.BASE_DIR) / "core" / "manifests" / "Hand Crew Manifest 2024 T2C (Federal)_sample.docx"
    output_path = Path(settings.BASE_DIR) / "core" / "manifests" / "filled_manifest.docx"
    context = {
        "incident_ordering": "Forest HQ",
        "incident_name": "Big Blaze",
        "incident_number": "123-4567",
        "resource_number": "98765",
        "emp_1_name": "Ivanov, Ivan",
        "emp_1_m": "X",
        "emp_1_f": "",
        "emp_1_id": "ID12345",
        "emp_1_ipos": "Crew Member",
        "emp_1_sc": "B",
        "emp_1_exp": "Blue",
        "emp_2_name": "",
        "emp_2_m": "",
        "emp_2_f": "",
        "emp_2_id": "",
        "emp_2_ipos": "",
        "emp_2_sc": "",
        "emp_2_exp": "",
        # ...
    }

    @staticmethod
    def _render_doc(context):
        context = DocxService.context #TODO
        doc = Document(str(DocxService.doc_path))

        # Заменяем плейсхолдеры в параграфах
        for paragraph in doc.paragraphs:
            for key, val in context.items():
                if f"{{{{{key}}}}}" in paragraph.text:
                    paragraph.text = paragraph.text.replace(f"{{{{{key}}}}}", str(val))

        # Заменяем плейсхолдеры в таблицах
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for key, val in context.items():
                        if f"{{{{{key}}}}}" in cell.text:
                            cell.text = cell.text.replace(f"{{{{{key}}}}}", str(val))

        return doc

    @staticmethod
    def render_docx_to_file(output_path: str | Path, context: dict):
        context = DocxService.context #TODO
        output_path = DocxService.output_path #TODO
        doc = DocxService._render_doc(context)
        doc.save(str(output_path))

    @staticmethod
    def generate_docx_response(context: dict) -> HttpResponse:
        context = DocxService.context #TODO
        doc = DocxService._render_doc(context)

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        response['Content-Disposition'] = 'attachment; filename="filled_manifest.docx"'
        return response
