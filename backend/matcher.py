
import re
import csv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def load_skills_from_csv(filepath="skills.csv"):
    """Loads the free, open-source skills database from a local CSV file."""
    skills = set()
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            for cell in row:
                cell = cell.strip()
                if cell:
                    skills.add(cell.lower())
    return skills

SKILLS_DATABASE = load_skills_from_csv()

def clean_text(text):
    text = text.lower()
    text = text.replace("'", "")
    text = re.sub(r"[^a-z0-9\s\.\+\#/&-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def calculate_match_score(resume_text, job_description):
    cleaned_resume = clean_text(resume_text)
    cleaned_jd = clean_text(job_description)

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform([cleaned_resume, cleaned_jd])

    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    score = round(similarity * 100, 1)

    return score

def extract_skills(text):
    """
    Finds known skills by checking if each skill phrase appears as a
    whole word/phrase in the text - uses word boundaries so 'r' doesn't
    match inside 'developer', etc.
    """
    cleaned = clean_text(text)
    found_skills = set()

    for skill in SKILLS_DATABASE:
        skill_clean = clean_text(skill)
        if not skill_clean:
            continue
        # \b = word boundary, ensures we match whole words/phrases only
        pattern = r"\b" + re.escape(skill_clean) + r"\b"
        if re.search(pattern, cleaned):
            found_skills.add(skill_clean)

    return found_skills

def find_missing_keywords(resume_text, job_description, top_n=15):
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)

    missing = sorted(jd_skills - resume_skills)
    return missing[:top_n]