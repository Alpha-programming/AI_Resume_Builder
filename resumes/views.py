from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseNotAllowed
from .models import Resume,ResumeSection,ResumeATSAnalysis,CoverLetter
from .forms import ResumeCreateForm,ResumeMetaForm,ResumeSectionForm,ResumeFinalForm, ResumeUploadForm,ATSAnalysisForm,CoverLetterForm
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
import re
from .services.import_resume import extract_resume_text, imported_text_to_section_data, extract_text_from_docx,extract_text_from_pdf
from .services.improve_imported_resume import improve_imported_resume
from .services.ats_analyzer import analyze_resume_for_ats
from .services.cover_letter_ai import generate_cover_letter
from .services.score import calculate_resume_score
from .services.ai_improve import improve_resume
from .services.job_match import job_match

def safe_filename(value: str) -> str:
    value = (value or "resume").strip()
    value = re.sub(r'[^A-Za-z0-9._-]+', '_', value)
    return value[:80]

def sync_section_from_raw_input(resume, section):
    raw = resume.raw_input or {}

    is_empty = not any([
        section.first_name, section.last_name,
        section.email, section.phone, section.location,
        section.linkedin, section.github, section.website,
        section.summary_raw, section.skills_raw, section.experience_raw,
        section.education_raw, section.projects_raw,
    ])
    if not is_empty:
        return section

    section.first_name = raw.get("first_name", "")
    section.last_name = raw.get("last_name", "")

    # backward compatibility if old data has "name"
    if (not section.first_name) and raw.get("name"):
        parts = str(raw.get("name")).strip().split()
        section.first_name = parts[0] if parts else ""
        section.last_name = " ".join(parts[1:]) if len(parts) > 1 else ""

    section.email = raw.get("email", "")
    section.phone = raw.get("phone", "")
    section.location = raw.get("location", "")

    links = raw.get("links") or []
    if isinstance(links, str):
        links = [x.strip() for x in links.split(",") if x.strip()]

    for url in links:
        u = (url or "").lower()
        if "linkedin.com" in u and not section.linkedin:
            section.linkedin = url
        elif "github.com" in u and not section.github:
            section.github = url
        elif not section.website:
            section.website = url

    section.skills_raw = raw.get("skills_raw", raw.get("skills_text", ""))
    section.experience_raw = raw.get("experience_raw", raw.get("experience_text", ""))
    section.education_raw = raw.get("education_raw", raw.get("education_text", ""))
    section.projects_raw = raw.get("projects_raw", raw.get("projects_text", ""))
    section.summary_raw = raw.get("summary_raw", raw.get("summary", ""))

    section.save()
    return section

def resume_has_meaningful_content(section) -> bool:
    return any([
        (section.first_name or "").strip(),
        (section.last_name or "").strip(),
        (section.email or "").strip(),
        (section.phone or "").strip(),
        (section.location or "").strip(),
        (section.summary_raw or "").strip(),
        (section.skills_raw or "").strip(),
        (section.experience_raw or "").strip(),
        (section.education_raw or "").strip(),
        (section.projects_raw or "").strip(),
    ])

@login_required
def dashboard(request):
    resumes = Resume.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "resumes/dashboard.html", {"resumes": resumes})

@login_required
def resume_create(request):
    form = ResumeCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        resume = form.save(commit=False)
        resume.user = request.user
        resume.raw_input = form.cleaned_raw_input()
        resume.status = Resume.Status.DRAFT
        resume.save()

        section, _ = ResumeSection.objects.get_or_create(resume=resume)
        sync_section_from_raw_input(resume, section)

        return redirect("resume_detail", resume_id=resume.id)

    return render(request, "resumes/resume_form.html", {"form": form})

from .services.render import render_resume_html

@login_required
def resume_detail(request, resume_id: int):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    data = resume.final_output or resume.ai_output
    if not data:
        section, _ = ResumeSection.objects.get_or_create(resume=resume)
        if resume_has_meaningful_content(section):
            data = preview_from_section(resume, section)
        else:
            data = None

    rendered_html = render_resume_html(resume, data) if data else ""

    return render(request, "resumes/resume_detail.html", {
        "resume": resume,
        "data": data,
        "rendered_html": rendered_html,
    })

@login_required
def resume_delete(request, resume_id: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    resume.delete()
    return redirect("dashboard")

@login_required
def resume_update(request, resume_id: int):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)

    initial = ResumeCreateForm.initial_from_raw(resume.raw_input or {})
    form = ResumeCreateForm(request.POST or None, instance=resume, initial=initial)

    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        updated.user = request.user
        updated.raw_input = form.cleaned_raw_input()
        updated.status = Resume.Status.DRAFT
        updated.ai_output = {}
        updated.final_output = {}
        updated.save()

        section, _ = ResumeSection.objects.get_or_create(resume=updated)
        sync_section_from_raw_input(updated, section)

        return redirect("resume_detail", resume_id=resume.id)

    return render(request, "resumes/resume_form.html", {"form": form, "is_edit": True, "resume": resume})

