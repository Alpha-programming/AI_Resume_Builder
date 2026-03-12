def improve_resume(section):

    improved = {}

    if section.summary_raw:
        improved["summary"] = (
            "Professional Summary:\n"
            + section.summary_raw.strip()
            + "\n\nImproved Version:\n"
            + "Motivated professional with strong technical skills and "
              "experience in building reliable and scalable solutions."
        )

    if section.experience_raw:
        improved["experience"] = (
            "Improved Experience Description:\n"
            + section.experience_raw
        )

    if section.skills_raw:
        improved["skills"] = (
            "Enhanced Skills Section:\n"
            + section.skills_raw
        )

    return improved