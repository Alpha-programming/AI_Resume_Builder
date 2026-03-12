import os
import json
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

IMPROVE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "summary_raw": {"type": "string"},
        "skills_raw": {"type": "string"},
        "experience_raw": {"type": "string"},
        "education_raw": {"type": "string"},
        "projects_raw": {"type": "string"},
    },
    "required": [
        "summary_raw",
        "skills_raw",
        "experience_raw",
        "education_raw",
        "projects_raw",
    ],
}


def improve_imported_resume(text: str, target_role: str = "") -> dict:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    prompt = f"""
You are helping clean and restructure an uploaded resume.

Task:
- Rewrite the extracted text into cleaner raw sections for a resume builder.
- Do NOT invent facts.
- Keep output concise and structured.
- Put each section into these fields:
  summary_raw
  skills_raw
  experience_raw
  education_raw
  projects_raw

Target role: {target_role}

Uploaded resume text:
{text}
"""

    resp = client.responses.create(
        model=model,
        input=prompt,
        text={
            "format": {
                "type": "json_schema",
                "name": "improved_imported_resume",
                "schema": IMPROVE_SCHEMA,
                "strict": True,
            }
        },
    )

    return json.loads(resp.output_text)