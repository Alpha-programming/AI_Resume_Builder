from docx import Document
from pypdf import PdfReader


def extract_text_from_docx(file_path: str) -> str:
    doc = Document(file_path)
    parts = []

    for p in doc.paragraphs:
        text = (p.text or "").strip()
        if text:
            parts.append(text)

    return "\n".join(parts)


def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    parts = []

    for page in reader.pages:
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            parts.append(text)

    return "\n\n".join(parts)


def extract_resume_text(file_path: str) -> str:
    path = file_path.lower()
    if path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    if path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    return ""

import re


SECTION_KEYWORDS = {
    "summary": ["summary", "profile", "about", "objective"],
    "skills": ["skills", "technical skills", "core skills", "competencies"],
    "experience": ["experience", "work experience", "employment", "professional experience"],
    "education": ["education", "academic background", "qualification"],
    "projects": ["projects", "personal projects", "project experience"],
}


def normalize_lines(text: str) -> list[str]:
    lines = []
    for line in text.splitlines():
        cleaned = re.sub(r"\s+", " ", line).strip()
        if cleaned:
            lines.append(cleaned)
    return lines


def detect_section(line: str) -> str | None:
    low = line.lower().strip(": ")
    for section, keywords in SECTION_KEYWORDS.items():
        if low in keywords:
            return section
    return None


def imported_text_to_section_data(text: str) -> dict:
    lines = normalize_lines(text)

    buckets = {
        "summary": [],
        "skills": [],
        "experience": [],
        "education": [],
        "projects": [],
        "other": [],
    }

    current = "other"

    for line in lines:
        detected = detect_section(line)
        if detected:
            current = detected
            continue
        buckets[current].append(line)

    summary_text = "\n".join(buckets["summary"]).strip()
    skills_text = ", ".join(buckets["skills"]).strip()

    if not skills_text and buckets["other"]:
        maybe_skills = []
        for line in buckets["other"]:
            if "," in line and len(line) < 200:
                maybe_skills.append(line)
        if maybe_skills:
            skills_text = ", ".join(maybe_skills)

    experience_text = "\n".join(buckets["experience"]).strip()
    education_text = "\n".join(buckets["education"]).strip()
    projects_text = "\n".join(buckets["projects"]).strip()

    if not experience_text:
        experience_text = "\n".join(buckets["other"]).strip()

    return {
        "summary_raw": summary_text,
        "skills_raw": skills_text,
        "experience_raw": experience_text,
        "education_raw": education_text,
        "projects_raw": projects_text,
    }