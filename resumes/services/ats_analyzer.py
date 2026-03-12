import os
import json
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

ATS_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "score": {"type": "integer"},
        "missing_keywords": {
            "type": "array",
            "items": {"type": "string"}
        },
        "suggestions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "improved_summary": {"type": "string"},
        "improved_experience": {"type": "string"}
    },
    "required": [
        "score",
        "missing_keywords",
        "suggestions",
        "improved_summary",
        "improved_experience"
    ]
}


def analyze_resume_for_ats(resume_text: str, job_description: str):
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    prompt = f"""
You are an ATS resume optimization expert.

Analyze how well this resume matches the job description.

Return:
- ATS match score (0–100)
- Missing keywords
- Suggestions to improve the resume
- Improved summary
- Improved experience section

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""

    resp = client.responses.create(
        model=model,
        input=prompt,
        text={
            "format": {
                "type": "json_schema",
                "name": "ats_analysis",
                "schema": ATS_SCHEMA,
                "strict": True,
            }
        },
    )

    return json.loads(resp.output_text)