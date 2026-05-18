import re


def count_matches(text, keywords):
    return sum(1 for keyword in keywords if keyword in text)


def basic_check(text):
    text_lower = text.lower()
    words = text.split()
    word_count = len(words)

    suggestions = []

    section_scores = {
        "personal_details": 0,
        "summary": 0,
        "skills": 0,
        "experience": 0,
        "education": 0,
        "certificates": 0,
        "activities": 0,
        "references": 0,
        "declaration": 0,
    }

    # Personal details: 10
    if re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text):
        section_scores["personal_details"] += 4
    else:
        suggestions.append("Add a professional email address.")

    if re.search(r'(\+?\d[\d\s\-]{8,}\d)', text):
        section_scores["personal_details"] += 4
    else:
        suggestions.append("Add a valid phone number.")

    if "linkedin" in text_lower or "github" in text_lower or "portfolio" in text_lower:
        section_scores["personal_details"] += 2
    else:
        suggestions.append("Add LinkedIn, GitHub, or portfolio link.")

    # Summary: 10
    if "objective" in text_lower or "summary" in text_lower or "profile" in text_lower:
        section_scores["summary"] += 4

        sentences = re.split(r'[.!?]', text)
        good_sentences = [s for s in sentences if 8 <= len(s.split()) <= 35]

        if 2 <= len(good_sentences) <= 6:
            section_scores["summary"] += 4
        else:
            suggestions.append("Keep summary/objective around 2–4 clear sentences.")

        summary_quality_words = [
            "software", "developer", "engineer", "data", "ai",
            "problem", "technology", "project", "skills"
        ]

        if count_matches(text_lower, summary_quality_words) >= 3:
            section_scores["summary"] += 2
        else:
            suggestions.append("Make the summary more role-focused.")
    else:
        suggestions.append("Add career objective or professional summary.")

    # Skills: 15
    skill_words = [
        "python", "java", "javascript", "react", "django", "sql",
        "html", "css", "tailwind", "machine learning", "data analysis",
        "git", "github", "communication", "teamwork", "leadership",
        "problem solving", "critical thinking"
    ]

    found_skills = [skill for skill in skill_words if skill in text_lower]

    if "skill" in text_lower:
        section_scores["skills"] += 3
    else:
        suggestions.append("Add a dedicated skills section.")

    if len(found_skills) >= 3:
        section_scores["skills"] += 4
    else:
        suggestions.append("Add at least 3 relevant skills.")

    if len(found_skills) >= 6:
        section_scores["skills"] += 4
    else:
        suggestions.append("Add more technical and interpersonal skills.")

    if len(found_skills) >= 9:
        section_scores["skills"] += 4

    # Experience: 20
    experience_words = ["experience", "internship", "employment", "work experience"]
    project_words = ["project", "portfolio", "github"]

    if any(word in text_lower for word in experience_words):
        section_scores["experience"] += 7
    elif any(word in text_lower for word in project_words):
        section_scores["experience"] += 4
        suggestions.append("Add internship/work experience if available.")
    else:
        suggestions.append("Add experience or project details.")

    action_verbs = [
        "developed", "built", "created", "managed", "designed",
        "implemented", "improved", "analyzed", "collaborated",
        "led", "optimized", "maintained"
    ]

    action_count = count_matches(text_lower, action_verbs)

    if action_count >= 2:
        section_scores["experience"] += 5
    else:
        suggestions.append("Use more action verbs in experience/project descriptions.")

    number_achievements = re.findall(
        r'\d+%|\d+\+|\d+\s*(users|projects|clients|months|years|members|pages|features)',
        text_lower
    )

    if len(number_achievements) >= 2:
        section_scores["experience"] += 5
    elif len(number_achievements) == 1:
        section_scores["experience"] += 3
        suggestions.append("Add more measurable achievements.")
    else:
        suggestions.append("Add quantified achievements using numbers.")

    if word_count >= 250:
        section_scores["experience"] += 3
    else:
        suggestions.append("Add more detailed project or experience descriptions.")

    # Education: 15
    education_words = [
        "education", "degree", "university", "college",
        "b.sc", "bsc", "bachelor", "diploma", "cgpa", "gpa"
    ]

    education_count = count_matches(text_lower, education_words)

    if education_count >= 2:
        section_scores["education"] += 8
    elif education_count == 1:
        section_scores["education"] += 5
        suggestions.append("Add more education details.")
    else:
        suggestions.append("Add education section.")

    if re.search(r'\b(20\d{2}|19\d{2})\b', text):
        section_scores["education"] += 4
    else:
        suggestions.append("Add passing year or academic timeline.")

    if "cgpa" in text_lower or "gpa" in text_lower or "%" in text:
        section_scores["education"] += 3
    else:
        suggestions.append("Add result/CGPA if appropriate.")

    # Certificates: 10
    cert_words = ["certificate", "certification", "training", "workshop", "course"]
    cert_count = count_matches(text_lower, cert_words)

    if cert_count >= 2:
        section_scores["certificates"] = 10
    elif cert_count == 1:
        section_scores["certificates"] = 5
        suggestions.append("Add certificate organization or details.")
    else:
        suggestions.append("Add training, workshop, or certification details.")

    # Activities: 10
    activity_words = [
        "activity", "club", "volunteer", "extra-curricular",
        "co-curricular", "community service", "competition", "event"
    ]

    activity_count = count_matches(text_lower, activity_words)

    if activity_count >= 2:
        section_scores["activities"] = 10
    elif activity_count == 1:
        section_scores["activities"] = 5
        suggestions.append("Add more details about activities.")
    else:
        suggestions.append("Add co-curricular or extra-curricular activities.")

    # References: 5
    if "reference" in text_lower:
        if re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text) and re.search(r'(\+?\d[\d\s\-]{8,}\d)', text):
            section_scores["references"] = 5
        else:
            section_scores["references"] = 3
            suggestions.append("Reference should include name, designation, phone/email.")
    else:
        suggestions.append("Add references section.")

    # Declaration: 5
    declaration_words = [
        "declaration",
        "i hereby declare",
        "true to the best of my knowledge"
    ]

    if any(word in text_lower for word in declaration_words):
        section_scores["declaration"] = 5
    else:
        suggestions.append("Add declaration at the end of the CV.")

    total_score = sum(section_scores.values())

    return {
        "total_score": total_score,
        "section_scores": section_scores,
        "suggestions": suggestions
    }