from django.db import models
from django.contrib.auth.models import User

class Resume(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        GENERATED = "generated", "Generated"

    class Template(models.TextChoices):
        MODERN = "modern", "Modern"
        MINIMAL = "minimal", "Minimal"
        CLASSIC = "classic", "Classic"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="resumes")

    title = models.CharField(max_length=200)
    target_role = models.CharField(max_length=200, blank=True, default="")
    language = models.CharField(max_length=10, default="en")
    template = models.CharField(
        max_length=50,
        choices=Template.choices,
        default=Template.MODERN
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    raw_input = models.JSONField(default=dict, blank=True)      # user typed
    ai_output = models.JSONField(default=dict, blank=True)      # AI output
    final_output = models.JSONField(default=dict, blank=True)   # user edits

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    last_ai_generated_at = models.DateTimeField(null=True, blank=True)
    uploaded_file = models.FileField(upload_to="resumes/uploads/", null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.title} - {self.user.username}"

class ResumeSection(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name="section")

    first_name = models.CharField(max_length=60, blank=True, default="")
    last_name = models.CharField(max_length=60, blank=True, default="")

    # (optional) keep full_name for now; later you can remove it
    full_name = models.CharField(max_length=120, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    location = models.CharField(max_length=120, blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    website = models.URLField(blank=True)

    # Raw content (MVP)
    summary_raw = models.TextField(blank=True)
    skills_raw = models.TextField(blank=True)
    experience_raw = models.TextField(blank=True)
    education_raw = models.TextField(blank=True)
    projects_raw = models.TextField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    @property
    def display_name(self):
        return (f"{self.first_name} {self.last_name}").strip() or self.full_name

class ResumeATSAnalysis(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="ats_analyses"
    )

    job_description = models.TextField()

    score = models.IntegerField(default=0)

    missing_keywords = models.JSONField(default=list)

    suggestions = models.JSONField(default=list)

    improved_summary = models.TextField(blank=True)

    improved_experience = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ATS Analysis for {self.resume}"

class CoverLetter(models.Model):

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="cover_letters"
    )

    company_name = models.CharField(max_length=200)

    job_title = models.CharField(max_length=200)

    job_description = models.TextField(blank=True)

    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job_title} - {self.company_name}"