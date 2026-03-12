import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_cover_letter(resume_text, company, job_title, job_description):

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    prompt = f"""
Write a professional cover letter.

Company: {company}
Job title: {job_title}

Job description:
{job_description}

Candidate resume:
{resume_text}

Requirements:
- Professional tone
- 3–4 paragraphs
- concise
- tailored to job
"""

    resp = client.responses.create(
        model=model,
        input=prompt
    )

    return resp.output_text