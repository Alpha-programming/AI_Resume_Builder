from io import BytesIO
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


def _add_heading(doc: Document, text: str):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    return p


def _add_bullets(doc: Document, items):
    for it in items or []:
        t = (it or "").strip()
        if t:
            doc.add_paragraph(t, style="List Bullet")


def build_docx_bytes(data: dict) -> bytes:
    """
    data format (your current structure):
    {
      "header": {"name","email","phone","location","links":[]},
      "summary": "",
      "skills": [],
      "experience": [{"title": "...", "bullets": []}],
      "projects": [{"name": "...", "bullets": []}],
      "education": [{"school": "", "degree": "", "year": ""}]
    }
    """
    data = data or {}
    h = data.get("header") or {}

    doc = Document()

    # ===== Header =====
    name = (h.get("name") or "").strip()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(name if name else "Resume")
    run.bold = True
    run.font.size = Pt(18)

    line_parts = []
    for k in ("email", "phone", "location"):
        v = (h.get(k) or "").strip()
        if v:
            line_parts.append(v)

    links = h.get("links") or []
    if isinstance(links, str):
        links = [x.strip() for x in links.split(",") if x.strip()]
    for link in links:
        if link:
            line_parts.append(link)

    if line_parts:
        p2 = doc.add_paragraph(" | ".join(line_parts))
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph("")  # spacing

    # ===== Summary =====
    summary = (data.get("summary") or "").strip()
    if summary:
        _add_heading(doc, "Summary")
        doc.add_paragraph(summary)
        doc.add_paragraph("")

    # ===== Skills =====
    skills = data.get("skills") or []
    if skills:
        _add_heading(doc, "Skills")
        # either bullets or one line — bullets look more ATS friendly
        _add_bullets(doc, skills)
        doc.add_paragraph("")

    # ===== Experience =====
    exp = data.get("experience") or []
    if exp:
        _add_heading(doc, "Experience")
        for block in exp:
            title = (block.get("title") or "").strip()
            if title:
                t = doc.add_paragraph()
                r = t.add_run(title)
                r.bold = True
            _add_bullets(doc, block.get("bullets") or [])
        doc.add_paragraph("")

    # ===== Projects =====
    projs = data.get("projects") or []
    if projs:
        _add_heading(doc, "Projects")
        for pblock in projs:
            pname = (pblock.get("name") or "").strip()
            if pname:
                t = doc.add_paragraph()
                r = t.add_run(pname)
                r.bold = True
            _add_bullets(doc, pblock.get("bullets") or [])
        doc.add_paragraph("")

    # ===== Education =====
    edu = data.get("education") or []
    if edu:
        _add_heading(doc, "Education")
        for e in edu:
            school = (e.get("school") or "").strip()
            degree = (e.get("degree") or "").strip()
            year = (e.get("year") or "").strip()

            parts = [x for x in [school, degree] if x]
            line = " — ".join(parts) if parts else ""
            if year:
                line = f"{line} ({year})" if line else year

            if line:
                doc.add_paragraph(line)

    bio = BytesIO()
    doc.save(bio)
    return bio.getvalue()