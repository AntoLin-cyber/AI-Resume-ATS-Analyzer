import re

def calculate_scores(resume_text, job_desc):

    resume_words = set(re.findall(r'\w+', resume_text.lower()))
    job_words = set(re.findall(r'\w+', job_desc.lower()))

    # ATS Compatibility
    matched = resume_words.intersection(job_words)
    ats_score = int((len(matched) / len(job_words)) * 100) if job_words else 0

    # Impact Score
    numbers = len(re.findall(r'\d+', resume_text))
    action_verbs = ["built", "developed", "led", "designed", "implemented"]
    strong_verbs = sum(1 for word in action_verbs if word in resume_words)

    impact_score = min((numbers * 10 + strong_verbs * 10), 100)

    # Brevity Score
    word_count = len(resume_words)
    if word_count < 300:
        brevity_score = 90
    elif word_count < 600:
        brevity_score = 70
    else:
        brevity_score = 40

    # Style Score
    bullet_points = resume_text.count("-")
    style_score = min(bullet_points * 5, 100)

    overall = int((ats_score + impact_score + brevity_score + style_score) / 4)

    return {
        "overall": overall,
        "ats": ats_score,
        "impact": impact_score,
        "brevity": brevity_score,
        "style": style_score
    }