from django import forms
from .models import Resume, ResumeSection

class ResumeCreateForm(forms.ModelForm):
    # raw input fields (saved into Resume.raw_input)
    first_name = forms.CharField(max_length=60)
    last_name = forms.CharField(max_length=60, required=False)
    email = forms.EmailField(required=False)
    phone = forms.CharField(max_length=50, required=False)
    location = forms.CharField(max_length=120, required=False)
    links = forms.CharField(
        required=False,
        help_text="Comma-separated links (GitHub, LinkedIn, Portfolio)"
    )

    skills_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2}),
        help_text="Example: Python, Django, REST, PostgreSQL"
    )
    experience_text = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 6}))
    projects_text = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 5}))
    education_text = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 4}))

    class Meta:
        model = Resume
        fields = ["title", "target_role", "language", "template"]
        widgets = {
            "template": forms.Select(attrs={"class": "w-full p-2 border rounded"},
                                     choices=[("modern", "Modern"), ("minimal", "Minimal")]),
        }

    def cleaned_raw_input(self) -> dict:
        links_raw = (self.cleaned_data.get("links") or "").strip()
        links_list = [x.strip() for x in links_raw.split(",") if x.strip()]

        first = (self.cleaned_data.get("first_name") or "").strip()
        last = (self.cleaned_data.get("last_name") or "").strip()


        return {
            "first_name": first,
            "last_name": last,
            "email": (self.cleaned_data.get("email") or "").strip(),
            "phone": (self.cleaned_data.get("phone") or "").strip(),
            "location": (self.cleaned_data.get("location") or "").strip(),
            "links": links_list,
            "target_role": (self.cleaned_data.get("target_role") or "").strip(),
            "skills_text": (self.cleaned_data.get("skills_text") or "").strip(),
            "experience_text": (self.cleaned_data.get("experience_text") or "").strip(),
            "projects_text": (self.cleaned_data.get("projects_text") or "").strip(),
            "education_text": (self.cleaned_data.get("education_text") or "").strip(),
        }

    @staticmethod
    def initial_from_raw(raw: dict) -> dict:
        links = raw.get("links") or []
        if isinstance(links, str):
            links = [x.strip() for x in links.split(",") if x.strip()]

        return {
            "first_name": raw.get("first_name", ""),
            "last_name": raw.get("last_name", ""),
            "email": raw.get("email", ""),
            "phone": raw.get("phone", ""),
            "location": raw.get("location", ""),
            "links": ", ".join(links),
            "skills_text": raw.get("skills_text", ""),
            "experience_text": raw.get("experience_text", ""),
            "projects_text": raw.get("projects_text", ""),
            "education_text": raw.get("education_text", ""),
        }

class ResumeMetaForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["title", "target_role", "language", "template"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "target_role": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "language": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "template": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
        }

class ResumeSectionForm(forms.ModelForm):
    class Meta:
        model = ResumeSection
        fields = [
            "first_name", "last_name", "email", "phone", "location", "linkedin", "github", "website",
            "summary_raw", "skills_raw", "experience_raw", "education_raw", "projects_raw",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "last_name": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "email": forms.EmailInput(attrs={"class": "w-full p-2 border rounded"}),
            "phone": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "location": forms.TextInput(attrs={"class": "w-full p-2 border rounded"}),
            "linkedin": forms.URLInput(attrs={"class": "w-full p-2 border rounded", "placeholder": "https://linkedin.com/in/..."}),
            "github": forms.URLInput(attrs={"class": "w-full p-2 border rounded", "placeholder": "https://github.com/..."}),
            "website": forms.URLInput(attrs={"class": "w-full p-2 border rounded"}),

            "summary_raw": forms.Textarea(attrs={"class": "w-full p-2 border rounded", "rows": 4}),
            "skills_raw": forms.Textarea(attrs={"class": "w-full p-2 border rounded", "rows": 3, "placeholder": "Python, Django, DRF, PostgreSQL, Docker"}),
            "experience_raw": forms.Textarea(attrs={"class": "w-full p-2 border rounded", "rows": 8}),
            "education_raw": forms.Textarea(attrs={"class": "w-full p-2 border rounded", "rows": 6}),
            "projects_raw": forms.Textarea(attrs={"class": "w-full p-2 border rounded", "rows": 6}),
        }

