from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("resume/new/", views.resume_create, name="resume_create"),
    path("resume/<int:resume_id>/", views.resume_detail, name="resume_detail"),
    path("resume/<int:resume_id>/edit/", views.resume_update, name="resume_update"),
    path("resume/<int:resume_id>/generate/", views.resume_generate, name="resume_generate"),
    path("resume/<int:resume_id>/delete/", views.resume_delete, name="resume_delete"),
    path("resume/<int:resume_id>/builder/", views.resume_builder, name="builder"),
    path("resume/<int:resume_id>/generate-ai/", views.resume_generate_ai, name="resume_generate_ai"),
    path("resume/<int:resume_id>/edit-final/", views.resume_edit_final, name="resume_edit_final"),
    path("resume/<int:resume_id>/download/docx/", views.resume_download_docx, name="resume_download_docx"),
    path("resume/<int:resume_id>/download/pdf/",views.resume_download_pdf,name="resume_download_pdf"),
    path("resume/upload/", views.resume_upload, name="resume_upload"),
    path("resume/<int:resume_id>/ats/", views.ats_optimize, name="ats_optimize"),
    path("resume/<int:resume_id>/cover-letter/",views.generate_cover_letter_view,name="cover_letter_generate"),
    path("resume/<int:resume_id>/score/",views.resume_score,name="resume_score"),
    path("resume/<int:resume_id>/match/",views.resume_match,name="resume_match"),
    path("resume/<int:resume_id>/improve/",views.improve_resume_ai,name="resume_improve"),
]