from django.contrib import admin
from .models import Resume, ResumeSection


class ResumeSectionInline(admin.StackedInline):
    model = ResumeSection
    can_delete = False
    extra = 0


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "user",
        "target_role",
        "status",
        "language",
        "template",
        "created_at",
        "last_ai_generated_at",
    )
    list_filter = ("status", "language", "template", "created_at")
    search_fields = ("title", "user__username", "target_role")
    ordering = ("-created_at",)

    inlines = [ResumeSectionInline]

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("Basic Info", {
            "fields": (
                "user",
                "title",
                "target_role",
                "language",
                "template",
                "status",
            )
        }),
        ("JSON Data", {
            "fields": ("raw_input", "ai_output", "final_output"),
            "classes": ("collapse",),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
        }),
    )


@admin.register(ResumeSection)
class ResumeSectionAdmin(admin.ModelAdmin):
    list_display = (
        "resume",
        "full_name",
        "email",
        "phone",
        "updated_at",
    )
    search_fields = ("first_name", "last_name", "email", "resume__title")
    readonly_fields = ("updated_at",)