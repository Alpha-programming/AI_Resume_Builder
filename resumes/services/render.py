from django.template.loader import render_to_string


def render_resume_html(resume, data):

    template_name = f"resumes/templates/{resume.template}.html"

    return render_to_string(
        template_name,
        {
            "resume": resume,
            "data": data
        }
    )