import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

RESUME_SCHEMA = {
    "name": "resume_output",
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "headline": {"type": "string"},
            "summary": {"type": "string"},
            "skills_bullets": {"type": "array", "items": {"type": "string"}},
            "experience_bullets": {"type": "array", "items": {"type": "string"}},
            "projects_bullets": {"type": "array", "items": {"type": "string"}},
            "education_bullets": {"type": "array", "items": {"type": "string"}},
        },
        "required": [
            "headline",
            "summary",
            "skills_bullets",
            "experience_bullets",
            "projects_bullets",
            "education_bullets",
        ],
    },
}

def build_raw_from_section(resume, section) -> dict:
    links = []
    if section.linkedin: links.append(section.linkedin)
    if section.github: links.append(section.github)
    if section.website: links.append(section.website)

    return {
        "first_name": section.first_name,
        "last_name": section.last_name,
        "full_name": f"{section.first_name} {section.last_name}".strip(),
        "email": section.email,
        "phone": section.phone,
        "location": section.location,
        "links": links,
        "target_role": resume.target_role,
        "summary_raw": section.summary_raw,
        "skills_raw": section.skills_raw,
        "experience_raw": section.experience_raw,
        "projects_raw": section.projects_raw,
        "education_raw": section.education_raw,
        "language": resume.language,
    }

def generate_resume_with_ai(raw: dict) -> dict:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    prompt = f"""
You are an expert resume writer.
Rewrite the candidate's resume content into ATS-friendly, quantified bullet points.

Rules:
- Use strong action verbs.
- Prefer numbers/impact if possible (but never invent facts; only rephrase).
- Keep bullets concise (1 line each).
- Output MUST match the JSON schema exactly.

Candidate raw data:
{raw}
"""

    resp = client.responses.create(
        model=model,
        input=prompt,
        text={
            "format": {
                "type": "json_schema",
                "name": "resume_output",  # ✅ REQUIRED
                "schema": RESUME_SCHEMA["schema"],  # ✅ just the JSON Schema object
                "strict": True,
            }
        },
    )

    # Responses API returns structured text; easiest is to parse the JSON text output
    # Most SDK versions expose it via resp.output_text
    import json
    return json.loads(resp.output_text)