class ResumeFinalForm(forms.Form):
    name = forms.CharField(required=False)
    email = forms.CharField(required=False)
    phone = forms.CharField(required=False)
    location = forms.CharField(required=False)
    links = forms.CharField(required=False, help_text="Comma-separated links")

    summary = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 4}))
    skills = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}),
                             help_text="Comma-separated skills")

    experience_bullets = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 6}),
                                         help_text="One bullet per line")
    projects_bullets = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 6}),
                                       help_text="One bullet per line")

    edu_school = forms.CharField(required=False)
    edu_degree = forms.CharField(required=False)
    edu_year = forms.CharField(required=False)

    @staticmethod
    def initial_from_final(final: dict) -> dict:
        h = (final or {}).get("header") or {}
        exp = (final or {}).get("experience") or [{"title": "Experience", "bullets": []}]
        proj = (final or {}).get("projects") or [{"name": "Projects", "bullets": []}]
        edu = (final or {}).get("education") or [{"school": "", "degree": "", "year": ""}]

        return {
            "name": h.get("name", ""),
            "email": h.get("email", ""),
            "phone": h.get("phone", ""),
            "location": h.get("location", ""),
            "links": ", ".join(h.get("links", []) or []),

            "summary": (final or {}).get("summary", ""),
            "skills": ", ".join((final or {}).get("skills", []) or []),

            "experience_bullets": "\n".join(exp[0].get("bullets", []) or []),
            "projects_bullets": "\n".join(proj[0].get("bullets", []) or []),

            "edu_school": edu[0].get("school", ""),
            "edu_degree": edu[0].get("degree", ""),
            "edu_year": edu[0].get("year", ""),
        }

    def to_final_output(self, old_final: dict) -> dict:
        old_final = old_final or {}
        header = old_final.get("header") or {}
        experience = old_final.get("experience") or [{"title": "Experience", "bullets": []}]
        projects = old_final.get("projects") or [{"name": "Projects", "bullets": []}]
        education = old_final.get("education") or [{"school": "", "degree": "", "year": ""}]

        links_raw = (self.cleaned_data.get("links") or "").strip()
        links_list = [x.strip() for x in links_raw.split(",") if x.strip()]

        skills_raw = (self.cleaned_data.get("skills") or "").strip()
        skills_list = [x.strip() for x in skills_raw.split(",") if x.strip()]

        def lines(txt):
            return [x.strip() for x in (txt or "").splitlines() if x.strip()]

        header.update({
            "name": self.cleaned_data.get("name", ""),
            "email": self.cleaned_data.get("email", ""),
            "phone": self.cleaned_data.get("phone", ""),
            "location": self.cleaned_data.get("location", ""),
            "links": links_list,
        })

        experience[0]["title"] = experience[0].get("title") or "Experience"
        experience[0]["bullets"] = lines(self.cleaned_data.get("experience_bullets"))

        projects[0]["name"] = projects[0].get("name") or "Projects"
        projects[0]["bullets"] = lines(self.cleaned_data.get("projects_bullets"))

        education[0] = {
            "school": self.cleaned_data.get("edu_school", ""),
            "degree": self.cleaned_data.get("edu_degree", ""),
            "year": self.cleaned_data.get("edu_year", ""),
        }

        return {
            **old_final,
            "header": header,
            "summary": self.cleaned_data.get("summary", ""),
            "skills": skills_list,
            "experience": experience,
            "projects": projects,
            "education": education,
        }

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["title", "uploaded_file", "template", "language"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "w-full p-2 border rounded"
            }),
            "uploaded_file": forms.ClearableFileInput(attrs={
                "class": "w-full p-2 border rounded bg-white"
            }),
            "template": forms.Select(attrs={
                "class": "w-full p-2 border rounded"
            }),
            "language": forms.Select(attrs={
                "class": "w-full p-2 border rounded"
            }),
        }

    def clean_uploaded_file(self):
        f = self.cleaned_data["uploaded_file"]
        name = f.name.lower()

        if not (name.endswith(".docx") or name.endswith(".pdf")):
            raise forms.ValidationError("Only .docx and .pdf files are supported.")

        if f.size > 5 * 1024 * 1024:
            raise forms.ValidationError("File size must be under 5 MB.")

        return f

class ATSAnalysisForm(forms.Form):
    job_description = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows": 12,
            "placeholder": "Paste the job description here..."
        })
    )

class CoverLetterForm(forms.Form):

    company_name = forms.CharField(
        max_length=200
    )

    job_title = forms.CharField(
        max_length=200
    )

    job_description = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows":10,
            "placeholder":"Paste job description (optional)"
        }),
        required=False
    )