from weasyprint import HTML
from django.template.loader import render_to_string


def build_pdf_bytes(resume, data):
    """
    Render the resume template to HTML then convert to PDF
    """

    html_string = render_to_string(
        f"resumes/templates/{resume.template}.html",
        {
            "data": data,
            "resume": resume
        }
    )

    pdf_bytes = HTML(string=html_string).write_pdf()

    return pdf_bytes