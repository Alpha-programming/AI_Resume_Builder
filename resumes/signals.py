# resumes/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Resume, ResumeSection

@receiver(post_save, sender=Resume)
def ensure_section(sender, instance, created, **kwargs):
    if created:
        ResumeSection.objects.create(resume=instance)