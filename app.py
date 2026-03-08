from flask import Flask, render_template, request
import PyPDF2
import docx
import pytesseract
from PIL import Image
import re

app = Flask(__name__)

# -----------------------------
# TEXT EXTRACTION
# -----------------------------

def extract_pdf(file):

    reader = PyPDF2.PdfReader(file)

    text = ""

    for page in reader.pages:

        content = page.extract_text()

        if content:
            text += content

    return text


def extract_docx(file):

    document = docx.Document(file)

    text = ""

    for p in document.paragraphs:
        text += p.text + " "

    return text


def extract_image(file):

    img = Image.open(file)

    text = pytesseract.image_to_string(img)

    return text


def extract_resume(file):

    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        return extract_pdf(file)

    if filename.endswith(".docx"):
        return extract_docx(file)

    if filename.endswith(".png") or filename.endswith(".jpg") or filename.endswith(".jpeg"):
        return extract_image(file)

    return ""


# -----------------------------
# TEXT CLEANING
# -----------------------------

def clean_words(text):

    text = text.lower()

    text = re.sub(r'[^a-z0-9\s]', ' ', text)

    words = set(text.split())

    return words


# -----------------------------
# SKILL DATABASE
# -----------------------------

skills_db = [
"python","java","c++","flask","django","react","node",
"machine learning","deep learning","data science",
"tensorflow","pytorch","sql","html","css","javascript",
"aws","docker","kubernetes","pandas","numpy"
]


def detect_skills(text):

    text = text.lower()

    detected = []

    for skill in skills_db:

        if skill in text:
            detected.append(skill)

    return detected


# -----------------------------
# ATS SCORE
# -----------------------------

def ats_score(resume, job):

    resume_words = clean_words(resume)

    job_words = clean_words(job)

    if len(job_words) == 0:
        return 0, []

    match = resume_words.intersection(job_words)

    score = int((len(match) / len(job_words)) * 100)

    missing_keywords = []

    missing_list = list(job_words - resume_words)

    for word in missing_list[:10]:

        reason = f"The keyword '{word}' appears in the job description but not in your resume. Including it improves ATS matching because recruiters search for these terms."

        missing_keywords.append({
        "word": word,
        "reason": reason
        })

    return score, missing_keywords


# -----------------------------
# IMPACT SCORE
# -----------------------------

def impact_score(text):

    numbers = len(re.findall(r'\d+', text))

    verbs = [
    "built","created","developed","implemented",
    "designed","optimized","led","managed",
    "improved","increased","reduced","launched"
    ]

    verb_hits = 0

    for v in verbs:

        if v in text.lower():
            verb_hits += 1

    score = (numbers * 8) + (verb_hits * 10)

    if score > 100:
        score = 100

    return score


# -----------------------------
# BREVITY SCORE
# -----------------------------

def brevity_score(text):

    words = len(text.split())

    if words < 350:
        return 90

    elif words < 600:
        return 80

    elif words < 900:
        return 65

    else:
        return 45


# -----------------------------
# STYLE SCORE
# -----------------------------

def style_score(text):

    bullets = text.count("-") + text.count("•")

    sections = ["experience","education","skills","projects"]

    structure_hits = 0

    for s in sections:

        if s in text.lower():
            structure_hits += 1

    score = (bullets * 3) + (structure_hits * 15)

    if score > 100:
        score = 100

    return score


# -----------------------------
# AI COACH
# -----------------------------

def ai_coach(resume):

    feedback = []

    if not re.search(r'\d+', resume):
        feedback.append("Add measurable achievements like 'increased performance by 30%'.")

    if "-" not in resume and "•" not in resume:
        feedback.append("Use bullet points for experience to improve readability.")

    if len(resume.split()) > 700:
        feedback.append("Your resume is too long. Try keeping it under 600 words.")

    if "summary" not in resume.lower():
        feedback.append("Add a short professional summary at the top of your resume.")

    if "github" not in resume.lower():
        feedback.append("Include your GitHub or project portfolio link.")

    if "linkedin" not in resume.lower():
        feedback.append("Include your LinkedIn profile.")

    feedback.append("Use reverse chronological order for your work experience.")

    feedback.append("Focus mainly on the last 10–15 years of experience.")

    feedback.append("Avoid dense paragraphs and overly complex formatting.")

    feedback.append("Tailor your resume to each job description you apply for.")

    return feedback


# -----------------------------
# MAIN ROUTE
# -----------------------------

@app.route("/", methods=["GET","POST"])

def index():

    scores = None

    skills = []

    suggestions = []

    missing = []

    if request.method == "POST":

        resume_file = request.files["resume"]

        job_desc = request.form["job_desc"]

        resume_text = extract_resume(resume_file)

        if len(resume_text) < 50:
            suggestions = ["Resume text could not be extracted properly."]
        else:

            ats, missing = ats_score(resume_text, job_desc)

            impact = impact_score(resume_text)

            brevity = brevity_score(resume_text)

            style = style_score(resume_text)

            overall = int((ats*0.35)+(impact*0.30)+(brevity*0.20)+(style*0.15))

            scores = {
            "overall": overall,
            "ats": ats,
            "impact": impact,
            "brevity": brevity,
            "style": style
            }

            skills = detect_skills(resume_text)

            suggestions = ai_coach(resume_text)

    return render_template(
    "index.html",
    scores=scores,
    skills=skills,
    suggestions=suggestions,
    missing=missing
    )


if __name__ == "__main__":

    app.run(debug=True)