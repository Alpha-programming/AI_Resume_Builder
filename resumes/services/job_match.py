import re

def job_match(resume_text, job_description):

    resume_words = set(re.findall(r'\b\w+\b', resume_text.lower()))
    job_words = set(re.findall(r'\b\w+\b', job_description.lower()))

    common = resume_words.intersection(job_words)
    missing = job_words - resume_words

    if len(job_words) == 0:
        score = 0
    else:
        score = int((len(common) / len(job_words)) * 100)

    return {
        "score": score,
        "found": list(common),
        "missing": list(missing)
    }