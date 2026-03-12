Public
/ Landing
Auth
/accounts/register/
/accounts/login/
/accounts/logout/
Resume
/dashboard/ (list)
/resume/new/ (create form)
/resume/<id>/ (preview/edit)
/resume/<id>/generate/ (AI generate)
/resume/<id>/download/pdf/
/resume/<id>/download/docx/

A) raw_input schema (user form data)
{
  "name": "",
  "email": "",
  "phone": "",
  "location": "",
  "links": ["", ""],
  "target_role": "",
  "skills_text": "Python, Django, REST",
  "experience_text": "Worked at ...",
  "projects_text": "Built ...",
  "education_text": "University ..."
}

B) ai_output / final_output schema (structured resume)
{
  "header": {
    "name": "",
    "email": "",
    "phone": "",
    "location": "",
    "links": []
  },
  "summary": "",
  "skills": [],
  "experience": [
    {
      "title": "",
      "bullets": []
    }
  ],
  "projects": [
    {
      "name": "",
      "bullets": []
    }
  ],
  "education": [
    {
      "school": "",
      "degree": "",
      "year": ""
    }
  ]
}