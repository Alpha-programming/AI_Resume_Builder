def preview_from_raw(raw: dict) -> dict:
    first = (raw.get("first_name") or "").strip()
    last = (raw.get("last_name") or "").strip()
    full_name = (f"{first} {last}").strip()

    # backward compatibility
    if not full_name:
        full_name = (raw.get("name") or "").strip()

    return {
        "header": {
            "name": full_name,
            "email": raw.get("email", ""),
            "phone": raw.get("phone", ""),
            "location": raw.get("location", ""),
            "links": raw.get("links", []),
        },
        "summary": raw.get("summary_raw", "") or raw.get("summary", ""),
        "skills": [s.strip() for s in (raw.get("skills_text") or "").split(",") if s.strip()],
        "experience": [{"title": "Experience", "bullets": [raw.get("experience_text", "")]}],
        "projects": [{"name": "Projects", "bullets": [raw.get("projects_text", "")]}],
        "education": [{"school": raw.get("education_text", ""), "degree": "", "year": ""}],
    }

def preview_from_section(resume, section) -> dict:
    name = f"{section.first_name} {section.last_name}".strip()

    links = []
    if section.linkedin: links.append(section.linkedin)
    if section.github: links.append(section.github)
    if section.website: links.append(section.website)

    skills = [s.strip() for s in (section.skills_raw or "").split(",") if s.strip()]

    def bullets_from_text(txt):
        # one bullet per line, fallback to whole text
        lines = [x.strip() for x in (txt or "").splitlines() if x.strip()]
        if lines:
            return lines
        t = (txt or "").strip()
        return [t] if t else []

    return {
        "header": {
            "name": name,
            "email": section.email or "",
            "phone": section.phone or "",
            "location": section.location or "",
            "links": links,
        },
        "summary": (section.summary_raw or "").strip(),
        "skills": skills,
        "experience": [{"title": "Experience", "bullets": bullets_from_text(section.experience_raw)}],
        "projects": [{"name": "Projects", "bullets": bullets_from_text(section.projects_raw)}],
        "education": [{
            "school": (section.education_raw or "").strip(),
            "degree": "",
            "year": "",
        }],
    }