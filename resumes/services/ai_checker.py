from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")


IDEAL_SECTIONS = {
    "personal_details": "Resume includes full name, professional email, phone number, address, LinkedIn, GitHub or portfolio.",
    "summary": "Resume has a short professional summary or career objective with role focus, skills and career goal.",
    "skills": "Resume includes relevant technical skills, software skills, tools, programming languages and interpersonal skills.",
    "experience": "Resume includes work experience, internship, projects, responsibilities, action verbs and measurable achievements.",
    "education": "Resume includes degree name, major, institution, result and passing year.",
    "certificates": "Resume includes training, workshop, certification name, organization and completion details.",
    "activities": "Resume includes co-curricular activities, extra-curricular activities, club, volunteer work or leadership.",
    "references": "Resume includes academic or corporate references with name, designation, organization and contact details.",
    "declaration": "Resume includes a formal declaration stating that all information is true."
}


SECTION_MAX_SCORE = {
    "personal_details": 10,
    "summary": 10,
    "skills": 15,
    "experience": 20,
    "education": 15,
    "certificates": 10,
    "activities": 10,
    "references": 5,
    "declaration": 5,
}


def ai_check_resume(text):
    section_scores = {}
    suggestions = []

    resume_embedding = model.encode([text])

    for section, ideal_text in IDEAL_SECTIONS.items():
        ideal_embedding = model.encode([ideal_text])

        similarity = cosine_similarity(resume_embedding, ideal_embedding)[0][0]

        max_score = SECTION_MAX_SCORE[section]
        score = round(similarity * max_score)

        if score < 0:
            score = 0

        if score > max_score:
            score = max_score

        section_scores[section] = score

        if score < max_score * 0.6:
            suggestions.append(f"Improve your {section.replace('_', ' ')} section.")

    total_score = sum(section_scores.values())

    return {
        "total_score": total_score,
        "section_scores": section_scores,
        "suggestions": suggestions
    }