import re
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

COMMON_SKILLS = [
    "python", "django", "flask", "fastapi",
    "javascript", "react", "next.js", "node.js",
    "html", "css", "tailwind", "bootstrap",
    "sql", "mysql", "postgresql", "mongodb",
    "git", "github", "api", "rest api",
    "machine learning", "data analysis", "pandas",
    "numpy", "excel", "power bi",
    "communication", "teamwork", "problem solving",
    "java", "c++", "typescript", "redux",
    "docker", "aws", "azure", "linux",
    "figma", "ui/ux", "firebase",
]


def extract_skills(text):
    text_lower = text.lower()
    found = []

    for skill in COMMON_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)

    return sorted(list(set(found)))


def extract_keywords(text):
    words = re.findall(r"\b[a-zA-Z][a-zA-Z+#.]{2,}\b", text.lower())

    stopwords = {
        "and", "the", "for", "with", "you", "are", "this", "that",
        "will", "have", "from", "your", "our", "job", "role",
        "work", "team", "candidate", "responsibilities",
        "requirements", "skills", "experience", "knowledge",
        "ability", "must", "should", "using", "based"
    }

    keywords = [word for word in words if word not in stopwords]
    return sorted(list(set(keywords)))


def generate_ai_suggestions(
    ats_score,
    missing_skills,
    missing_keywords,
    resume_text,
):
    suggestions = []

    if ats_score < 40:
        suggestions.append(
            "Your resume is poorly optimized for this job. Add more relevant technical keywords and project experience."
        )
    elif ats_score < 70:
        suggestions.append(
            "Your resume has moderate ATS compatibility. Improve job-specific skills and measurable achievements."
        )
    else:
        suggestions.append(
            "Your resume is well optimized for this job description."
        )

    if missing_skills:
        suggestions.append(
            "Consider adding these skills if you have experience with them: "
            + ", ".join(missing_skills)
            + "."
        )

    if len(missing_keywords) > 5:
        suggestions.append(
            "Your resume is missing several important job-description keywords."
        )

    if "project" not in resume_text.lower():
        suggestions.append(
            "Add 1–2 relevant projects related to the target role."
        )

    if "github" not in resume_text.lower():
        suggestions.append(
            "Add GitHub profile or portfolio links to strengthen technical credibility."
        )

    if not re.search(
        r"\d+%|\d+\+|\d+\s*(users|projects|clients|features)",
        resume_text.lower()
    ):
        suggestions.append(
            "Add measurable achievements using numbers and metrics."
        )

    if len(resume_text.split()) < 250:
        suggestions.append(
            "Your resume content is too short. Add more detailed descriptions."
        )

    return suggestions


def calculate_ats_score(resume_text, job_description):
    resume_lower = resume_text.lower()

    jd_keywords = extract_keywords(job_description)

    matched_keywords = [kw for kw in jd_keywords if kw in resume_lower]
    missing_keywords = [kw for kw in jd_keywords if kw not in resume_lower]

    keyword_score = 0
    if jd_keywords:
        keyword_score = round((len(matched_keywords) / len(jd_keywords)) * 50)

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]

    skills_score = 0
    if job_skills:
        skills_score = round((len(matched_skills) / len(job_skills)) * 30)

    formatting_score = 0

    if "@" in resume_text:
        formatting_score += 4
    if re.search(r"(\+?\d[\d\s\-]{8,}\d)", resume_text):
        formatting_score += 4
    if "education" in resume_lower:
        formatting_score += 4
    if "skill" in resume_lower:
        formatting_score += 4
    if "experience" in resume_lower or "project" in resume_lower:
        formatting_score += 4

    ats_score = keyword_score + skills_score + formatting_score

    skill_gap = {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "gap_count": len(missing_skills),
        "match_count": len(matched_skills),
        "skill_gap_percentage": round(
            (len(missing_skills) / len(job_skills)) * 100
        ) if job_skills else 0,
    }

    suggestions = []

    if not job_skills:
        suggestions.append(
            "No known technical skills were detected in the job description."
        )

    if missing_skills:
        suggestions.append(
            "Add these missing skills if you have them: "
            + ", ".join(missing_skills)
        )

    if missing_keywords:
        suggestions.append(
            "Add more job-related keywords from the job description."
        )

    if formatting_score < 12:
        suggestions.append(
            "Improve ATS formatting with clear Education, Skills, and Experience sections."
        )

    ai_suggestions = generate_ai_suggestions(
        ats_score,
        missing_skills,
        missing_keywords,
        resume_text,
    )

    return {
        "ats_score": ats_score,
        "keyword_score": keyword_score,
        "skills_score": skills_score,
        "formatting_score": formatting_score,
        "matched_keywords": matched_keywords[:20],
        "missing_keywords": missing_keywords[:20],
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_gap": skill_gap,
        "ats_suggestions": suggestions,
        "ai_suggestions": ai_suggestions,
    }


def match_resume_with_job(resume_text, job_description):
    resume_embedding = model.encode([resume_text])
    job_embedding = model.encode([job_description])

    similarity = cosine_similarity(resume_embedding, job_embedding)[0][0]
    job_match_score = round(similarity * 100)

    ats_result = calculate_ats_score(resume_text, job_description)

    return {
        "job_match_score": job_match_score,
        "job_match_suggestions": ats_result["ats_suggestions"],
        **ats_result,
    }