import re


def generate_resume_suggestions(
    resume_text,
    section_scores,
    job_match_result=None
):
    text_lower = resume_text.lower()

    priority_suggestions = []
    section_feedback = {}
    improvement_tips = []

    # Personal details
    section_feedback["personal_details"] = []

    if "@" not in resume_text:
        section_feedback["personal_details"].append(
            "Add a professional email address."
        )

    if not re.search(r"(\+?\d[\d\s\-]{8,}\d)", resume_text):
        section_feedback["personal_details"].append(
            "Add a valid phone number."
        )

    if "linkedin" not in text_lower and "github" not in text_lower and "portfolio" not in text_lower:
        section_feedback["personal_details"].append(
            "Add LinkedIn, GitHub, or portfolio link."
        )

    # Summary
    section_feedback["summary"] = []

    if section_scores.get("summary", 0) < 7:
        section_feedback["summary"].append(
            "Write a 2–4 sentence career summary focused on your target role, key skills, and career goal."
        )

    # Skills
    section_feedback["skills"] = []

    if section_scores.get("skills", 0) < 10:
        section_feedback["skills"].append(
            "Add a dedicated Skills section with technical skills, tools, and soft skills."
        )

    # Experience
    section_feedback["experience"] = []

    if section_scores.get("experience", 0) < 12:
        section_feedback["experience"].append(
            "Add internship, project, or work experience with responsibilities and achievements."
        )

    action_verbs = [
        "developed", "built", "created", "managed", "designed",
        "implemented", "improved", "analyzed", "collaborated",
        "led", "optimized"
    ]

    if not any(verb in text_lower for verb in action_verbs):
        section_feedback["experience"].append(
            "Use action verbs like developed, built, implemented, improved, or analyzed."
        )

    if not re.search(r"\d+%|\d+\+|\d+\s*(users|projects|clients|features|members)", text_lower):
        priority_suggestions.append(
            "Add measurable achievements using numbers, such as “Built 3 projects” or “Improved performance by 20%”."
        )

    # Education
    section_feedback["education"] = []

    if section_scores.get("education", 0) < 10:
        section_feedback["education"].append(
            "Add degree name, major, institution, result/CGPA, and passing year."
        )

    # Certificates
    section_feedback["certificates"] = []

    if section_scores.get("certificates", 0) < 7:
        section_feedback["certificates"].append(
            "Add relevant training, workshops, courses, or certificates with organization name."
        )

    # Activities
    section_feedback["activities"] = []

    if section_scores.get("activities", 0) < 7:
        section_feedback["activities"].append(
            "Add club, volunteer, leadership, competition, or community-service activities."
        )

    # References
    section_feedback["references"] = []

    if section_scores.get("references", 0) < 5:
        section_feedback["references"].append(
            "Add at least one academic or professional reference if required."
        )

    # Declaration
    section_feedback["declaration"] = []

    if section_scores.get("declaration", 0) < 5:
        section_feedback["declaration"].append(
            "Add a formal declaration at the end of the CV if required by your institution."
        )

    # Job-based suggestions
    if job_match_result:
        missing_skills = job_match_result.get("missing_skills", [])
        ats_score = job_match_result.get("ats_score", 0)
        job_match_score = job_match_result.get("job_match_score", 0)

        if missing_skills:
            priority_suggestions.append(
                "Add these job-related skills if you have experience with them: "
                + ", ".join(missing_skills)
                + "."
            )

        if ats_score < 60:
            priority_suggestions.append(
                "Improve ATS score by adding more keywords from the job description naturally into Skills, Projects, and Experience sections."
            )

        if job_match_score < 60:
            priority_suggestions.append(
                "Your resume is not strongly aligned with this job description. Tailor your summary and projects toward this role."
            )

    # General tips
    if len(resume_text.split()) < 250:
        improvement_tips.append(
            "Your resume content looks short. Add more details about projects, tools, responsibilities, and achievements."
        )

    if "github" not in text_lower and "portfolio" not in text_lower:
        improvement_tips.append(
            "Add GitHub or portfolio link to improve credibility for technical roles."
        )

    if "project" not in text_lower:
        improvement_tips.append(
            "Add 1–2 relevant projects with technologies used and your contribution."
        )

    # Remove empty sections
    section_feedback = {
        key: value for key, value in section_feedback.items() if value
    }

    return {
        "priority_suggestions": priority_suggestions,
        "section_feedback": section_feedback,
        "improvement_tips": improvement_tips,
    }