@login_required
def resume_generate(request, resume_id: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    if not resume_has_meaningful_content(section):
        messages.error(request, "Please fill your resume information first.")
        return redirect("builder", resume_id=resume.id)

    generated = preview_from_section(resume, section)

    resume.ai_output = generated
    resume.final_output = generated
    resume.status = Resume.Status.GENERATED
    resume.save(update_fields=["ai_output", "final_output", "status", "updated_at"])

    messages.success(request, "Resume preview generated.")
    return redirect("resume_detail", resume_id=resume.id)

@login_required
def resume_builder(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)

    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    # ✅ THIS is the missing part
    sync_section_from_raw_input(resume, section)

    if request.method == "POST":
        meta_form = ResumeMetaForm(request.POST, instance=resume)
        section_form = ResumeSectionForm(request.POST, instance=section)

        if meta_form.is_valid() and section_form.is_valid():
            meta_form.save()
            section_form.save()
            messages.success(request, "Resume builder data saved.")
            return redirect("builder", resume_id=resume.id)
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        meta_form = ResumeMetaForm(instance=resume)
        section_form = ResumeSectionForm(instance=section)

    return render(request, "resumes/builder.html", {
        "resume": resume,
        "meta_form": meta_form,
        "section_form": section_form,
    })

from .services.ai_resume import build_raw_from_section, generate_resume_with_ai
@login_required
def resume_generate_ai(request, resume_id: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    if not resume_has_meaningful_content(section):
        messages.error(request, "Please fill your resume information first.")
        return redirect("builder", resume_id=resume.id)

    raw = build_raw_from_section(resume, section)

    if not raw.get("full_name") and not (raw.get("email") or raw.get("phone")):
        messages.error(request, "Please fill at least name + contact info before AI generation.")
        return redirect("builder", resume_id=resume.id)

    if resume.last_ai_generated_at and timezone.now() - resume.last_ai_generated_at < timedelta(seconds=30):
        messages.error(request, "Please wait 30 seconds before generating again.")
        return redirect("builder", resume_id=resume.id)

    try:
        ai_json = generate_resume_with_ai(raw)
    except Exception as e:
        messages.error(request, "AI generation is unavailable because API quota is exhausted.")
        return redirect("builder", resume_id=resume.id)

    resume.ai_output = ai_json
    resume.final_output = ai_json
    resume.status = Resume.Status.GENERATED
    resume.save(update_fields=["ai_output", "final_output", "status", "updated_at"])
    resume.last_ai_generated_at = timezone.now()
    resume.save(update_fields=["ai_output", "final_output", "status", "last_ai_generated_at", "updated_at"])

    messages.success(request, "Resume preview generated.")
    return redirect("resume_detail", resume_id=resume.id)

from .services.preview import preview_from_section

@login_required
def resume_edit_final(request, resume_id: int):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    # determine source
    final = resume.final_output
    if not final:
        final = resume.ai_output
    if not final:
        final = preview_from_section(resume, section)

    if request.method == "POST":
        form = ResumeFinalForm(request.POST)
        if form.is_valid():
            resume.final_output = form.to_final_output(final)
            resume.save()
            messages.success(request, "Saved changes!")
            return redirect("resume_detail", resume_id=resume.id)
    else:
        form = ResumeFinalForm(initial=ResumeFinalForm.initial_from_final(final))

    return render(request, "resumes/resume_edit.html", {
        "resume": resume,
        "form": form
    })

from django.http import HttpResponse
from .services.docx_export import build_docx_bytes

@login_required
def resume_download_docx(request, resume_id: int):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    if not resume_has_meaningful_content(section) and not (resume.final_output or resume.ai_output):
        messages.error(request, "Please add resume content before downloading.")
        return redirect("builder", resume_id=resume.id)

    data = resume.final_output or resume.ai_output
    if not data:
        data = preview_from_section(resume, section)

    docx_bytes = build_docx_bytes(data)

    filename = f"{safe_filename(resume.title)}_{resume.id}.docx"
    resp = HttpResponse(
        docx_bytes,
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp


@login_required
def resume_download_pdf(request, resume_id: int):
    from .services.pdf_export import build_pdf_bytes

    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    section, _ = ResumeSection.objects.get_or_create(resume=resume)

    if not resume_has_meaningful_content(section) and not (resume.final_output or resume.ai_output):
        messages.error(request, "Please add resume content before downloading.")
        return redirect("builder", resume_id=resume.id)

    data = resume.final_output or resume.ai_output
    if not data:
        data = preview_from_section(resume, section)

    pdf_bytes = build_pdf_bytes(resume, data)

    filename = f"{safe_filename(resume.title)}_{resume.id}.pdf"
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response

@login_required
def resume_upload(request):
    form = ResumeUploadForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        resume = form.save(commit=False)
        resume.user = request.user
        resume.status = Resume.Status.DRAFT
        resume.save()

        section, _ = ResumeSection.objects.get_or_create(resume=resume)

        text = extract_resume_text(resume.uploaded_file.path)

        if not text.strip():
            messages.error(request, "Could not extract text from the uploaded file.")
            resume.delete()
            return redirect("resume_upload")

        parsed = imported_text_to_section_data(text)

        # Optional AI improvement toggle from form checkbox later
        use_ai_cleanup = request.POST.get("use_ai_cleanup") == "on"

        if use_ai_cleanup:
            try:
                parsed = improve_imported_resume(text, resume.target_role or "")
            except Exception as e:
                messages.warning(request, f"AI cleanup failed. Basic import used instead. ({e})")

        section.summary_raw = parsed.get("summary_raw", "")
        section.skills_raw = parsed.get("skills_raw", "")
        section.experience_raw = parsed.get("experience_raw", "")
        section.education_raw = parsed.get("education_raw", "")
        section.projects_raw = parsed.get("projects_raw", "")
        section.save()

        resume.raw_input = {
            "imported_text": text,
            "summary_raw": section.summary_raw,
            "skills_text": section.skills_raw,
            "experience_text": section.experience_raw,
            "education_text": section.education_raw,
            "projects_text": section.projects_raw,
        }
        resume.save(update_fields=["raw_input", "updated_at"])

        messages.success(request, "Resume uploaded successfully. Review and edit it.")
        return redirect("builder", resume_id=resume.id)

    return render(request, "resumes/resume_upload.html", {"form": form})

@login_required
def ats_optimize(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)

    section = ResumeSection.objects.filter(resume=resume).first()

    form = ATSAnalysisForm(request.POST or None)

    result = None

    if request.method == "POST" and form.is_valid():
        job_description = form.cleaned_data["job_description"]

        resume_text = f"""
Summary:
{section.summary_raw}

Skills:
{section.skills_raw}

Experience:
{section.experience_raw}

Education:
{section.education_raw}

Projects:
{section.projects_raw}
"""

        ai_result = analyze_resume_for_ats(resume_text, job_description)

        result = ResumeATSAnalysis.objects.create(
            resume=resume,
            job_description=job_description,
            score=ai_result["score"],
            missing_keywords=ai_result["missing_keywords"],
            suggestions=ai_result["suggestions"],
            improved_summary=ai_result["improved_summary"],
            improved_experience=ai_result["improved_experience"]
        )

    return render(request, "resumes/ats_optimize.html", {
        "resume": resume,
        "form": form,
        "result": result
    })

@login_required
def generate_cover_letter_view(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    section = ResumeSection.objects.filter(resume=resume).first()

    form = CoverLetterForm(request.POST or None)

    letter = None

    if request.method == "POST" and form.is_valid():

        company = form.cleaned_data["company_name"]
        job_title = form.cleaned_data["job_title"]
        job_description = form.cleaned_data["job_description"]

        resume_text = f"""
Summary:
{section.summary_raw}

Skills:
{section.skills_raw}

Experience:
{section.experience_raw}

Education:
{section.education_raw}

Projects:
{section.projects_raw}
"""

        content = generate_cover_letter(
            resume_text,
            company,
            job_title,
            job_description
        )

        letter = CoverLetter.objects.create(
            resume=resume,
            company_name=company,
            job_title=job_title,
            job_description=job_description,
            content=content
        )

    return render(request, "resumes/cover_letter.html", {
        "form": form,
        "resume": resume,
        "letter": letter
    })

def resume_score(request, resume_id):

    resume = get_object_or_404(Resume, id=resume_id)

    section = ResumeSection.objects.filter(resume=resume).first()

    text = ""

    if section:
        text = (
            (section.summary_raw or "") +
            (section.skills_raw or "") +
            (section.experience_raw or "")
        )

    result = calculate_resume_score(text)

    score = result["score"]

    # SCORE COLOR LOGIC
    if score >= 90:
        color = "green"
        label = "Excellent"
    elif score >= 70:
        color = "yellow"
        label = "Good"
    elif score >= 50:
        color = "orange"
        label = "Needs Improvement"
    else:
        color = "red"
        label = "Weak"

    return render(
        request,
        "resumes/score.html",
        {
            "resume": resume,
            "result": result,
            "color": color,
            "label": label
        }
    )

def resume_match(request, resume_id):

    resume = get_object_or_404(Resume, id=resume_id)

    section = ResumeSection.objects.filter(resume=resume).first()

    resume_text = ""

    if section:
        resume_text = (
            (section.summary_raw or "") +
            (section.skills_raw or "") +
            (section.experience_raw or "")
        )

    result = None

    if request.method == "POST":
        job_description = request.POST.get("job_description")

        result = job_match(resume_text, job_description)

    return render(
        request,
        "resumes/job_match.html",
        {
            "resume": resume,
            "result": result
        }
    )

def improve_resume_ai(request, resume_id):

    resume = get_object_or_404(Resume, id=resume_id)

    section = ResumeSection.objects.filter(resume=resume).first()

    improved = None

    if section:
        improved = improve_resume(section)

    return render(
        request,
        "resumes/improve.html",
        {
            "resume": resume,
            "section": section,
            "improved": improved
        }
    )